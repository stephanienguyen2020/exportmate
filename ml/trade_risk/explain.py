"""Why a score is high, in words, and the past cases closest to it.

Reasons come from the model's own explanation of each prediction (SHAP contributions, which trees
compute exactly): the features that pushed this row's score up the most, written as sentences.
"""

import numpy as np
import pandas as pd

from trade_data.reasons import REASON_TEXT


def reasons(rows: pd.DataFrame, contributions: np.ndarray, features: list[str], limit: int = 3) -> list[list[str]]:
    """For each row, up to `limit` sentences for the features that raised its score the most."""
    result = []
    for position, (_, row) in enumerate(rows.iterrows()):
        order = np.argsort(-contributions[position])
        sentences = []
        for index in order:
            if contributions[position, index] <= 0 or len(sentences) == limit:
                break
            text = REASON_TEXT.get(features[index], lambda x, r: None)(row[features[index]], row)
            if text:
                sentences.append(text)
        result.append(sentences)
    return result


def similar_cases(cases: pd.DataFrame, market: str, exporter: str, hs6: str, before_year: int, limit: int = 3) -> pd.DataFrame:
    """The closest earlier cases: this market's cases on the product against this exporter first, then
    against others, then other markets' cases on it (against this exporter first), then related
    products (same heading) in this market; the most recent first within each."""
    earlier = cases[cases["year"] <= before_year]
    same_market, same_exporter = earlier["market"] == market, earlier["exporter"] == exporter
    same_product = earlier["hs6"] == hs6
    tiers = [
        earlier[same_market & same_exporter & same_product],
        earlier[same_market & same_product],
        earlier[~same_market & same_exporter & same_product],
        earlier[~same_market & same_product],
        earlier[same_market & (earlier["hs6"].str[:4] == hs6[:4])],
    ]
    found = pd.concat([t.assign(tier=i) for i, t in enumerate(tiers)]).drop_duplicates("case_id")
    found = found.sort_values(["tier", "opened_on"], ascending=[True, False]).head(limit)
    outcome = np.where(found["final_measure_on"].notna(), "duty imposed", np.where(found["year"] >= before_year - 1, "pending", "no duty"))
    return found.assign(outcome=outcome)[["case_id", "kind", "market", "exporter", "hs6", "year", "product", "outcome", "duty_pct"]]
