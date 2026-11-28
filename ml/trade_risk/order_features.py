"""Order features job: fresh figures, features and risk scores for the pairs companies' orders need.

    uv run python -m trade_risk.order_features                    # monthly: orders' pairs and pairs scored before
    uv run python -m trade_risk.order_features --unscored-pairs   # backfill: orders' pairs with no score yet
    uv run python -m trade_risk.order_features --pair US:VN:441231 # one pair: destination country,
                                                                  # exporting country, HS code
    uv run python -m trade_risk.order_features --rescore          # a new model: score saved features again
    uv run python -m trade_risk.order_features --cases            # copy the case list only

Writes the app's trade risk tables (Postgres, DATABASE_URL) except `order_trade_pairs`, which the
backend keeps and this job reads for the pairs to score:
1. For each pair, downloads from UN Comtrade the months not yet in `import_figures`: the market's
   imports of the product from every exporter (the share and market features need all of them).
2. Where Comtrade has no full recent 12 months (and the 12 before them), uses BACI's latest year.
3. Saves the figures to `import_figures`.
4. Computes the model's features exactly as `trade_data/features.py` does, a 12-month total standing for a
   year, into `trade_flow_features`; the history features from the case list, up to today.
5. Copies the case list to `trade_cases` (monthly runs, or when the table is empty).
6. Scores the pair with the saved model (`trade_data/saved_model.py`; the Vertex AI endpoint once training moves
   to Google Cloud) and adds a row to `trade_risk_scores` when the score, its figures or the model
   changed.

Countries are alpha-2 codes in Postgres and ISO alpha-3 inside the model; customs unions that open
cases as one market are EU, EAEU and GCC in both. The app shows scores and reasons, never the
figures (Comtrade's terms), so reasons that would quote a dollar amount are worded without it.
Design: ml/docs/TRADE_DEFENCE_RISK_MODEL.md ("Order features job").
"""

import argparse
from datetime import date

import numpy as np
import pandas as pd
import psycopg
from psycopg.types.json import Jsonb

from trade_data.common import CASES_FILE, TRADE_RISK_MODELS_DIR
from trade_data.countries import Countries, app_market
from trade_data.features import FEATURES
from trade_data.figures import Figures, Pair, PairFigures, connect, json_value
from trade_data.reasons import reasons_for
from trade_data.saved_model import SavedModel, latest_version_dir


def save_score(db: psycopg.Connection, pair: Pair, result: dict) -> bool:
    """Adds a row when something changed since the pair's latest score; True if it did."""
    latest = db.execute(
        "SELECT level, score, model_version, data_to, note FROM trade_risk_scores "
        "WHERE market = %s AND exporter = %s AND hs6 = %s ORDER BY scored_at DESC LIMIT 1",
        (pair.market, pair.exporter, pair.hs6)).fetchone()
    current = (result["level"], result.get("score"), result["model_version"], result.get("data_to"), result.get("note"))
    if latest and latest[0] == current[0] and latest[2] == current[2] and latest[3] == current[3] and latest[4] == current[4] \
            and (latest[1] is None) == (current[1] is None) and (latest[1] is None or abs(latest[1] - current[1]) < 1e-9):
        return False
    db.execute(
        "INSERT INTO trade_risk_scores (id, market, exporter, hs6, model_hs6, level, score, percentile, reasons, note, "
        "model_version, data_from, data_to, data_source) VALUES (gen_random_uuid(), %s, %s, %s, %s, %s, %s, %s, %s, "
        "%s, %s, %s, %s, %s)",
        (pair.market, pair.exporter, pair.hs6, result.get("model_hs6"), result["level"], result.get("score"),
         result.get("percentile"), Jsonb(result.get("reasons", [])), result.get("note"), result["model_version"],
         result.get("data_from"), result.get("data_to"), result.get("data_source")))
    return True


def save_cases(db: psycopg.Connection, cases: pd.DataFrame, countries: Countries) -> int:
    table = cases.assign(market=cases["market"].map(countries.app_code), exporter=cases["exporter"].map(countries.iso2_of))
    table = table.dropna(subset=["market", "exporter", "opened_on"]).drop_duplicates(["case_id", "market", "exporter", "hs6"])
    date_or_none = lambda d: None if pd.isna(d) else d.date()
    with db.cursor() as cursor:
        cursor.execute("DELETE FROM trade_cases")
        with cursor.copy("COPY trade_cases (case_id, market, exporter, hs6, kind, opened_on, final_measure_on, revoked_on, "
                         "measure_status, duty_pct, product, source) FROM STDIN") as copy:
            for r in table.itertuples():
                copy.write_row((r.case_id, r.market, r.exporter, r.hs6, r.kind, r.opened_on.date(),
                                date_or_none(r.final_measure_on), date_or_none(r.revoked_on), r.measure_status,
                                json_value(r.duty_pct), r.product, r.source))
    return len(table)


# ---------------------------------------------------------------- the job

class Job(PairFigures):
    """The trade risk run: a pair's figures and features (PairFigures), scored by the trade risk model."""

    def __init__(self, today: date, use_comtrade: bool = True):
        super().__init__(today, use_comtrade)
        self.case_markets = set(self.cases["market"])
        self.model = SavedModel(latest_version_dir(TRADE_RISK_MODELS_DIR))

    def no_data(self, pair: Pair, note: str, model_hs6: str | None = None, level: str = "no_data") -> dict:
        return {"level": level, "note": note, "model_version": self.model.version, "model_hs6": model_hs6}

    def run_pair(self, db: psycopg.Connection, pair: Pair) -> dict:
        market = self.countries.model_market(pair.market)
        exporter = self.countries.iso3_of.get(pair.exporter)
        if not market or not exporter:
            return self.no_data(pair, "Unknown market or exporting country.")
        model_hs6 = self.products.model_code(pair.hs6)
        if not model_hs6:
            return self.no_data(pair, f"HS {pair.hs6} isn't a known product code.")
        if market not in self.case_markets:
            name = self.countries.names.get(market, market)
            return self.no_data(pair, f"{name} has opened no anti-dumping or anti-subsidy cases in our records.",
                                model_hs6, level="low")
        figures = self.pair_figures(db, pair, market, model_hs6)
        return self.score(db, pair, market, exporter, model_hs6, figures)

    def score(self, db, pair: Pair, market: str, exporter: str, model_hs6: str, figures: Figures) -> dict:
        frame, note = self.flow_row(db, pair, exporter, model_hs6, figures)
        if frame is None:
            return {**self.no_data(pair, note, model_hs6), "data_from": figures.data_from or None,
                    "data_to": figures.data_to or None, "data_source": figures.data_source or None}
        row = frame.iloc[0]
        score = float(self.model.score(frame)[0])
        percentile = self.model.percentile(np.array([score]))
        contributions = self.model.contributions(frame)[0]
        return {
            "level": str(self.model.level(np.array([score]))[0]), "score": score,
            "percentile": None if percentile is None else float(percentile[0]),
            "reasons": reasons_for(row, contributions, self.model.features, self.countries.names),
            "model_version": self.model.version, "model_hs6": model_hs6,
            "data_from": figures.data_from, "data_to": figures.data_to, "data_source": figures.data_source,
        }

    def rescore_pair(self, db: psycopg.Connection, pair: Pair) -> dict | None:
        """Score the saved features again (a new model), without downloading."""
        saved = db.execute("SELECT model_hs6, features, data_from, data_to, data_source FROM trade_flow_features "
                           "WHERE market = %s AND exporter = %s AND hs6 = %s",
                           (pair.market, pair.exporter, pair.hs6)).fetchone()
        if not saved:
            return None
        model_hs6, features, data_from, data_to, data_source = saved
        row = pd.Series({**{f: np.nan if features.get(f) is None else features[f] for f in FEATURES},
                         "market": self.countries.model_market(pair.market), "exporter": self.countries.iso3_of[pair.exporter],
                         "hs6": model_hs6})
        frame = pd.DataFrame([row])
        score = float(self.model.score(frame)[0])
        percentile = self.model.percentile(np.array([score]))
        return {
            "level": str(self.model.level(np.array([score]))[0]), "score": score,
            "percentile": None if percentile is None else float(percentile[0]),
            "reasons": reasons_for(row, self.model.contributions(frame)[0], self.model.features, self.countries.names),
            "model_version": self.model.version, "model_hs6": model_hs6,
            "data_from": data_from, "data_to": data_to, "data_source": data_source,
        }


def parse_pair(text: str, countries: Countries) -> Pair:
    """DESTINATION:EXPORTER:HS, alpha-2 countries and an HS code of at least 6 digits."""
    destination, exporter, hs = text.split(":")
    digits = "".join(c for c in hs if c.isdigit())
    market = app_market(destination, countries)
    if not market or len(digits) < 6:
        raise ValueError(f"not a pair: {text}")
    return Pair(market, exporter.upper(), digits[:6])


def known_pairs(db: psycopg.Connection) -> list[Pair]:
    """Monthly: orders' pairs, and pairs scored before (what-ifs; orders since deleted)."""
    rows = db.execute("SELECT market, exporter, hs6 FROM order_trade_pairs UNION "
                      "SELECT market, exporter, hs6 FROM trade_risk_scores ORDER BY 1, 2, 3").fetchall()
    return [Pair(*row) for row in rows]


def unscored_pairs(db: psycopg.Connection) -> list[Pair]:
    """Orders' pairs with no score yet (the backend saves them with each order)."""
    rows = db.execute(
        "SELECT DISTINCT p.market, p.exporter, p.hs6 FROM order_trade_pairs p WHERE NOT EXISTS ("
        "SELECT 1 FROM trade_risk_scores s WHERE s.market = p.market AND s.exporter = p.exporter "
        "AND s.hs6 = p.hs6) ORDER BY 1, 2, 3").fetchall()
    return [Pair(*row) for row in rows]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--pair", action="append", default=[], help="DESTINATION:EXPORTER:HS, e.g. US:VN:441231")
    parser.add_argument("--unscored-pairs", action="store_true", help="score orders' pairs that have no score yet")
    parser.add_argument("--rescore", action="store_true", help="score every saved pair's features again")
    parser.add_argument("--cases", action="store_true", help="copy the case list to trade_cases only")
    parser.add_argument("--no-comtrade", action="store_true", help="use BACI only (no Comtrade calls)")
    args = parser.parse_args()
    with connect() as db:
        if args.cases:
            countries = Countries.load()
            print(f"trade_cases: {save_cases(db, pd.read_parquet(CASES_FILE), countries):,} rows")
            return
        job = Job(date.today(), use_comtrade=not (args.no_comtrade or args.rescore))
        print(f"model {job.model.version}")
        empty_cases = db.execute("SELECT NOT EXISTS (SELECT 1 FROM trade_cases)").fetchone()[0]
        if not (args.pair or args.unscored_pairs) or empty_cases:
            print(f"trade_cases: {save_cases(db, job.cases, job.countries):,} rows")
            db.commit()
        if args.pair:
            pairs = [parse_pair(p, job.countries) for p in args.pair]
        else:
            pairs = unscored_pairs(db) if args.unscored_pairs else known_pairs(db)
        for pair in pairs:
            try:
                result = job.rescore_pair(db, pair) if args.rescore else job.run_pair(db, pair)
                if result is None:
                    print(f"{pair}: no saved features")
                    continue
                changed = save_score(db, pair, result)
                db.commit()
                print(f"{pair.market} {pair.exporter} {pair.hs6}: {result['level']}"
                      f"{'' if result.get('score') is None else f' ({result['score']:.4f})'}"
                      f" {result.get('data_source') or ''} {result.get('data_from') or ''}..{result.get('data_to') or ''}"
                      f"{'' if changed else ' (unchanged)'} {result.get('note') or ''}", flush=True)
            except Exception as error:  # one pair's failure never stops the others
                db.rollback()
                print(f"{pair}: failed: {error!r}", flush=True)


if __name__ == "__main__":
    main()
