"""Harshness scores for the trade measures news articles report. The news scan saves each article's measure
in Postgres (`trade_measures`) and starts the Order features job with `--unscored-measures`; this scores the
measures with no score yet, as `--unscored-pairs` does the orders' pairs (`trade_risk/order_features.py`).

1. The measure becomes rows, one per market x origin x HS 6 (MAX_ROWS at most): a 4-digit HS code becomes
   the 6-digit codes under it that the market imports most from the named origins (BACI's latest year),
   and a measure on every country (a safeguard) is scored for the market's SAFEGUARD_TOP_ORIGINS biggest
   suppliers of the product, as in training, and first for every company's own orders under it (their
   pairs in `order_trade_pairs`), so each company's alert finds its own row.
2. Each row gets the harshness model's features with the code that built its training rows
   (`harshness/train.py`): the trade risk features of the pair (the Order features job's figures: Comtrade's
   latest 12 months, else BACI's latest year), the case's history up to today, the market's shape and
   how often imports fell after the market's earlier cases.
3. The saved harshness model (`harshness final`, models/harshness/<run>/) scores each row, and the row is
   added to `harshness_scores` (Postgres) with its level and reasons.

Anti-dumping, anti-subsidy and safeguard measures are the model's. Other kinds (tariffs, bans, quotas, product
rules) are rated by Gemini from the same rows and figures, with the rules the model learned
(`gemini_rating.py`; `scored_by` gemini). Scores and reasons only, never the figures (Comtrade's terms).
Design: ml/docs/HARSHNESS_MODEL.md.
"""

import argparse
from dataclasses import dataclass
from datetime import date

import numpy as np
import pandas as pd
import psycopg
from psycopg.types.json import Jsonb

from harshness.cases import HARSHNESS_CASES_FILE
from harshness.gemini_rating import GeminiRater
from harshness.train import (
    HARSHNESS_FILE,
    HARSHNESS_MODELS_DIR,
    MARKET_SHAPE_FEATURES,
    SAFEGUARD_TOP_ORIGINS,
    market_shape,
    past_duty_rates,
    past_fall_rates,
)
from trade_data.common import LAST_TRADE_YEAR, TRADE_FLOWS_FILE
from trade_data.countries import Countries, app_market
from trade_data.figures import Pair, PairFigures, connect, json_value
from trade_data.reasons import reasons_for
from trade_data.saved_model import SavedModel, latest_version_dir

# The scan's words for the kinds the model scores, and the case table's.
MODEL_KINDS = {"anti_dumping": "AD", "anti_subsidy": "CVD", "safeguard": "SG"}
MAX_ROWS = 20
CODES_PER_HEADING = 5


def percent(x: float) -> str:
    return f"{x:.0%}"


# The harshness model's own features, in words (the trade risk features use explain.REASON_TEXT).
HARSHNESS_REASON_TEXT = {
    "named_share_of_market": lambda x, r: f"the countries this case names supply {percent(x)} of {r['market']}'s imports of it" if x >= 0.5 else None,
    "top_rest_share_of_market": lambda x, r: f"no other supplier holds more than {percent(x)} of {r['market']}'s imports of it" if x < 0.1 else None,
    "rest_suppliers_over_1pct": lambda x, r: f"only {x:.0f} other countries supply over 1% of it" if x <= 5 else None,
    "market_fall_rate_before": lambda x, r: f"imports fell after {percent(x)} of {r['market']}'s past cases" if x >= 0.4 else None,
    "origin_fall_rate_before": lambda x, r: f"imports fell after {percent(x)} of past cases against {r['exporter']}" if x >= 0.4 else None,
    "chapter_fall_rate_before": lambda x, r: f"imports fell after {percent(x)} of past cases on products of HS chapter {r['hs6'][:2]}" if x >= 0.4 else None,
    "market_duty_rate_before": lambda x, r: f"{percent(x)} of {r['market']}'s past cases ended in a duty" if x >= 0.6 else None,
    "market_kind_duty_rate_before": lambda x, r: f"{percent(x)} of {r['market']}'s past cases of this kind ended in a duty" if x >= 0.6 else None,
    "origin_duty_rate_before": lambda x, r: f"{percent(x)} of past cases against {r['exporter']} ended in a duty" if x >= 0.6 else None,
    "market_chapter_duty_rate_before": lambda x, r: f"{percent(x)} of {r['market']}'s past cases on HS chapter {r['hs6'][:2]} ended in a duty" if x >= 0.6 else None,
    "origins_in_investigation": lambda x, r: f"the case names {x:.0f} countries" if x >= 3 else None,
    # Trade risk features worded for harshness: few suppliers means the named ones' sales fall more often.
    "market_supplier_count": lambda x, r: f"only {x:.0f} countries supply it to {r['market']}" if x <= 20 else None,
    "hs_chapter": lambda x, r: None,
}


@dataclass(frozen=True)
class Measure:
    """A row of `trade_measures`: what the scan wrote down (backend news_scan_rules.clean_measure)."""

    article_id: str
    kind: str
    stage: str
    markets: tuple[str, ...]  # alpha-2, or EU
    origins: tuple[str, ...]  # alpha-2; none: every country
    product_hs: tuple[str, ...]  # 4 or 6 digits
    product: str = ""  # the goods it covers, in the article's words


@dataclass(frozen=True)
class Row:
    pair: Pair  # app codes: market, exporter alpha-2, HS 6
    market: str  # the model's codes: alpha-3 or a union
    exporter: str


def market_supplies(market: str) -> pd.DataFrame:
    """BACI's latest year of the market's imports: exporter (alpha-3), hs6 (HS 2012), value_usd."""
    rows = pd.read_parquet(TRADE_FLOWS_FILE, filters=[("market", "==", market), ("year", "==", LAST_TRADE_YEAR)])
    return rows[["exporter", "hs6", "value_usd"]]


def measure_rows(measure: Measure, countries: Countries, supplies, ordered=lambda market: []) -> tuple[list[Row], list[str]]:
    """The rows to score, and what was left out and why. `supplies(model_market)` gives a market's imports
    (market_supplies); `ordered(market)` the (exporter, HS 6) pairs companies' orders ship to that market
    (order_pairs), added first for a measure on every country so the row limit never drops them."""
    rows: list[Row] = []
    origins = [countries.iso3_of.get(o) for o in measure.origins]
    skipped = [f"unknown origin {o}" for o, iso3 in zip(measure.origins, origins) if not iso3]
    origins = [o for o in origins if o]
    for code in measure.markets:
        app = app_market(code, countries)
        market = countries.model_market(code) if app else None
        if not market:
            skipped.append(f"unknown market {code}")
            continue
        supply = supplies(market)
        if not origins:
            for exporter2, hs6 in ordered(app):
                exporter = countries.iso3_of.get(exporter2)
                if exporter and exporter != market and any(hs6.startswith(hs) for hs in measure.product_hs):
                    rows.append(Row(Pair(app, exporter2, hs6), market, exporter))
        for hs in measure.product_hs:
            if len(hs) == 6:
                codes = [hs]
            else:  # a heading: the codes under it the market imports most from the named origins
                under = supply[supply["hs6"].str.startswith(hs)]
                if origins:
                    under = under[under["exporter"].isin(origins)]
                codes = under.groupby("hs6")["value_usd"].sum().nlargest(CODES_PER_HEADING).index.tolist()
                if not codes:
                    skipped.append(f"no imports under HS {hs}")
            for hs6 in codes:
                exporters = origins or (supply[supply["hs6"] == hs6].nlargest(SAFEGUARD_TOP_ORIGINS, "value_usd")["exporter"].tolist())
                for exporter in exporters:
                    alpha2 = countries.iso2_of.get(exporter)
                    if alpha2 and exporter != market:
                        rows.append(Row(Pair(app, alpha2, hs6), market, exporter))
    unique = list(dict.fromkeys(rows))
    if len(unique) > MAX_ROWS:
        skipped.append(f"{len(unique) - MAX_ROWS} rows over the limit of {MAX_ROWS}")
    return unique[:MAX_ROWS], skipped


def named_origins_now(cases: pd.DataFrame, market: str, model_hs6: str, today: date) -> set[str]:
    """Origins any case named on the market's product this year or last (training's `named_origins`)."""
    recent = cases[(cases["market"] == market) & (cases["hs6"] == model_hs6) & (cases["year"] >= today.year - 1)]
    return set(recent["exporter"])


class HarshnessScorer:
    def __init__(self, pairs: PairFigures):
        self.pairs = pairs
        self.model = SavedModel(latest_version_dir(HARSHNESS_MODELS_DIR))
        self.cases = pd.read_parquet(HARSHNESS_CASES_FILE)
        self.history = pd.read_parquet(HARSHNESS_FILE)
        self.supplies: dict[str, pd.DataFrame] = {}
        self.gemini = GeminiRater()

    def supply(self, market: str) -> pd.DataFrame:
        if market not in self.supplies:
            self.supplies[market] = market_supplies(market)
        return self.supplies[market]

    def score_measure(self, db: psycopg.Connection, measure: Measure) -> list[dict]:
        """Scores (the model's kinds) or rates (Gemini, the rest) and saves every row of the measure;
        returns what was saved."""
        # The case kind the features are built as: a measure on named origins is like an anti-dumping
        # case, one on every country like a safeguard.
        kind = MODEL_KINDS.get(measure.kind) or ("AD" if measure.origins else "SG")
        rows, skipped = measure_rows(measure, self.pairs.countries, self.supply, lambda market: order_pairs(db, market))
        if skipped:
            print(f"{measure.article_id}: left out {'; '.join(skipped)}")
        today = self.pairs.today
        # As in training: the origins the case names in its market, and the products it names per origin.
        origins = {m: len({r.exporter for r in rows if r.market == m}) for m in {r.market for r in rows}}
        products = {(r.market, r.exporter): 0 for r in rows}
        for r in rows:
            products[(r.market, r.exporter)] += 1
        built = [self.row_features(db, measure, kind, r, today, origins[r.market], products[(r.market, r.exporter)]) for r in rows]
        if measure.kind in MODEL_KINDS:
            results = [b if "row" not in b else self.model_score(b) for b in built]
        else:
            results = self.gemini_ratings(measure, rows, built)
        for r, result in zip(rows, results, strict=True):
            save_measure_score(db, measure, r.pair, result)
        return [{**result, "market": r.pair.market, "exporter": r.pair.exporter, "hs6": r.pair.hs6}
                for r, result in zip(rows, results, strict=True)]

    def row_features(self, db, measure: Measure, kind: str, r: Row, today: date, origins: int, products: int) -> dict:
        """The row's features (`row`) with its figures' period, or a no_data result saying why there are none."""
        model_hs6 = self.pairs.products.model_code(r.pair.hs6)
        if not model_hs6:
            return self.no_data(f"HS {r.pair.hs6} isn't a known product code.")
        figures = self.pairs.pair_figures(db, r.pair, r.market, model_hs6)
        period = {"data_from": figures.data_from or None, "data_to": figures.data_to or None, "data_source": figures.data_source or None}
        frame, note = self.pairs.flow_row(db, r.pair, r.exporter, model_hs6, figures)
        if frame is None:
            return {**self.no_data(note, model_hs6), **period}
        row = frame.iloc[0].copy()
        safeguard = kind == "SG"
        case = pd.DataFrame([{"case_id": "new", "market": r.market, "kind": kind, "exporter": "ALL" if safeguard else r.exporter,
                              "hs6": model_hs6, "opened_on": pd.Timestamp(today), "year": today.year}])
        for name, value in past_duty_rates(case).iloc[0].items():
            if name != "case_id":
                row[name] = value
        fall_case = case.assign(exporter=r.exporter)
        for name, value in past_fall_rates(fall_case, self.history).iloc[0].items():
            if name != "case_id":
                row[name] = value
        row["is_anti_subsidy"] = float(kind == "CVD")
        row["is_safeguard"] = float(safeguard)
        row["origins_in_investigation"] = float(origins)
        row["products_in_investigation"] = float(products)
        names = {"ALL"} if safeguard else {r.exporter} | {self.pairs.countries.iso3_of.get(o, o) for o in measure.origins} \
            | named_origins_now(self.cases, r.market, model_hs6, today)
        before = figures.trade[figures.trade["year"] == figures.year]
        before_flows = dict(zip(before["exporter"], before["value_usd"]))
        shape = market_shape(before_flows, names, r.exporter)
        for name, value in zip(MARKET_SHAPE_FEATURES, shape):
            row[name] = value
        return {"row": row, "model_hs6": model_hs6, **period}

    def model_score(self, built: dict) -> dict:
        row = built["row"]
        scored = pd.DataFrame([row])
        missing = [f for f in self.model.features if f not in scored]
        if missing:
            raise ValueError(f"features not built: {missing}")
        score = float(self.model.score(scored)[0])
        contributions = self.model.contributions(scored)[0]
        return {
            "level": str(self.model.level(np.array([score]))[0]), "score": score, "scored_by": "model",
            "reasons": reasons_for(row, contributions, self.model.features, self.pairs.countries.names, HARSHNESS_REASON_TEXT),
            "model_version": self.model.version, **{k: v for k, v in built.items() if k != "row"},
        }

    def gemini_ratings(self, measure: Measure, rows: list[Row], built: list[dict]) -> list[dict]:
        """Gemini rates the rows with figures in one call; rows without figures keep their no_data result."""
        names = self.pairs.countries.names
        rated = [(r, b) for r, b in zip(rows, built, strict=True) if "row" in b]
        answers = []
        if rated:
            labelled = [(f"{names.get(r.exporter, r.exporter)} -> {names.get(r.market, r.market)}, HS {r.pair.hs6}", b["row"])
                        for r, b in rated]
            countries = self.pairs.countries
            markets = ", ".join(sorted({names.get(r.market, r.market) for r in rows}))
            origins = ", ".join(names.get(countries.iso3_of.get(o, o), o) for o in measure.origins)
            prompt = self.gemini.prompt(measure.kind, measure.stage, markets, origins, measure.product, labelled)
            answers = self.gemini.rate(prompt, len(labelled))
        by_row = {id(b): a for (_, b), a in zip(rated, answers, strict=True)}
        results = []
        for b in built:
            period = {k: v for k, v in b.items() if k not in ("row", "level", "note", "model_version")}
            if "row" not in b:
                results.append({**b, "scored_by": "gemini", "model_version": self.gemini.model})
            elif by_row.get(id(b)) is None:
                results.append({"level": "no_data", "note": "Gemini gave no usable rating.", "scored_by": "gemini",
                                "model_version": self.gemini.model, **period})
            else:
                results.append({**by_row[id(b)], "scored_by": "gemini", "model_version": self.gemini.model, **period})
        return results

    def no_data(self, note: str, model_hs6: str | None = None) -> dict:
        return {"level": "no_data", "note": note, "model_version": self.model.version, "model_hs6": model_hs6}


def order_pairs(db: psycopg.Connection, market: str) -> list[tuple[str, str]]:
    """The (exporter, HS 6) pairs companies' orders ship to `market` (order_trade_pairs, the backend's)."""
    return [tuple(row) for row in db.execute(
        "SELECT DISTINCT exporter, hs6 FROM order_trade_pairs WHERE market = %s ORDER BY 1, 2", (market,)).fetchall()]


MEASURE_COLUMNS = "article_id, kind, stage, markets, origins, product_hs, product"


def unscored_measures(db: psycopg.Connection) -> list[Measure]:
    """The measures in `trade_measures` with a market and an HS code and no score yet, oldest first."""
    rows = db.execute(
        f"SELECT {MEASURE_COLUMNS} FROM trade_measures m WHERE cardinality(m.markets) > 0 AND cardinality(m.product_hs) > 0 "
        "AND NOT EXISTS (SELECT 1 FROM harshness_scores s WHERE s.article_id = m.article_id) ORDER BY m.created_at").fetchall()
    return [measure_of(row) for row in rows]


def measures_of_articles(db: psycopg.Connection, article_ids: list[str]) -> list[Measure]:
    rows = db.execute(f"SELECT {MEASURE_COLUMNS} FROM trade_measures WHERE article_id = ANY(%s)", (article_ids,)).fetchall()
    return [measure_of(row) for row in rows]


def measure_of(row: tuple) -> Measure:
    article_id, kind, stage, markets, origins, product_hs, product = row
    return Measure(article_id, kind, stage, tuple(markets), tuple(origins), tuple(product_hs), product or "")


def save_measure_score(db: psycopg.Connection, measure: Measure, pair: Pair, result: dict) -> None:
    db.execute(
        "INSERT INTO harshness_scores (id, article_id, market, exporter, hs6, model_hs6, level, score, reasons, "
        "note, scored_by, model_version, data_from, data_to, data_source) VALUES (gen_random_uuid(), %s, %s, %s, %s, "
        "%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)",
        (measure.article_id, pair.market, pair.exporter, pair.hs6, result.get("model_hs6"),
         result["level"], json_value(result.get("score")), Jsonb(result.get("reasons", [])), result.get("note"),
         result.get("scored_by", "model"), result["model_version"], result.get("data_from"), result.get("data_to"),
         result.get("data_source")))


def main() -> None:
    parser = argparse.ArgumentParser(description="Score the trade measures the news scan saved (trade_measures).")
    parser.add_argument("--unscored-measures", action="store_true", help="score the measures with no score yet")
    parser.add_argument("--measure-article", action="append", default=[], help="score this article's measure (again)")
    parser.add_argument("--no-comtrade", action="store_true", help="use BACI only (no Comtrade calls)")
    args = parser.parse_args()
    with connect() as db:
        scorer = HarshnessScorer(PairFigures(date.today(), use_comtrade=not args.no_comtrade))
        print(f"harshness model {scorer.model.version}")
        measures = measures_of_articles(db, args.measure_article) if args.measure_article else unscored_measures(db)
        for measure in measures:
            try:
                results = scorer.score_measure(db, measure)
                db.commit()
                for r in results:
                    print(f"{measure.article_id} {measure.kind} {r['market']} {r['exporter']} {r['hs6']}: {r['level']}"
                          f"{'' if r.get('score') is None else f' ({r['score']:.3f})'} by {r.get('scored_by')} {r.get('note') or ''}",
                          flush=True)
            except Exception as error:  # noqa: BLE001 - one measure's failure never stops the others
                db.rollback()
                print(f"measure failed: {error!r}", flush=True)
