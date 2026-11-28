"""Compare models for the trade defence risk model, then train the chosen one.

    uv run python -m trade_risk.train tune      # random search per model, validated on 2016, 2017 and 2018
    uv run python -m trade_risk.train compare   # walk-forward test 2019-2023 for every model, plus ablations
    (then trade_risk.final_model trains the chosen one on every labelled year)

Walk-forward: for each test year Y, a model is trained on the rows of 2013 to Y-1 only (their labels
are cases opened up to Y) and scores the rows of Y; no test year is used for tuning. Training keeps
every case row and a random NEGATIVE_SHARE of the others, weighted back up, which keeps the scores'
scale and makes training ~10x faster. Metrics per test year: average precision (the main one: how
high the real cases are ranked), AUC, and the share of real cases in the top 1% and 5% of rows.
Results go to models/trade_risk/<date>/.
"""

import argparse
import json
import os
import time
from datetime import date

import numpy as np
import pandas as pd

from trade_data.common import FEATURES_FILE, INTERIM_DIR, TRADE_RISK_MODELS_DIR
from trade_data.features import BASELINE_FEATURES, FEATURES, HISTORY_FEATURES, LABEL, TRADE_FEATURES
from trade_data.models import BOOSTED_TREES, SEED, Model, log_odds_average, metrics, rank_average

NEGATIVE_SHARE = 0.1
# Tuning: each validation year scored by a model trained on the years before it (no test year used).
TUNE_VALID_YEARS = (2016, 2017, 2018)
TEST_YEARS = (2019, 2020, 2021, 2022, 2023)
RUN_DIR = TRADE_RISK_MODELS_DIR / os.environ.get("TRADE_RISK_RUN", date.today().isoformat())
TUNED_FILE = RUN_DIR / "tuned_params.json"
COMPARE_FILE = RUN_DIR / "compare.json"
PREDICTIONS_FILE = INTERIM_DIR / "walk_forward_predictions.parquet"
TUNING_BUDGET = {"lightgbm": 25, "lightgbm_rf": 10, "xgboost": 15, "catboost": 8, "random_forest": 5}
DUTY_FEATURES = ["market_duties_in_force_on_product_against_others", "market_duties_in_force_on_heading_against_others",
                 "import_growth_vs_market_growth"]


def load_panel() -> pd.DataFrame:
    panel = pd.read_parquet(FEATURES_FILE)
    return panel[panel["label_known"]].reset_index(drop=True)


def training_sample(panel: pd.DataFrame, years, seed: int) -> pd.DataFrame:
    rows = panel[panel["year"].isin(list(years))]
    rng = np.random.default_rng(seed)
    keep = (rows[LABEL] == 1) | (rng.random(len(rows)) < NEGATIVE_SHARE)
    sample = rows[keep].copy()
    sample["weight"] = np.where(sample[LABEL] == 1, 1.0, 1.0 / NEGATIVE_SHARE)
    return sample


# ---------------------------------------------------------------- models

class Rule:
    """A hand-written score, for reference: no training."""

    def __init__(self, name: str):
        self.name = name

    def fit(self, frame, features):
        return self

    def score(self, frame):
        if self.name == "rule_share_growth":
            return frame["exporter_share_change_1y"].fillna(0).to_numpy()
        # "This market or others are already casing this product": counts first, size breaks ties.
        return (3 * frame["other_exporters_cased_on_product_last_2y"] + frame["market_cases_on_heading_last_2y"]
                + 0.5 * frame["cases_on_product_all_markets_last_2y"]
                + 0.1 * np.log10(frame["import_value_usd"].clip(lower=1))).to_numpy()


ENSEMBLES = {
    "ensemble_boosted_trees": (BOOSTED_TREES, log_odds_average),
    "ensemble_forest_and_boosted": (["random_forest", "lightgbm_rf", *BOOSTED_TREES], rank_average),
}


# ---------------------------------------------------------------- metrics

def summarise(per_year: dict[int, dict]) -> dict:
    keys = ["average_precision", "auc", "found_in_top_1pct", "found_in_top_5pct"]
    summary = {k: float(np.mean([m[k] for m in per_year.values()])) for k in keys}
    summary["cases"] = int(sum(m["cases"] for m in per_year.values()))
    return summary


# ---------------------------------------------------------------- tuning

def random_params(kind: str, rng: np.random.Generator) -> dict:
    pick = lambda values: values[rng.integers(len(values))]
    if kind == "lightgbm":
        return {"num_leaves": int(pick([7, 15, 31, 63, 127])), "learning_rate": float(pick([0.01, 0.02, 0.05, 0.1])),
                "n_estimators": int(pick([200, 400, 800, 1500])), "min_child_samples": int(pick([20, 50, 100, 200, 500])),
                "reg_lambda": float(pick([0.0, 1.0, 5.0, 20.0, 50.0])), "colsample_bytree": float(pick([0.5, 0.7, 0.9, 1.0])),
                "subsample": float(pick([0.5, 0.7, 0.9])), "min_split_gain": float(pick([0.0, 0.01, 0.1]))}
    if kind == "xgboost":
        return {"max_depth": int(pick([3, 4, 5, 6, 8])), "learning_rate": float(pick([0.01, 0.02, 0.05, 0.1])),
                "n_estimators": int(pick([200, 400, 800, 1500])), "min_child_weight": float(pick([1, 5, 20, 50, 100])),
                "reg_lambda": float(pick([1.0, 5.0, 20.0, 50.0])), "colsample_bytree": float(pick([0.5, 0.7, 0.9, 1.0])),
                "subsample": float(pick([0.5, 0.7, 0.9])), "gamma": float(pick([0.0, 0.1, 1.0]))}
    if kind == "catboost":
        return {"depth": int(pick([4, 6, 8])), "learning_rate": float(pick([0.03, 0.05, 0.1])),
                "iterations": int(pick([500, 1000, 2000])), "l2_leaf_reg": float(pick([1.0, 3.0, 10.0, 30.0])),
                "random_strength": float(pick([0.5, 1.0, 2.0])), "bagging_temperature": float(pick([0.0, 0.5, 1.0]))}
    if kind == "lightgbm_rf":
        return {"num_leaves": int(pick([63, 255, 1023, 4095])), "n_estimators": int(pick([300, 600])),
                "min_child_samples": int(pick([10, 30, 100, 300])), "colsample_bytree": float(pick([0.2, 0.3, 0.5, 0.7])),
                "subsample": float(pick([0.3, 0.5, 0.632, 0.8]))}
    if kind == "random_forest":
        return {"min_samples_leaf": int(pick([5, 10, 30, 100])), "max_features": pick(["sqrt", 0.3, 0.5]),
                "max_depth": pick([None, 12, 20])}
    if kind == "logistic_regression":
        return {"C": float(pick([0.003, 0.01, 0.03, 0.1, 1.0]))}
    raise ValueError(kind)


def tuning_score(kind: str, params: dict, samples: dict, valid: dict) -> dict:
    per_year = {}
    for year in TUNE_VALID_YEARS:
        model = Model(kind, params).fit(samples[year], FEATURES)
        per_year[year] = metrics(model.score(valid[year]), valid[year][LABEL].to_numpy())
    return summarise(per_year)


def tune(panel: pd.DataFrame, kinds: list[str] | None) -> None:
    samples = {year: training_sample(panel, range(2013, year), SEED + year) for year in TUNE_VALID_YEARS}
    valid = {year: panel[panel["year"] == year] for year in TUNE_VALID_YEARS}
    rng = np.random.default_rng(SEED)
    tuned = json.loads(TUNED_FILE.read_text()) if TUNED_FILE.exists() else {}
    budgets = {**TUNING_BUDGET, "logistic_regression": 5}
    for kind, budget in budgets.items():
        if kinds and kind not in kinds:
            continue
        trials, seen = [], set()
        # The previous best is scored again first, so a new search only replaces it by doing better.
        previous = [tuned[kind]["best"]["params"]] if kind in tuned else []
        while len(trials) < budget:
            params = previous.pop() if previous else random_params(kind, rng)
            if json.dumps(params, sort_keys=True) in seen:
                continue
            seen.add(json.dumps(params, sort_keys=True))
            started = time.time()
            result = tuning_score(kind, params, samples, valid)
            trials.append({"params": params, **result, "seconds": round(time.time() - started)})
            print(f"{kind} {len(trials)}/{budget}: AP {result['average_precision']:.4f}, top 5% {result['found_in_top_5pct']:.3f}"
                  f" ({trials[-1]['seconds']}s) {params}", flush=True)
        best = max(trials, key=lambda t: t["average_precision"])
        tuned[kind] = {"best": best, "trials": trials, "valid_years": list(TUNE_VALID_YEARS)}
        RUN_DIR.mkdir(parents=True, exist_ok=True)
        TUNED_FILE.write_text(json.dumps(tuned, indent=1))
        print(f"== {kind} best: AP {best['average_precision']:.4f} {best['params']}", flush=True)


# ---------------------------------------------------------------- walk-forward comparison

def candidates(tuned: dict) -> dict:
    best = lambda kind: tuned.get(kind, {}).get("best", {}).get("params", {})
    return {
        "rule_share_growth": (lambda: Rule("rule_share_growth"), FEATURES),
        "rule_case_history": (lambda: Rule("rule_case_history"), FEATURES),
        "logistic_regression": (lambda: Model("logistic_regression", best("logistic_regression")), FEATURES),
        "random_forest": (lambda: Model("random_forest", best("random_forest")), FEATURES),
        "lightgbm_rf": (lambda: Model("lightgbm_rf", best("lightgbm_rf")), FEATURES),
        "neural_network": (lambda: Model("neural_network"), FEATURES),
        "lightgbm": (lambda: Model("lightgbm", best("lightgbm")), FEATURES),
        "xgboost": (lambda: Model("xgboost", best("xgboost")), FEATURES),
        "catboost": (lambda: Model("catboost", best("catboost")), FEATURES),
        # Ablations, on the tuned LightGBM.
        "lightgbm_baseline_features": (lambda: Model("lightgbm", best("lightgbm")), BASELINE_FEATURES),
        "lightgbm_without_duty_features": (lambda: Model("lightgbm", best("lightgbm")), [f for f in FEATURES if f not in DUTY_FEATURES]),
        "lightgbm_trade_only": (lambda: Model("lightgbm", best("lightgbm")), TRADE_FEATURES),
        "lightgbm_history_only": (lambda: Model("lightgbm", best("lightgbm")), HISTORY_FEATURES),
    }


def compare(panel: pd.DataFrame, only: list[str] | None) -> None:
    tuned = json.loads(TUNED_FILE.read_text()) if TUNED_FILE.exists() else {}
    results = json.loads(COMPARE_FILE.read_text()) if COMPARE_FILE.exists() else {}
    predictions = pd.read_parquet(PREDICTIONS_FILE) if PREDICTIONS_FILE.exists() else None
    keep_columns = ["market", "exporter", "hs6", "year", LABEL]
    test_frames = {year: panel[panel["year"] == year] for year in TEST_YEARS}
    if predictions is None:
        predictions = pd.concat([test_frames[y][keep_columns] for y in TEST_YEARS], ignore_index=True)
    for name, (make, features) in candidates(tuned).items():
        if only and name not in only:
            continue
        per_year, scores_all, started = {}, [], time.time()
        for year in TEST_YEARS:
            train = training_sample(panel, range(2013, year), SEED + year)
            model = make().fit(train, features)
            scores = model.score(test_frames[year])
            per_year[year] = metrics(scores, test_frames[year][LABEL].to_numpy())
            scores_all.append(scores)
        predictions[name] = np.concatenate(scores_all)
        results[name] = {"summary": summarise(per_year), "per_year": per_year, "seconds": round(time.time() - started)}
        s = results[name]["summary"]
        print(f"{name}: AP {s['average_precision']:.4f}, AUC {s['auc']:.3f}, top 1% {s['found_in_top_1pct']:.3f}, "
              f"top 5% {s['found_in_top_5pct']:.3f} ({results[name]['seconds']}s)", flush=True)
        RUN_DIR.mkdir(parents=True, exist_ok=True)
        COMPARE_FILE.write_text(json.dumps(results, indent=1))
        predictions.to_parquet(PREDICTIONS_FILE, index=False)
    for name, (members, combine) in ENSEMBLES.items():
        if not all(m in predictions for m in members):
            continue
        per_year, ensemble = {}, np.zeros(len(predictions))
        for year in TEST_YEARS:
            mask = (predictions["year"] == year).to_numpy()
            ensemble[mask] = combine(*(predictions.loc[mask, m].to_numpy() for m in members))
            per_year[year] = metrics(ensemble[mask], predictions.loc[mask, LABEL].to_numpy())
        predictions[name] = ensemble
        results[name] = {"summary": summarise(per_year), "per_year": per_year, "members": members,
                         "combined_by": combine.__name__}
        s = results[name]["summary"]
        print(f"{name}: AP {s['average_precision']:.4f}, AUC {s['auc']:.3f}, top 1% {s['found_in_top_1pct']:.3f}, "
              f"top 5% {s['found_in_top_5pct']:.3f}", flush=True)
    COMPARE_FILE.write_text(json.dumps(results, indent=1))
    predictions.to_parquet(PREDICTIONS_FILE, index=False)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("stage", choices=["tune", "compare"])
    parser.add_argument("--only", nargs="*", help="run only these models")
    args = parser.parse_args()
    panel = load_panel()
    print(f"{len(panel):,} labelled rows, {int(panel[LABEL].sum()):,} with a case the next year", flush=True)
    if args.stage == "tune":
        tune(panel, args.only)
    else:
        compare(panel, args.only)


if __name__ == "__main__":
    main()
