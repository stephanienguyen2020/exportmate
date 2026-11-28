"""A pair's trade figures (one market, exporter and HS 6): the market's imports of the product from every
exporter, from UN Comtrade's latest 12 months (and the windows before them), else BACI's latest year; saved
to `import_figures`, and the pair's features to `trade_flow_features` (Postgres, DATABASE_URL). Both the
trade risk model and the harshness model score pairs from these. The app shows scores and reasons, never the
figures (Comtrade's terms)."""

import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass
from datetime import date

import numpy as np
import pandas as pd
import psycopg
from psycopg.types.json import Jsonb

from trade_data.common import (
    BACI_CODE_FIXES,
    CASES_FILE,
    CUSTOMS_UNIONS,
    DATA_DIR,
    EXPORTER_TOTALS_FILE,
    LAST_TRADE_YEAR,
    ML_DIR,
    TRADE_FLOWS_FILE,
)
from trade_data.countries import Countries
from trade_data.features import FEATURES, history_features, trade_features
from trade_data.hs_codes import ModelProducts

COMTRADE_API = "https://comtradeapi.un.org/data/v1/get/C/M/HS"
COMTRADE_EU_REPORTER = 97  # the EU reports its imports as one
COMTRADE_PERIODS_PER_CALL = 12
COMTRADE_PAUSE_SECONDS = 1.2
# Months asked for: the 48 the features need (latest 12, the 12 before, and 12 three years before)
# plus 3, as countries report two to four months late.
MONTHS_WANTED = 51
# Comtrade's latest complete 12 months must end this recently, or the pair falls back to BACI.
MAX_LAG_MONTHS = 9

@dataclass(frozen=True)
class Pair:
    market: str  # alpha-2, or EU / EAEU / GCC
    exporter: str  # alpha-2
    hs6: str  # the order's code


# ---------------------------------------------------------------- Comtrade

def months_back(end: date, count: int) -> list[str]:
    """`count` months ending with `end`'s month, oldest first, as YYYYMM."""
    index = end.year * 12 + end.month - 1
    return [f"{(i // 12):04d}{(i % 12) + 1:02d}" for i in range(index - count + 1, index + 1)]


def shift_month(period: str, months: int) -> str:
    index = int(period[:4]) * 12 + int(period[4:]) - 1 + months
    return f"{index // 12:04d}{index % 12 + 1:02d}"


def comtrade_reporters(market: str, countries: Countries) -> list[int]:
    if market == "EU":
        return [COMTRADE_EU_REPORTER]
    if market in CUSTOMS_UNIONS:
        return sorted(countries.numeric_of[m] for m in CUSTOMS_UNIONS[market] if m in countries.numeric_of)
    return [countries.numeric_of[market]]


def comtrade_key() -> str:
    key = os.environ.get("COMTRADE_API_KEY")
    if key:
        return key
    for env_file in (ML_DIR / ".env", DATA_DIR.parent / ".env"):
        if env_file.exists():
            for line in env_file.read_text().splitlines():
                name, _, value = line.partition("=")
                if name.strip() == "COMTRADE_API_KEY":
                    return value.strip()
    raise RuntimeError("COMTRADE_API_KEY is not set (environment or ml/.env)")


def comtrade_call(params: dict, key: str) -> list[dict]:
    url = f"{COMTRADE_API}?{urllib.parse.urlencode(params)}"
    request = urllib.request.Request(url, headers={"Ocp-Apim-Subscription-Key": key, "User-Agent": "exportmate"})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(request, timeout=60) as response:
                body = json.loads(response.read())
            time.sleep(COMTRADE_PAUSE_SECONDS)
            return body.get("data") or []
        except urllib.error.HTTPError as error:
            if error.code in (429, 500, 502, 503, 504) and attempt < 3:
                time.sleep(5 * (attempt + 1))
                continue
            raise
    return []


def fetch_comtrade(market: str, hs6: str, periods: list[str], countries: Countries, key: str) -> pd.DataFrame:
    """Monthly imports of `hs6` into `market` from every exporter, as model codes. Columns: period
    (YYYYMM), exporter (alpha-3), value_usd, tonnes."""
    rows = []
    reporters = comtrade_reporters(market, countries)
    for start in range(0, len(periods), COMTRADE_PERIODS_PER_CALL):
        chunk = periods[start:start + COMTRADE_PERIODS_PER_CALL]
        rows += comtrade_call({
            "reporterCode": ",".join(map(str, reporters)), "period": ",".join(chunk), "cmdCode": hs6,
            "flowCode": "M", "customsCode": "C00", "motCode": "0", "partner2Code": "0",
            "includeDesc": "false",
        }, key)
    frame = pd.DataFrame(rows)
    if frame.empty:
        return pd.DataFrame(columns=["period", "exporter", "value_usd", "tonnes"])
    # One total per partner: no breakdowns by customs procedure or transport, no "World" row.
    frame = frame[(frame["customsCode"] == "C00") & (frame["motCode"] == 0) & (frame["partner2Code"] == 0)
                  & (frame["mosCode"].astype(str) == "0") & (frame["partnerCode"] != 0)]
    frame = frame.assign(exporter=frame["partnerCode"].map(countries.iso3_of_numeric).replace(BACI_CODE_FIXES))
    frame = frame.dropna(subset=["exporter"])
    if market in CUSTOMS_UNIONS:  # trade inside the union isn't an import into it
        frame = frame[~frame["exporter"].isin(CUSTOMS_UNIONS[market])]
    # Some countries (the US) report no weight and Comtrade estimates one from a single price per
    # product, which would make every exporter's price the market's: such weights count as missing.
    reported = (frame["netWgt"] > 0) & ~frame["isNetWgtEstimated"].fillna(False).astype(bool)
    frame["tonnes"] = frame["netWgt"].where(reported) / 1000
    grouped = frame.groupby(["period", "exporter"], as_index=False).agg(
        value_usd=("primaryValue", "sum"), tonnes=("tonnes", lambda t: t.sum(min_count=1)))
    return grouped


def windows(months_present: set[str], today: date) -> dict[int, list[str]] | None:
    """The 12-month windows the features need, ending at the latest month with figures: offset 0 is
    the latest 12 months, 1 the 12 before, 3 three years before. None when the latest two windows
    aren't complete or end too long ago (the pair falls back to BACI)."""
    if not months_present:
        return None
    latest = max(months_present)
    if latest < months_back(today, MAX_LAG_MONTHS)[0]:
        return None
    result = {}
    for offset in (0, 1, 2, 3):
        months = [shift_month(latest, -12 * offset - i) for i in range(11, -1, -1)]
        if all(m in months_present for m in months):
            result[offset] = months
    return result if 0 in result and 1 in result else None


# ---------------------------------------------------------------- one pair

@dataclass
class Figures:
    trade: pd.DataFrame  # model panel input: market, exporter, hs6, year, value_usd, tonnes
    exporter_totals: pd.DataFrame  # exporter, hs6, year, world_value_usd
    year: int  # the "year" label of the latest window
    data_from: str
    data_to: str
    data_source: str
    to_save: pd.DataFrame  # rows for import_figures


def baci_rows(market: str, hs6: str) -> pd.DataFrame:
    return pd.read_parquet(TRADE_FLOWS_FILE, filters=[("market", "==", market), ("hs6", "==", hs6)])


def exporter_totals_rows(hs6: str) -> pd.DataFrame:
    return pd.read_parquet(EXPORTER_TOTALS_FILE, filters=[("hs6", "==", hs6)])


def comtrade_figures(pair: Pair, market: str, model_hs6: str, stored: pd.DataFrame, countries: Countries,
                     key: str | None, today: date) -> Figures | None:
    wanted = months_back(date(today.year, today.month, 1) - pd.DateOffset(months=1), MONTHS_WANTED)
    have = set(stored["period"].str.replace("-", "")) if not stored.empty else set()
    missing = [m for m in wanted if m not in have]
    fetched = pd.DataFrame(columns=["period", "exporter", "value_usd", "tonnes"])
    if missing and key:
        fetched = fetch_comtrade(market, pair.hs6, missing, countries, key)
    old = stored.assign(period=stored["period"].str.replace("-", ""),
                        exporter=stored["exporter"].map(countries.iso3_of))[["period", "exporter", "value_usd", "tonnes"]]
    parts = [frame for frame in (old, fetched) if not frame.empty]
    monthly = (pd.concat(parts, ignore_index=True).drop_duplicates(["period", "exporter"], keep="last")
               if parts else fetched)
    found = windows(set(monthly["period"]), today)
    to_save = fetched.assign(period=fetched["period"].str[:4] + "-" + fetched["period"].str[4:], period_kind="month",
                             source="comtrade")
    if found is None:
        return Figures(pd.DataFrame(), pd.DataFrame(), 0, "", "", "", to_save)
    latest_year = int(found[0][-1][:4])
    parts = []
    for offset, months in found.items():
        window = monthly[monthly["period"].isin(months)]
        totals = window.groupby("exporter", as_index=False).agg(
            value_usd=("value_usd", "sum"), tonnes=("tonnes", lambda t: t.sum(min_count=1)))
        parts.append(totals.assign(year=latest_year - offset))
    trade = pd.concat(parts, ignore_index=True).assign(market=market, hs6=model_hs6)
    # The exporter's sales to the whole world: BACI's latest two years (Comtrade would need a call
    # per exporting country).
    totals = exporter_totals_rows(model_hs6)
    totals = totals[totals["year"].isin([LAST_TRADE_YEAR, LAST_TRADE_YEAR - 1])]
    totals = totals.assign(year=totals["year"] - LAST_TRADE_YEAR + latest_year)
    first, last = found[0][0], found[0][-1]
    return Figures(trade, totals, latest_year, f"{first[:4]}-{first[4:]}", f"{last[:4]}-{last[4:]}", "comtrade", to_save)


def baci_figures(market: str, model_hs6: str, baci: pd.DataFrame) -> Figures:
    rows = baci[(baci["hs6"] == model_hs6) & (baci["year"] >= LAST_TRADE_YEAR - 3)]
    totals = exporter_totals_rows(model_hs6)
    to_save = rows.assign(period=rows["year"].astype(str), period_kind="year", source="baci")
    year = str(LAST_TRADE_YEAR)
    return Figures(rows, totals, LAST_TRADE_YEAR, year, year, "baci", to_save)


def json_value(value) -> float | None:
    return None if value is None or (isinstance(value, float) and np.isnan(value)) else float(value)


def connect() -> psycopg.Connection:
    url = os.environ.get("DATABASE_URL", "postgresql://exportmate:exportmate@127.0.0.1:5433/exportmate")
    return psycopg.connect(url.replace("postgresql+psycopg://", "postgresql://"))


def stored_months(db: psycopg.Connection, pair: Pair) -> pd.DataFrame:
    rows = db.execute(
        "SELECT exporter, period, value_usd, tonnes FROM import_figures "
        "WHERE market = %s AND hs6 = %s AND source = 'comtrade'", (pair.market, pair.hs6)).fetchall()
    return pd.DataFrame(rows, columns=["exporter", "period", "value_usd", "tonnes"])


def save_figures(db: psycopg.Connection, pair: Pair, rows: pd.DataFrame, countries: Countries) -> None:
    if rows.empty:
        return
    with db.cursor() as cursor:
        cursor.executemany(
            "INSERT INTO import_figures (market, exporter, hs6, period, source, period_kind, value_usd, tonnes) "
            "VALUES (%s, %s, %s, %s, %s, %s, %s, %s) ON CONFLICT (market, exporter, hs6, period, source) "
            "DO UPDATE SET value_usd = EXCLUDED.value_usd, tonnes = EXCLUDED.tonnes, fetched_at = now()",
            [(pair.market, countries.iso2_of[r.exporter], pair.hs6, r.period, r.source, r.period_kind,
              float(r.value_usd), json_value(r.tonnes))
             for r in rows.itertuples() if r.exporter in countries.iso2_of])


def save_features(db: psycopg.Connection, pair: Pair, model_hs6: str, row: pd.Series, figures: Figures) -> None:
    features = {f: json_value(row[f]) for f in FEATURES}
    db.execute(
        "INSERT INTO trade_flow_features (market, exporter, hs6, model_hs6, features, data_from, data_to, data_source) "
        "VALUES (%s, %s, %s, %s, %s, %s, %s, %s) ON CONFLICT (market, exporter, hs6) DO UPDATE SET "
        "model_hs6 = EXCLUDED.model_hs6, features = EXCLUDED.features, data_from = EXCLUDED.data_from, "
        "data_to = EXCLUDED.data_to, data_source = EXCLUDED.data_source, updated_at = now()",
        (pair.market, pair.exporter, pair.hs6, model_hs6, Jsonb(features), figures.data_from, figures.data_to,
         figures.data_source))



# ---------------------------------------------------------------- a pair

class PairFigures:
    """A pair's figures and trade features, as both models need them: the countries, HS codes and case list
    loaded once, and Comtrade's key (None: BACI only)."""

    def __init__(self, today: date, use_comtrade: bool = True):
        self.today = today
        self.countries = Countries.load()
        self.products = ModelProducts()
        self.cases = pd.read_parquet(CASES_FILE)
        self.key = comtrade_key() if use_comtrade else None

    def pair_figures(self, db: psycopg.Connection, pair: Pair, market: str, model_hs6: str) -> Figures:
        """The market's imports of the product from every exporter: Comtrade's latest 12 months (and the
        windows before them), saved to import_figures, else BACI's latest year."""
        figures = comtrade_figures(pair, market, pair.hs6, stored_months(db, pair), self.countries, self.key, self.today)
        save_figures(db, pair, figures.to_save, self.countries)
        if figures.trade.empty:
            # Comtrade's latest 12 months aren't complete or recent: BACI's latest year.
            figures = baci_figures(market, model_hs6, baci_rows(market, model_hs6))
            save_figures(db, pair, figures.to_save, self.countries)
        else:
            figures.trade["hs6"] = model_hs6
        return figures

    def flow_row(self, db: psycopg.Connection, pair: Pair, exporter: str, model_hs6: str,
                 figures: Figures) -> tuple[pd.DataFrame | None, str]:
        """The pair's features (a one-row frame of FEATURES), saved to trade_flow_features; or None and why."""
        panel = trade_features(figures.trade, figures.exporter_totals, years=[figures.year]) if not figures.trade.empty else None
        match = panel[panel["exporter"] == exporter] if panel is not None and not panel.empty else None
        if match is None or match.empty:
            sold = figures.trade[(figures.trade["exporter"] == exporter) & (figures.trade["year"] == figures.year)]["value_usd"].sum() \
                if not figures.trade.empty else 0
            # Older features would otherwise be scored again by --rescore.
            db.execute("DELETE FROM trade_flow_features WHERE market = %s AND exporter = %s AND hs6 = %s",
                       (pair.market, pair.exporter, pair.hs6))
            return None, ("Imports under $1M a year: too small for the model to score." if sold > 0
                          else "No recorded imports of this product from this country in the latest figures.")
        frame = history_features(match.reset_index(drop=True), self.cases, self.today.year)
        save_features(db, pair, model_hs6, frame.iloc[0], figures)
        return frame, ""
