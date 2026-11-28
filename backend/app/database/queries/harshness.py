"""The trade measures news articles report, for the harshness model (models/harshness.py)."""

from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from app.database.models import TradeMeasure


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
