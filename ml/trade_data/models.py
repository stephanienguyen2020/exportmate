"""The models both trade defence models train and score with: LightGBM, XGBoost and CatBoost (and the
forests, linear and neural models the trade risk model was compared with), their log-odds average, and the
metrics they are tested on. A frame's label column is `label` (the trade risk model's by default)."""

import lightgbm as lgb
import numpy as np
import pandas as pd
import xgboost as xgb
from catboost import CatBoostClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, roc_auc_score
from sklearn.neural_network import MLPClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from trade_data.features import FEATURES, HISTORY_FEATURES, LABEL

THREADS = 16
SEED = 7
BOOSTED_TREES = ["lightgbm", "xgboost", "catboost"]
RATIO_FEATURES = [f for f in FEATURES if "_vs_" in f]
COUNT_FEATURES = ["import_value_usd", "market_import_value_usd", "exporter_rank_in_market", "market_supplier_count"] + [
    f for f in HISTORY_FEATURES if f not in ("years_since_last_case_same_market_exporter_product", "measure_in_force_same_market_exporter_product")
]


# ---------------------------------------------------------------- inputs for the linear and neural models

def linear_inputs(frame: pd.DataFrame, features: list[str]) -> np.ndarray:
    columns = {}
    for name in features:
        values = frame[name].to_numpy(dtype="float64")
        if name == "hs_chapter":
            continue
        if name in RATIO_FEATURES:
            columns[name + "_missing"] = np.isnan(values).astype(float)
            values = np.log(np.clip(np.nan_to_num(values, nan=1.0), 1e-3, 1e3))
        elif name in COUNT_FEATURES:
            values = np.log1p(np.clip(np.nan_to_num(values), 0, None))
        elif name == "years_since_last_case_same_market_exporter_product":
            columns[name + "_missing"] = np.isnan(values).astype(float)
            values = np.nan_to_num(values, nan=40.0)
        else:
            columns[name + "_missing"] = np.isnan(values).astype(float)
            values = np.clip(np.nan_to_num(values), -5, 5)
        columns[name] = values
    if "hs_chapter" in features:
        chapters = frame["hs_chapter"].to_numpy()
        for chapter in range(1, 98):
            columns[f"chapter_{chapter}"] = (chapters == chapter).astype(float)
    return np.column_stack(list(columns.values()))


class Model:
    def __init__(self, kind: str, params: dict | None = None):
        self.kind, self.params, self.estimator, self.features = kind, dict(params or {}), None, None

    def fit(self, frame: pd.DataFrame, features: list[str], label: str = LABEL):
        self.features = features
        y, w = frame[label].to_numpy(), frame["weight"].to_numpy()
        if self.kind == "lightgbm":
            self.estimator = lgb.LGBMClassifier(**{"subsample_freq": 1, "verbose": -1, "n_jobs": THREADS, "random_state": SEED, **self.params})
            self.estimator.fit(frame[features], y, sample_weight=w)
        elif self.kind == "lightgbm_rf":  # LightGBM's random forest mode: a forest that explains itself (SHAP)
            self.estimator = lgb.LGBMClassifier(**{"boosting_type": "rf", "subsample_freq": 1, "verbose": -1,
                                                   "n_jobs": THREADS, "random_state": SEED, **self.params})
            self.estimator.fit(frame[features], y, sample_weight=w)
        elif self.kind == "xgboost":
            self.estimator = xgb.XGBClassifier(**{"tree_method": "hist", "n_jobs": THREADS, "random_state": SEED, **self.params})
            self.estimator.fit(frame[features], y, sample_weight=w)
        elif self.kind == "catboost":
            categorical = ["hs_chapter"] if "hs_chapter" in features else []
            self.estimator = CatBoostClassifier(**{"verbose": 0, "thread_count": THREADS, "random_seed": SEED,
                                                   "allow_writing_files": False, **self.params})
            self.estimator.fit(frame[features], y, sample_weight=w, cat_features=categorical)
        elif self.kind == "random_forest":
            self.estimator = RandomForestClassifier(**{"n_estimators": 300, "min_samples_leaf": 30, "max_features": "sqrt",
                                                       "n_jobs": THREADS, "random_state": SEED, **self.params})
            self.estimator.fit(frame[features], y, sample_weight=w)
        elif self.kind == "logistic_regression":
            self.estimator = make_pipeline(StandardScaler(), LogisticRegression(**{"C": 0.1, "max_iter": 3000, **self.params}))
            self.estimator.fit(linear_inputs(frame, features), y, logisticregression__sample_weight=w)
        elif self.kind == "neural_network":
            self.estimator = make_pipeline(StandardScaler(), MLPClassifier(**{
                "hidden_layer_sizes": (64, 32), "alpha": 1e-3, "early_stopping": True, "max_iter": 60,
                "random_state": SEED, **self.params}))
            self.estimator.fit(linear_inputs(frame, features), y)  # MLP: the sample alone, unweighted
        else:
            raise ValueError(self.kind)
        return self

    def score(self, frame: pd.DataFrame) -> np.ndarray:
        if self.kind in ("logistic_regression", "neural_network"):
            return self.estimator.predict_proba(linear_inputs(frame, self.features))[:, 1]
        return self.estimator.predict_proba(frame[self.features])[:, 1]


def log_odds(probability: np.ndarray) -> np.ndarray:
    probability = np.clip(probability, 1e-9, 1 - 1e-9)
    return np.log(probability / (1 - probability))


def log_odds_average(*scores: np.ndarray) -> np.ndarray:
    """The probability whose log-odds is the average of the models' log-odds."""
    return 1 / (1 + np.exp(-np.mean([log_odds(s) for s in scores], axis=0)))


def rank_average(*scores: np.ndarray) -> np.ndarray:
    """The average of each model's percentile among the rows scored together."""
    return np.mean([pd.Series(s).rank(pct=True).to_numpy() for s in scores], axis=0)


class Ensemble:
    """Models trained on the same rows whose log-odds are averaged. Each boosted model estimates the
    probability of a case, so the average is one too, and its explanation (SHAP) is exactly the
    average of theirs."""

    kind = "ensemble"

    def __init__(self, members: list[Model]):
        self.members, self.features = members, None

    def fit(self, frame: pd.DataFrame, features: list[str], label: str = LABEL):
        self.features = features
        for member in self.members:
            member.fit(frame, features, label)
        return self

    def score(self, frame: pd.DataFrame) -> np.ndarray:
        return log_odds_average(*(member.score(frame) for member in self.members))


# Compared from the members' walk-forward scores. Forests' scores aren't probabilities, so a mix with
# them averages ranks, which needs every row of a year at once (fine for a test, not for one order).

# ---------------------------------------------------------------- metrics

def share_found_in_top(scores: np.ndarray, labels: np.ndarray, share: float) -> float:
    top = np.argsort(-scores, kind="stable")[: max(1, int(len(scores) * share))]
    return float(labels[top].sum() / max(labels.sum(), 1))


def metrics(scores: np.ndarray, labels: np.ndarray) -> dict:
    return {
        "rows": int(len(labels)), "cases": int(labels.sum()),
        "average_precision": float(average_precision_score(labels, scores)),
        "auc": float(roc_auc_score(labels, scores)),
        "found_in_top_1pct": share_found_in_top(scores, labels, 0.01),
        "found_in_top_5pct": share_found_in_top(scores, labels, 0.05),
    }
