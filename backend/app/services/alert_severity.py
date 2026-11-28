"""A News watch alert's severity for one company: the harshness of the trade measure the article
reports (the harshness model's scores, shared by every company: `harshness_scores`, written by
ml/harshness/scoring.py), adjusted by how much the measure touches this company's orders. Design:
ml/docs/HARSHNESS_MODEL.md ("The company rule").

1. Harshness: the row for one of the company's own orders (its market, exporting country and HS 6),
   else the case's harshest row.
2. Up one level when an open order the news reaches ships within SOON_DAYS, unless the only way to
   it is a link people often reject (a confirmed order always counts).
3. Down one level when the news reaches none of the company's open orders.
An alert whose measure has no score yet (not scored, or a kind the model doesn't cover) has no
severity here, and News watch keeps the scan's level.
"""

from dataclasses import dataclass
from datetime import date

from app.database.models import HarshnessScore, Order
from app.schemas.news import AlertSeverityOut, HarshnessRowOut

LEVELS = ("low", "medium", "high")
SOON_DAYS = 90
NAMES = {
    "EU": "the EU",
    "EAEU": "the Eurasian Economic Union",
    "GCC": "the Gulf states",
    "US": "the US",
    "GB": "the UK",
}


@dataclass(frozen=True)
class ReachedOrder:
    """An open order the alert reaches: suggested by the graph walk and not rejected, or confirmed
    (or linked) by a person."""

    order: Order
    pair: tuple[str, str, str] | None  # market, exporter, HS 6 (order_trade_pairs)
    confirmed: bool
    doubted: bool  # the walk reached it only through a link people often reject


def _name(code: str, names: dict[str, str]) -> str:
    return NAMES.get(code) or names.get(code) or code


def _plural(n: int, word: str) -> str:
    return f"{n} {word}{'' if n == 1 else 's'}"


def alert_severity(
    impact_id: str,
    rows: list[HarshnessScore],
    reached: list[ReachedOrder],
    today: date,
    names: dict[str, str],
) -> AlertSeverityOut | None:
    """The company's severity for one alert from its measure's scored rows, or None without any."""
    scored = [r for r in rows if r.level in LEVELS]
    if not scored:
        return None
    by_pair = {(r.market, r.exporter, r.hs6): r for r in scored}
    own = [by_pair[o.pair] for o in reached if o.pair in by_pair]
    row = max(own or scored, key=lambda r: (LEVELS.index(r.level), r.score or 0.0))
    harshness = LEVELS.index(row.level)

    soon = [
        o
        for o in reached
        if (o.order.ship_date - today).days <= SOON_DAYS and (o.confirmed or not o.doubted)
    ]
    doubted_soon = [
        o for o in reached if (o.order.ship_date - today).days <= SOON_DAYS and o not in soon
    ]
    if soon:
        level = min(harshness + 1, len(LEVELS) - 1)
        exposure = f"{_plural(len(soon), 'open order')} it reaches {'ships' if len(soon) == 1 else 'ship'} within {SOON_DAYS} days"
    elif not reached:
        level = max(harshness - 1, 0)
        exposure = "it reaches none of your open orders"
    elif doubted_soon:
        level = harshness
        exposure = "it reaches orders shipping soon only through a link people often reject"
    else:
        level = harshness
        exposure = f"the open orders it reaches ship more than {SOON_DAYS} days from now"

    product = f"{_name(row.exporter, names)}'s HS {row.hs6} into {_name(row.market, names)}"
    which = "your order's product" if own else "the case's harshest product"
    texts = [r["text"] for r in row.reasons or [] if r.get("text")]
    reason = f"{row.level.capitalize()} harshness for {product} ({which}); {exposure}."
    return AlertSeverityOut(
        impact_id=impact_id,
        level=LEVELS[level],
        reason=reason,
        harshness=HarshnessRowOut(
            market=row.market,
            exporter=row.exporter,
            hs6=row.hs6,
            level=row.level,
            score=row.score,
            reasons=texts,
            scored_by=row.scored_by,
            model_version=row.model_version,
        ),
        own_order_row=bool(own),
        orders_soon=len(soon),
    )
