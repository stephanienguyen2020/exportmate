"""The harshness model (severity v2): the trade measures news articles report, and how harsh each
is for one market, exporting country and product. The news scan writes `trade_measures`; the Order
features job (ml/harshness/scoring.py) scores the measures with no score yet into `harshness_scores`.
Countries are ISO alpha-2 codes, or EU / EAEU / GCC. Design: ml/docs/HARSHNESS_MODEL.md.
"""

import uuid
from datetime import datetime

from sqlalchemy import Float, Index, String, Text
from sqlalchemy.dialects.postgresql import ARRAY, JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.database.models.base import Base, created_column, id_column


class TradeMeasure(Base):
    """The trade measure one article reports, as the news scan wrote it down (the first company's
    assessment that gave one; news_scan_rules.clean_measure). Every company's alert about the
    article shares it. Kept as the record of the news: never deleted."""

    __tablename__ = "trade_measures"
    article_id: Mapped[str] = mapped_column(String(40), primary_key=True)
    # anti_dumping, anti_subsidy, safeguard (the model's kinds), tariff, ban, quota or other.
    kind: Mapped[str] = mapped_column(String(20), nullable=False)
    # petition, opening, preliminary, final, review, revoked or unknown.
    stage: Mapped[str] = mapped_column(String(20), nullable=False)
    markets: Mapped[list[str]] = mapped_column(ARRAY(String(4)), nullable=False)
    # None named: every country (a safeguard).
    origins: Mapped[list[str]] = mapped_column(ARRAY(String(2)), nullable=False)
    product: Mapped[str] = mapped_column(Text, nullable=False, default="")
    # 4- or 6-digit HS codes; each 6-digit code (or the codes under a heading) is a row to score.
    product_hs: Mapped[list[str]] = mapped_column(ARRAY(String(6)), nullable=False)
    duty_percent: Mapped[float | None] = mapped_column(Float)
    created_at: Mapped[datetime] = created_column()


class HarshnessScore(Base):
    """One scoring of one row of a trade measure: how harsh it is for that market, exporting
    country and product. Rows are only added; the latest per row is the answer."""

    __tablename__ = "harshness_scores"
    id: Mapped[uuid.UUID] = id_column()
    article_id: Mapped[str] = mapped_column(String(40), nullable=False)
    market: Mapped[str] = mapped_column(String(4), nullable=False)
    exporter: Mapped[str] = mapped_column(String(2), nullable=False)
    hs6: Mapped[str] = mapped_column(String(6), nullable=False)
    model_hs6: Mapped[str | None] = mapped_column(String(6))
    # high, medium, low, or no_data (no recent figures, or a flow too small to score).
    level: Mapped[str] = mapped_column(String(10), nullable=False)
    # The model's probability that the exporter's imports into the market fall by half against
    # the rest of the market within 2 years.
    score: Mapped[float | None] = mapped_column(Float)
    # [{"feature", "text", "contribution"}], the features that raised the score most.
    reasons: Mapped[list] = mapped_column(JSONB, nullable=False, default=list)
    note: Mapped[str | None] = mapped_column(Text)
    # model, or gemini for the kinds the model doesn't cover.
    scored_by: Mapped[str] = mapped_column(String(10), nullable=False)
    model_version: Mapped[str] = mapped_column(String(40), nullable=False)
    data_from: Mapped[str | None] = mapped_column(String(7))
    data_to: Mapped[str | None] = mapped_column(String(7))
    data_source: Mapped[str | None] = mapped_column(String(10))
    scored_at: Mapped[datetime] = created_column()
    __table_args__ = (
        Index("ix_harshness_scores_article", "article_id", "scored_at"),
        Index("ix_harshness_scores_pair", "market", "exporter", "hs6"),
    )
