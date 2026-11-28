"""The daily news scan (moved from the AI service's scan.js): read the enabled sources, ask Gemini
which items each new article could affect in each company's goods (services/news_goods.py; the
demo company's are the sample stock), and store the articles, alerts and scan in Firestore; then
make them searchable by the assistant (core/rag_index.py).

Articles are assessed once: a scan skips any article an earlier scan analysed, so it reads every
article in the feeds it hasn't seen, back to the age rule. An article Gemini couldn't assess for
some company, and one Model Armor couldn't screen, stays unseen, so the next scan retries it.

It runs as the Cloud Run job exportmate-backend-news-scan (app/run_news_scan.py): Cloud Scheduler
starts it daily, and "Scan now" (POST /news-scans) starts it after taking the lock. One scan runs
at a time: the lock (Firestore `locks/scan`) is claimed in a transaction."""

import logging
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime, timedelta

from google.api_core.exceptions import NotFound
from sqlalchemy.exc import SQLAlchemyError

from app.core import gemini
from app.core.config import get_settings
from app.core.errors import AppError
from app.core.feeds import fetch_feed
from app.core.model_armor import ModelArmor, Screening
from app.core.rag_index import (
    RagEngine,
    alert_doc,
    article_doc,
    index_docs,
    sync_goods_docs,
    sync_source_docs,
)
from app.core.trade_risk_job import start_unscored_measures
from app.core.untrusted_text import find_injection
from app.database.news_store import NewsStore, get_news_store
from app.database.queries import harshness as harshness_queries
from app.database.session import open_session
from app.services.news_alerts import alert_visible
from app.services.news_scan_rules import (
    SCAN_POLICY_VERSION,
    Assessments,
    article_measures,
    assessment_prompt,
    clean_measure,
    clean_mentions,
    collect_candidates,
    company_reading,
    decide,
    measures_to_score,
)
from app.services.news_sources import NewsAccess

MAX_NEW_ARTICLES = 80
BATCH = 16
# Batches sent to Gemini at once, so a first scan's read-back doesn't wait for each in turn.
PARALLEL_BATCHES = 4
# A company's first scan after its goods are known also reads back over this much stored news
# (the articles it can see). The cap fits about two weeks of the default sources.
BACKFILL_DAYS = 14
MAX_BACKFILL_ARTICLES = 160
MAX_OUTPUT_TOKENS = 16384
FEED_READERS = 16

log = logging.getLogger(__name__)


def _now_iso() -> str:
    return datetime.now(UTC).isoformat(timespec="milliseconds").replace("+00:00", "Z")


def assess(batch: list[dict], items: list[dict], profile: dict) -> list[dict]:
    """Gemini's assessment of each article in a batch against the stock (also run by the scan
    exam, app/news_scan_eval.py)."""
    settings = get_settings()
    today = datetime.now(UTC).date().isoformat()
    answer = gemini.generate_json(
        "news_scan",
        assessment_prompt(batch, items, profile, today),
        Assessments,
        thinking_level=settings.gemini_thinking_scan,
        max_output_tokens=MAX_OUTPUT_TOKENS,
        timeout_seconds=settings.scan_gemini_timeout_seconds,
    )
    return [a.model_dump(exclude_none=True) for a in answer.assessments]


def error_text(error: Exception) -> str:
    """A failed Gemini call as a sentence: the API's own error, not our wrapper's."""
    cause = error.__cause__ or error
    return str(getattr(cause, "message", None) or cause)


def assess_all(articles: list[dict], items: list[dict], profile: dict, scan_id: str, on_verdict):
    """Gemini's verdict on each article, BATCH per call and PARALLEL_BATCHES calls at once;
    `on_verdict(article, assessment, index in its batch)`. A batch that fails is logged and
    skipped. Returns the ids of the articles that went unassessed and the first error."""
    batches = [articles[i : i + BATCH] for i in range(0, len(articles), BATCH)]

    def one(batch: list[dict]) -> list[dict] | Exception:
        try:
            return assess(batch, items, profile)
        except AppError as error:
            return error

    failed: set[str] = set()
    first_error = None
    with ThreadPoolExecutor(max_workers=PARALLEL_BATCHES) as pool:
        for batch, result in zip(batches, pool.map(one, batches), strict=True):
            if isinstance(result, Exception):
                failed.update(a["id"] for a in batch)
                first_error = first_error or error_text(result)
                log.error(
                    "scan.batch_failed",
                    extra={
                        "scan_id": scan_id,
                        "articles": len(batch),
                        "company_id": profile.get("companyId"),
                        "error": error_text(result),
                    },
                )
                continue
            by_index = {r["index"]: r for r in result}
            for n, article in enumerate(batch):
                if n in by_index:
                    on_verdict(article, by_index[n], n)
    return failed, first_error


def alert_of(article: dict, r: dict, affected: list[dict], scan_id: str, company_id: str) -> dict:
    """The alert for an article and Gemini's assessment `r` of a company's goods: it carries the
    companyId (only that company sees it) and an id of its own. Alerts from before the demo's
    sample stock was a company's goods are keyed by the article alone."""
    values = [x["stockValueUsd"] for x in affected if "stockValueUsd" in x]
    alert = {
        "impactId": f"{article['id']}~{company_id}",
        "companyId": company_id,
        "articleId": article["id"],
        "title": article.get("title"),
        "url": article.get("url"),
        "publisher": article.get("publisher") or article.get("sourceName"),
        "sourceId": article.get("sourceId"),
        "sourceName": article.get("sourceName"),
        "sourceIds": article.get("sourceIds"),
        "sourceCompanyIds": article.get("sourceCompanyIds"),
        "publishedAt": article.get("publishedAt"),
        "ageDays": article.get("ageDays"),
        "severity": r.get("severity") or "low",
        "direction": r.get("direction") or "watch",
        "headline": r.get("headline") or article.get("title"),
        "why": r.get("why") or "",
        "action": r.get("action") or "",
        "affected": affected,
        "mentions": clean_mentions(r.get("mentions")),
        **({"measure": measure} if (measure := clean_measure(r.get("measure"))) else {}),
        **({"stockValueUsd": sum(values)} if values else {}),
        "scanId": scan_id,
        "createdAt": _now_iso(),
        "status": "open",
    }
    return alert


def _access(company_id: str, settings: dict) -> NewsAccess:
    disabled = settings.get("disabled")
    return NewsAccess(
        company_id=company_id,
        disabled=list(disabled) if isinstance(disabled, list) else [],
        skip_old_off=settings.get("skipOld") is False,
    )


def scan_goods(
    store: NewsStore, scan_id: str, fresh: list[dict], sources_by_id: dict, settings_of: dict
) -> dict:
    """Each company's goods against the articles it can see (its sources and age rule): this
    scan's new articles, and on its first scan the recent stored ones too. Returns the alerts,
    the ids of the articles assessed and of those that failed, and the first error."""
    lists = [g for g in store.list_all_goods() if g.get("items")]
    found: list[dict] = []
    assessed: set[str] = set()
    failed: set[str] = set()
    first_error = None
    max_age_days = get_settings().scan_max_age_days
    backlog = None
    for goods in lists:
        access = _access(goods["id"], settings_of.get(goods["id"], {}))
        if not goods.get("backfilledAt") and backlog is None:
            since = datetime.now(UTC) - timedelta(days=BACKFILL_DAYS)
            stored = store.list_recent_articles(
                since.isoformat(timespec="milliseconds").replace("+00:00", "Z"), 400
            )
            backlog = [a for a in stored if not a.get("withheld")]

        def visible(article: dict, access: NewsAccess = access) -> bool:
            return alert_visible(article, sources_by_id, access, max_age_days)

        reading = company_reading(
            fresh, visible, None if goods.get("backfilledAt") else backlog, MAX_BACKFILL_ARTICLES
        )
        profile = {**(goods.get("profile") or {}), "companyId": goods["id"]}
        by_sku = {i["sku"]: i for i in goods["items"]}

        def on_verdict(article, r, n, goods=goods, profile=profile, by_sku=by_sku):
            assessed.add(article["id"])
            relevant, affected, _, _ = decide(article, r, n, by_sku, profile)
            if relevant:
                found.append(alert_of(article, r, affected, scan_id, goods["id"]))

        unassessed, error = assess_all(reading, goods["items"], profile, scan_id, on_verdict)
        failed |= unassessed
        first_error = first_error or error
        if not goods.get("backfilledAt"):
            store.save_company_goods(goods["id"], {"backfilledAt": _now_iso()})
    return {
        "lists": lists,
        "companies": len(lists),
        "found": found,
        "assessed": assessed,
        "failed": failed,
        "error": first_error,
    }


def _save_measures(scan_id: str, measures: dict[str, dict]) -> bool:
    """Saves the new articles' measures to `trade_measures`; False when Postgres can't be reached
    (the scan goes on: the alerts keep their measure, only the scoring waits)."""
    if not measures:
        return True
    try:
        with open_session() as db:
            harshness_queries.add_trade_measures(db, measures)
            db.commit()
        return True
    except SQLAlchemyError as error:
        log.error(
            "scan.measures_not_saved", extra={"scan_id": scan_id, "error": type(error).__name__}
        )
        return False


def _read_feeds(sources: list[dict]) -> tuple[list[list[dict] | None], list[dict]]:
    """Every source's articles (None when it failed) and its status, with its owner (None when
    shared), so a caller is only shown the sources it can see."""

    def read(source: dict) -> list[dict] | Exception:
        try:
            return fetch_feed(source["url"])
        except Exception as error:  # noqa: BLE001 (any failure is that source's status)
            return error

    with ThreadPoolExecutor(max_workers=FEED_READERS) as pool:
        results = list(pool.map(read, sources))
    fetched, status = [], []
    for source, result in zip(sources, results, strict=True):
        ok = not isinstance(result, Exception)
        fetched.append(result if ok else None)
        shared = bool(source.get("builtIn")) or not source.get("companyId")
        status.append(
            {
                "id": source["id"],
                "name": source.get("name"),
                "companyId": None if shared else source.get("companyId"),
                "ok": ok,
                "count": len(result) if ok else 0,
                "error": None if ok else str(result),
            }
        )
    return fetched, status


def _screen(articles: list[dict]) -> list[Screening]:
    template = get_settings().model_armor_template
    if not template:
        return [Screening() for _ in articles]
    texts = [
        f"{a.get('title')}\n{a.get('snippet')}\n{a.get('publisher') or ''}\n{a.get('url')}"
        for a in articles
    ]
    return ModelArmor(template).screen_each(texts)


def _index(
    store: NewsStore, analysed: list[dict], found: list[dict], goods: list[dict]
) -> dict | None:
    """Makes the new articles and alerts searchable, and catches up the records of every
    company's goods and of the sources (both change without being indexed). None when no
    bucket is set."""
    settings = get_settings()
    if not settings.rag_bucket:
        return None
    engine = RagEngine(
        settings.google_cloud_project,
        settings.rag_location,
        settings.rag_bucket,
        settings.rag_embed_model,
    )
    docs = [article_doc(a) for a in analysed if not a.get("withheld")]
    docs += [alert_doc(f) for f in found]
    indexed = index_docs(docs, store, engine)
    indexed["goods"] = sync_goods_docs(goods, store, engine)
    indexed["sources"] = sync_source_docs(store.list_sources(), store, engine)
    return indexed


def run_scan(trigger: str = "manual", scan_id: str | None = None) -> dict:
    """One scan. `scan_id`: the record "Scan now" made; otherwise one is made here."""
    store = get_news_store()
    settings = get_settings()
    max_age_days = settings.scan_max_age_days
    started = datetime.now(UTC)
    record = {
        "startedAt": started.isoformat(timespec="milliseconds").replace("+00:00", "Z"),
        "trigger": trigger,
        "status": "running",
        "model": settings.gemini_model,
        "policyVersion": SCAN_POLICY_VERSION,
    }
    if scan_id:
        store.update_scan(scan_id, record)
    else:
        scan_id = store.start_scan(record)
    try:
        summary = _scan(store, scan_id, started, max_age_days)
    except Exception as error:
        log.exception("scan.failed", extra={"scan_id": scan_id, "trigger": trigger})
        store.update_scan(
            scan_id, {"status": "failed", "finishedAt": _now_iso(), "error": str(error)[:300]}
        )
        raise
    store.update_scan(scan_id, summary)
    level = logging.ERROR if summary["status"] == "failed" else logging.INFO
    if summary["status"] != "failed" and (summary["articlesFailed"] or "indexError" in summary):
        level = logging.WARNING
    log.log(
        level,
        "scan.completed",
        extra={"scan_id": scan_id, "trigger": trigger}
        | {k: v for k, v in summary.items() if k not in ("sources", "companyImpacts")},
    )
    return {"id": scan_id, **record, **summary}


def _scan(store: NewsStore, scan_id: str, started: datetime, max_age_days: int) -> dict:
    all_sources = store.list_sources()
    sources = [s for s in all_sources if s.get("enabled") is True]
    company_settings = store.list_company_settings()
    # Companies that switched the age rule off read old articles from their sources.
    old_readers = (
        [_access(i, c) for i, c in company_settings.items() if c.get("skipOld") is False]
        if max_age_days > 0
        else []
    )

    # 1. Read every enabled source, and keep the articles the age rule allows.
    fetched, source_status = _read_feeds(sources)
    candidates, too_old = collect_candidates(
        fetched, sources, at=started, max_age_days=max_age_days, old_readers=old_readers
    )

    # 2. Skip articles analysed in earlier scans.
    seen = store.find_analysed_articles(list(candidates))
    newest = sorted(
        (a for a in candidates.values() if a["id"] not in seen),
        key=lambda a: a.get("publishedAt") or "",
        reverse=True,
    )[:MAX_NEW_ARTICLES]

    # 3. Withhold articles that address an assistant (prompt injection) or link to known
    # malicious sites: the patterns first, then Model Armor when it is set up. Withheld
    # articles are recorded as analysed and not relevant, never sent to Gemini or indexed.
    analysed: list[dict] = []
    to_screen: list[dict] = []
    for article in newest:
        text = f"{article.get('title')}\n{article.get('snippet')}\n{article.get('publisher')}"
        match = find_injection(text)
        if match:
            analysed.append({**article, "relevant": False, "withheld": match})
        else:
            to_screen.append(article)
    fresh: list[dict] = []
    unscreened: list[str] = []
    for article, screening in zip(to_screen, _screen(to_screen), strict=True):
        if screening.error:
            unscreened.append(screening.error)
        elif screening.match:
            analysed.append({**article, "relevant": False, "withheld": screening.match})
        else:
            fresh.append(article)
    if unscreened:
        log.error(
            "scan.armor_failed",
            extra={"scan_id": scan_id, "articles": len(unscreened), "error": unscreened[0]},
        )

    # 4. Ask Gemini which goods of each company each article it can see touches. An article
    # in a batch that failed stays unrecorded, so the next scan retries it (the alerts it
    # raised for other companies are then written again under the same ids).
    sources_by_id = {s["id"]: s for s in all_sources}
    goods = scan_goods(store, scan_id, fresh, sources_by_id, company_settings)
    found = goods["found"]
    alerted = {f["articleId"] for f in found}
    measures = article_measures(found)
    failed = [a for a in fresh if a["id"] in goods["failed"]]
    analysed += [
        {**a, "relevant": a["id"] in alerted}
        | ({"measure": measures[a["id"]]} if a["id"] in measures else {})
        for a in fresh
        if a["id"] not in goods["failed"]
    ]
    company_impacts: dict[str, int] = {}
    for alert in found:
        company_impacts[alert["companyId"]] = company_impacts.get(alert["companyId"], 0) + 1

    # 5. Store articles and alerts.
    analysed_at = _now_iso()
    store.save_scan_results(
        {
            a["id"]: {k: v for k, v in a.items() if k != "id"}
            | {"analysedAt": analysed_at, "scanId": scan_id}
            for a in analysed
        },
        {f["impactId"]: {k: v for k, v in f.items() if k != "impactId"} for f in found},
    )

    # 6. Make them searchable by the assistant. A failed import isn't retried by later scans
    # (they skip analysed articles); the AI service's `npm run index` rebuilds the index, and
    # the scan record's indexError is what tells ops to run it.
    indexed, index_error = None, None
    try:
        indexed = _index(store, analysed, found, goods["lists"])
    except Exception as error:  # noqa: BLE001 (recorded on the scan)
        index_error = str(error)
        log.error("scan.index_failed", extra={"scan_id": scan_id, "error": index_error})

    # 7. Keep the trade measures the new articles report (Postgres `trade_measures`, one per
    # article for every company), and start the Order features job, whose harshness model scores
    # the ones with no score yet.
    fresh_ids = {a["id"] for a in fresh}
    new_measures = {k: v for k, v in measures.items() if k in fresh_ids}
    measures_saved = _save_measures(scan_id, new_measures)
    to_score = measures_to_score(new_measures) if measures_saved else {}
    measures_started = start_unscored_measures() if to_score else False

    now = _now_iso()
    for status in source_status:
        try:
            store.update_source(
                status["id"],
                {
                    "lastFetchedAt": now,
                    "lastOk": status["ok"],
                    "lastError": status["error"],
                    "lastCount": status["count"],
                },
            )
        except NotFound:  # removed during the scan
            log.warning("scan.source_status_skipped", extra={"source_id": status["id"]})

    # A scan whose Gemini calls all failed failed; one that lost some batches is done and says
    # how many articles the next scan tries again.
    summary = {
        "status": "failed" if failed and not goods["assessed"] else "done",
        "finishedAt": now,
        "maxAgeDays": max_age_days or None,
        "sources": source_status,
        "articlesFetched": len(candidates),
        "articlesTooOld": too_old,
        "articlesAnalysed": len(analysed),
        "articlesFailed": len(failed),
        "articlesWithheld": sum(1 for a in analysed if a.get("withheld")),
        "articlesUnscreened": len(unscreened),
        "modelArmor": bool(get_settings().model_armor_template),
        "companiesScanned": goods["companies"],
        # Alerts per company; each caller is shown its own count (news_alerts.present_scan).
        "companyImpacts": company_impacts,
        # Records sent to RAG Engine (new or changed); None when the import failed or is off.
        "indexed": indexed["imported"] if indexed else None,
        # Trade measures the new articles report, and those the harshness model was started for
        # (0 when none, or no job is set up).
        "measuresSaved": len(new_measures) if measures_saved else 0,
        "measuresToScore": len(to_score) if measures_started else 0,
    }
    if goods["error"]:
        summary["error"] = (
            f"Gemini couldn't assess {len(failed)} of {len(fresh)} articles: {goods['error'][:300]}"
        )
    if index_error:
        summary["indexError"] = index_error[:300]
    return summary
