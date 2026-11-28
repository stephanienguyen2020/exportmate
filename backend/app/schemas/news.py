import uuid
from datetime import date, datetime
from typing import Literal

from pydantic import Field

from app.schemas.common import CamelCaseModel


class NewsReviewerOut(CamelCaseModel):
    id: uuid.UUID
    name: str


class NewsReviewOut(CamelCaseModel):
    verdict: Literal["relevant", "not_relevant"]
    note: str | None
    reviewed_by: NewsReviewerOut
    reviewed_at: datetime


class NewsPathStepOut(CamelCaseModel):
    """One step of the knowledge graph path that led to a suggestion."""

    kind: Literal["mention", "supplier", "product", "order"]
    label: str
    link: str | None  # how it follows from the step before, e.g. "used to make"
    source_title: str | None
    source_url: str | None
    quote: str | None
    key: str | None = None  # the graph node, for a product step
    doubt: str | None = None  # people often rejected the link to this step


class NewsOrderMatchOut(CamelCaseModel):
    """One order a News watch alert may affect: suggested by ExportMate, linked by a person,
    or both, with the person's verdict once given."""

    impact_id: str
    order_id: str  # the order's external ID, as in /orders/{id}
    product: str
    destination: str
    market: str | None
    ship_date: date
    suggested: bool
    reason: str
    review: NewsReviewOut | None
    # How the graph reached the order; empty for an order a person linked.
    path: list[NewsPathStepOut] = Field(default_factory=list)


class HarshnessRowOut(CamelCaseModel):
    """One scored row of the trade measure an alert reports: how harsh it is for that market,
    exporting country and HS 6 (the same for every company)."""

    market: str
    exporter: str
    hs6: str
    level: Literal["high", "medium", "low"]
    score: float | None
    reasons: list[str]
    scored_by: str  # model, or gemini
    model_version: str


class AlertSeverityOut(CamelCaseModel):
    """An alert's severity for the caller's company (services/alert_severity.py): the measure's
    harshness, adjusted by the company's open orders it reaches. Absent for an alert whose
    measure has no score yet; News watch then shows the scan's level."""

    impact_id: str
    level: Literal["high", "medium", "low"]
    reason: str
    harshness: HarshnessRowOut
    own_order_row: bool  # the harshness is the row of one of the company's own orders
    orders_soon: int  # open orders it reaches shipping within 90 days


class NewsMatchesOut(CamelCaseModel):
    news_available: bool  # False when News watch's Firestore couldn't be read
    matches: list[NewsOrderMatchOut]
    severities: list[AlertSeverityOut] = Field(default_factory=list)


class VerdictCountsOut(CamelCaseModel):
    confirmed: int
    rejected: int


class AccuracyByWayOut(VerdictCountsOut):
    via: Literal["supplier", "hs", "linked"]  # linked: a person added the order


class AccuracyByLinkOut(VerdictCountsOut):
    """One chain link ('Logs (HS 4403)' used to make 'Veneer sheets (HS 4408)') in the
    supplier paths people judged."""

    from_label: str
    to_label: str
    from_key: str | None = None  # graph nodes; None for paths stored before keys
    to_key: str | None = None
    doubt: str | None = None
    link: str  # "used to make", "leaves"


class NewsMatchAccuracyOut(CamelCaseModel):
    by_way: list[AccuracyByWayOut]
    by_link: list[AccuracyByLinkOut]  # most rejected first


class NewsReviewIn(CamelCaseModel):
    verdict: Literal["relevant", "not_relevant"]
    note: str | None = Field(default=None, max_length=500)
