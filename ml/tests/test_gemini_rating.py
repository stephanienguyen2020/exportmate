import json
from types import SimpleNamespace

import pandas as pd

from harshness import gemini_rating
from harshness.gemini_rating import RULES, GeminiRater, checked

ROW = pd.Series({
    "import_value_usd": 40e6, "import_value_vs_last_year": 2.4, "import_value_vs_3_years_ago": 3.1,
    "exporter_share_of_market": 0.35, "named_share_of_market": 0.9, "market_supplier_count": 14,
    "rest_suppliers_over_1pct": 3, "exporter_share_of_world_exports": 0.04, "unit_price_vs_market_average": 0.95,
    "market_fall_rate_before": float("nan"), "market_fall_cases_before": 0,
})


class FakeModels:
    def __init__(self, replies):
        self.replies, self.prompts = list(replies), []

    def generate_content(self, model, contents, config):
        self.prompts.append(contents)
        return SimpleNamespace(text=self.replies.pop(0))


def rater(replies) -> tuple[GeminiRater, FakeModels]:
    models = FakeModels(replies)
    gemini = GeminiRater()
    gemini.client = SimpleNamespace(models=models)
    return gemini, models


def test_a_rating_is_kept_only_when_well_formed():
    assert checked({"level": "high", "probability": 0.7, "reason": "imports doubled and few others supply it"}) == {
        "level": "high", "score": 0.7, "reasons": [{"feature": "gemini", "text": "Imports doubled and few others supply it"}],
    }
    assert checked({"level": "severe", "probability": 0.7, "reason": "x"}) is None
    assert checked({"level": "low", "probability": 1.4, "reason": "x"}) is None
    # Comtrade's figures stay out of what the app shows.
    assert checked({"level": "low", "probability": 0.2, "reason": "Vietnam sells $40M a year"})["reasons"] == []
    assert checked({"level": "low", "probability": 0.2, "reason": "40 million dollars of trade"})["reasons"] == []


def test_the_prompt_carries_the_rules_and_each_rows_figures():
    gemini = GeminiRater()
    prompt = gemini.prompt("tariff", "final", "the US", "Vietnam", "wooden furniture", [("Vietnam -> the US, HS 940360", ROW)])
    assert RULES in prompt
    assert "a tariff change, stage final, by the US on imports from Vietnam, on wooden furniture" in prompt
    assert '<row id="r0">\nVietnam -> the US, HS 940360' in prompt
    assert "2.40 times the year before" in prompt and "the market's past cases where imports fell: unknown" in prompt
    every = gemini.prompt("other", "final", "the EU", "", "wood", [("x", ROW)])
    assert "on imports from every country" in every


def test_gemini_rates_each_row_and_a_bad_answer_is_tried_again(monkeypatch):
    monkeypatch.setattr(gemini_rating, "RETRY_SECONDS", 0)
    good = json.dumps({"ratings": [{"id": "r1", "probability": 0.2, "level": "low", "reason": "many other suppliers"},
                                   {"id": "r0", "probability": 0.8, "level": "high", "reason": "a surge before it"}]})
    gemini, models = rater(["not json", good])
    ratings = gemini.rate("prompt", 3)
    assert [r and r["level"] for r in ratings] == ["high", "low", None]  # r2: no answer
    assert len(models.prompts) == 2
