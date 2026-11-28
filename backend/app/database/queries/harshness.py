"""The trade measures news articles report, for the harshness model (models/harshness.py)."""

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import distinct_on, insert
from sqlalchemy.orm import Session

from app.database.models import HarshnessScore, TradeMeasure


def add_trade_measures(db: Session, measures: dict[str, dict]) -> None:
    """Article id -> the measure as the scan cleaned it. An article keeps the measure it was first
    saved with."""
    if not measures:
        return
    rows = [
        {
            "article_id": article_id,
            "kind": m["kind"],
            "stage": m["stage"],
            "markets": m["markets"],
            "origins": m["origins"],
            "product": m["product"],
            "product_hs": m["productHs"],
            "duty_percent": m.get("dutyPercent"),
        }
        for article_id, m in measures.items()
    ]
    db.execute(
        insert(TradeMeasure).values(rows).on_conflict_do_nothing(index_elements=["article_id"])
    )


def list_latest_harshness_scores(db: Session, article_ids: list[str]) -> list[HarshnessScore]:
    """The latest scoring of each row (market, exporter, HS 6) of these articles' measures."""
    if not article_ids:
        return []
    stmt = (
        select(HarshnessScore)
        .where(HarshnessScore.article_id.in_(article_ids))
        .order_by(
            HarshnessScore.article_id,
            HarshnessScore.market,
            HarshnessScore.exporter,
            HarshnessScore.hs6,
            HarshnessScore.scored_at.desc(),
        )
        .ext(
            distinct_on(
                HarshnessScore.article_id,
                HarshnessScore.market,
                HarshnessScore.exporter,
                HarshnessScore.hs6,
            )
        )
    )
    return list(db.scalars(stmt))
