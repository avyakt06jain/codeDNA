from __future__ import annotations

import json
import logging
import os
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable

from dotenv import load_dotenv
from fastapi import BackgroundTasks, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from .constants import EVALUATION_CASE_SPECS
from .database import (
    create_database_engine,
    initialize_schema,
    seed_synthetic_provenance,
    session_factory,
)
from .diff_parser import DiffValidationError
from .evaluation import evaluate_comparison
from .hindsight_runtime import get_runtime, shared_memory_client
from .hindsight_service import HindsightMemoryService, MemoryRecallTimeoutError, MemoryRetentionError
from .models import Decision, MemoryDocument, PullRequest, Repository, ReviewJob, ReviewRun
from .policy_service import FeedbackConflict, PolicyConflict, prepare_evolved_demo, record_feedback, supersede_decision
from .review_model import GeminiReviewModel, ReviewModel, ReviewModelResponseError, ReviewModelTimeoutError, close_review_model
from .review_jobs import ReviewModeConflict, claim_review_job, execute_review_job, find_active_review_job, list_repository_active_jobs, reconcile_interrupted_jobs
from .review_schemas import FeedbackRequest, ReviewCreated, ReviewRequest, SupersedeRequest
from .review_service import ReviewService, decision_is_historical, serialize_review

logger = logging.getLogger(__name__)


def _load_environment() -> None:
    for candidate in (Path.cwd() / ".env", Path.cwd().parent / ".env"):
        if candidate.is_file():
            load_dotenv(candidate, override=False)
            break


def _default_model() -> GeminiReviewModel:
    key = os.getenv("HINDSIGHT_API_LLM_API_KEY")
    model = os.getenv("CODEDNA_REVIEW_MODEL", "gemini-3.1-flash-lite")
    if not key:
        raise RuntimeError("CODEDNA review model credential is not configured")
    return GeminiReviewModel(api_key=key, model_name=model)


def _scope(decision: Decision) -> dict[str, Any]:
    try:
        parsed = json.loads(decision.scope_json)
    except json.JSONDecodeError:
        return {}
    return parsed if isinstance(parsed, dict) else {}


def _source_pr_number(session: Session, decision: Decision) -> int:
    source = session.get(PullRequest, decision.source_pr_id)
    if source is None or source.repository_id != decision.repository_id:
        raise HTTPException(409, "invalid_decision_provenance")
    return source.number


def _as_utc(value: datetime) -> datetime:
    if value.tzinfo is None:
        value = value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc)


def _utc_timestamp(value: datetime) -> str:
    """Serialize persisted job times as unambiguous UTC without leaking job input."""
    return _as_utc(value).isoformat().replace("+00:00", "Z")


def _job_timestamps(job: ReviewJob) -> dict[str, str]:
    return {
        "created_at": _utc_timestamp(job.created_at),
        "updated_at": _utc_timestamp(job.updated_at),
    }


def _memory_payload(session: Session, decision_id: str) -> dict[str, Any]:
    document = session.scalar(
        select(MemoryDocument).where(MemoryDocument.decision_id == decision_id)
    )
    if document is None:
        return {"document_id": None, "ingestion_status": None}
    return {
        "document_id": document.document_id,
        "ingestion_status": document.ingestion_status,
    }


def _decision_list_item(session: Session, decision: Decision) -> dict[str, Any]:
    return {
        "id": decision.id,
        "repository_id": decision.repository_id,
        "title": decision.title,
        "rule_text": decision.rule_text,
        "rationale": decision.rationale,
        "status": decision.status,
        "authority": decision.authority,
        "source_pr_id": decision.source_pr_id,
        "source_pr_number": _source_pr_number(session, decision),
        "supersedes_decision_id": decision.supersedes_decision_id,
        "scope": _scope(decision),
    }


def _lineage(session: Session, decision_id: str) -> list[Decision]:
    current = session.get(Decision, decision_id)
    if current is None:
        raise ValueError("decision_not_found")
    chain = [current]
    seen = {current.id}
    repository_id = current.repository_id
    cursor = current
    while cursor.supersedes_decision_id:
        if cursor.supersedes_decision_id in seen:
            raise ValueError("invalid_decision_lineage")
        parent = session.get(Decision, cursor.supersedes_decision_id)
        if parent is None or parent.repository_id != repository_id:
            raise ValueError("invalid_decision_lineage")
        chain.append(parent)
        seen.add(parent.id)
        cursor = parent
    chain.reverse()
    chain = [chain[0]]
    seen = {chain[0].id}
    while True:
        successors = session.scalars(
            select(Decision)
            .where(Decision.supersedes_decision_id == chain[-1].id)
        ).all()
        if not successors:
            break
        if len(successors) != 1:
            raise ValueError("invalid_decision_lineage")
        nxt = successors[0]
        if nxt.id in seen or nxt.repository_id != repository_id:
            raise ValueError("invalid_decision_lineage")
        chain.append(nxt)
        seen.add(nxt.id)
    return chain


def _lineage_item(session: Session, decision: Decision) -> dict[str, Any]:
    return {
        **_decision_list_item(session, decision),
        "effective_at": decision.effective_at,
    }


def _serialize_comparison(session: Session, job: ReviewJob) -> dict[str, Any] | None:
    if job.status != "complete" or job.kind != "comparison":
        return None
    memory_run = session.get(ReviewRun, job.review_run_id) if job.review_run_id else None
    baseline_run = session.get(ReviewRun, job.baseline_run_id) if job.baseline_run_id else None
    if (
        memory_run is None
        or baseline_run is None
        or memory_run.pr_id != job.pr_id
        or baseline_run.pr_id != job.pr_id
        or memory_run.id == baseline_run.id
        or memory_run.mode != "memory"
        or baseline_run.mode != "baseline"
        or memory_run.status != "complete"
        or baseline_run.status != "complete"
        or not isinstance(memory_run.provider, str)
        or not memory_run.provider.strip()
        or memory_run.provider != baseline_run.provider
        or not isinstance(memory_run.model_name, str)
        or not memory_run.model_name.strip()
        or memory_run.model_name != baseline_run.model_name
    ):
        return None
    memory = serialize_review(session, memory_run)
    baseline = serialize_review(session, baseline_run)
    candidate = session.get(PullRequest, job.pr_id)
    evidence = memory["retrieval"].get("validated_evidence", [])
    if candidate is None or not isinstance(evidence, list):
        return None
    for item in evidence:
        if not isinstance(item, dict):
            return None
        decision_id = item.get("decision_id")
        if not isinstance(decision_id, str):
            return None
        decision = session.get(Decision, decision_id)
        if (
            decision is None
            or decision.repository_id != candidate.repository_id
            or item.get("source_pr_id") != decision.source_pr_id
            or not decision_is_historical(session, decision, candidate)
        ):
            return None
    return {
        "evaluation": evaluate_comparison(memory, baseline),
        "memory": memory,
        "baseline": baseline,
    }


def _latest_comparison_job(session: Session, pr_id: str) -> ReviewJob | None:
    return session.scalar(
        select(ReviewJob)
        .where(
            ReviewJob.pr_id == pr_id,
            ReviewJob.kind == "comparison",
            ReviewJob.status == "complete",
            ReviewJob.review_run_id.is_not(None),
            ReviewJob.baseline_run_id.is_not(None),
        )
        .order_by(ReviewJob.updated_at.desc(), ReviewJob.id.desc())
    )


def _evaluation_case_payloads(session: Session) -> list[dict[str, Any]]:
    payloads: list[dict[str, Any]] = []
    for candidate_id, decision_id in EVALUATION_CASE_SPECS:
        candidate = session.get(PullRequest, candidate_id)
        decision = session.get(Decision, decision_id)
        if (
            candidate is None
            or decision is None
            or decision.status != "active"
            or decision.authority != "reviewer_confirmed"
            or decision.source_pr_id == candidate_id
        ):
            continue
        repository = session.get(Repository, candidate.repository_id)
        source = session.get(PullRequest, decision.source_pr_id)
        if (
            repository is None
            or source is None
            or decision.repository_id != repository.id
            or source.repository_id != repository.id
            or _as_utc(source.created_at) >= _as_utc(candidate.created_at)
            or _as_utc(decision.effective_at) > _as_utc(candidate.created_at)
        ):
            continue
        latest_job = _latest_comparison_job(session, candidate.id)
        latest_evaluation = None
        if latest_job is not None:
            comparison = _serialize_comparison(session, latest_job)
            if comparison is not None:
                evaluation = comparison["evaluation"]
                checks = evaluation.get("checks", {})
                latest_evaluation = {
                    "job_id": latest_job.id,
                    "passed": evaluation.get("passed") is True,
                    "passed_checks": sum(value is True for value in checks.values()),
                    "total_checks": len(checks),
                    "updated_at": _utc_timestamp(latest_job.updated_at),
                }
        payloads.append(
            {
                "repository_id": repository.id,
                "repository_name": repository.display_name,
                "source_pr_id": source.id,
                "source_pr_number": source.number,
                "candidate_pr_id": candidate.id,
                "candidate_pr_number": candidate.number,
                "decision_id": decision.id,
                "decision_status": decision.status,
                "latest_evaluation": latest_evaluation,
            }
        )
    return payloads


def create_app(
    *,
    database_url: str | None = None,
    model_factory: Callable[[], ReviewModel] | None = None,
    memory_client_factory: Callable[[], Any] | None = None,
) -> FastAPI:
    _load_environment()
    engine = create_database_engine(
        database_url or os.getenv("CODEDNA_DATABASE_URL", "sqlite:///./data/codedna.sqlite3")
    )
    initialize_schema(engine)
    sessions = session_factory(engine)
    with sessions() as session:
        seed_synthetic_provenance(session)

    @asynccontextmanager
    async def lifespan(_app: FastAPI):
        _app.state.interrupted_jobs = reconcile_interrupted_jobs(sessions)
        if os.getenv("CODEDNA_DEMO_SCENE") == "evolved":
            with sessions() as session:
                prepare_evolved_demo(session)
        runtime = get_runtime()
        runtime.begin(sessions)
        try:
            yield
        finally:
            runtime.shutdown()

    app = FastAPI(title="CodeDNA API", version="0.2.0", lifespan=lifespan)
    app.state.interrupted_jobs = 0
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
        allow_methods=["GET", "POST"],
        allow_headers=["Content-Type"],
    )

    @app.get("/api/health")
    def health() -> dict[str, str | int | None]:
        runtime = get_runtime()
        with sessions() as session:
            failed_documents = session.scalar(
                select(func.count()).select_from(MemoryDocument).where(
                    MemoryDocument.ingestion_status == "failed"
                )
            ) or 0
        return {
            "status": "ok",
            "memory": "configured" if os.getenv("HINDSIGHT_API_LLM_API_KEY") else "unconfigured",
            "hindsight": runtime.status,
            "hindsight_reason": runtime.unavailable_reason if runtime.status == "unavailable" else None,
            "failed_memory_documents": failed_documents,
            "interrupted_jobs": app.state.interrupted_jobs,
        }

    @app.get("/api/repositories")
    def repositories() -> list[dict[str, Any]]:
        with sessions() as session:
            rows = session.scalars(select(Repository).order_by(Repository.slug)).all()
            return [{"id": row.id, "slug": row.slug, "display_name": row.display_name} for row in rows]

    @app.get("/api/evaluation-cases")
    def evaluation_cases() -> list[dict[str, Any]]:
        with sessions() as session:
            return _evaluation_case_payloads(session)

    @app.get("/api/repositories/{repository_id}/prs")
    def pull_requests(repository_id: str) -> list[dict[str, Any]]:
        with sessions() as session:
            rows = session.scalars(
                select(PullRequest)
                .where(PullRequest.repository_id == repository_id)
                .order_by(PullRequest.number)
            ).all()
            return [{"id": row.id, "number": row.number, "title": row.title, "created_at": row.created_at} for row in rows]

    @app.get("/api/prs/{pr_id}")
    def pull_request(pr_id: str) -> dict[str, Any]:
        with sessions() as session:
            row = session.get(PullRequest, pr_id)
            if row is None:
                raise HTTPException(404, "Pull request not found")
            return {"id": row.id, "repository_id": row.repository_id, "number": row.number, "title": row.title, "description": row.description, "diff_text": row.diff_text, "created_at": row.created_at}

    @app.get("/api/repositories/{repository_id}/summary")
    def repository_summary(repository_id: str) -> dict[str, Any]:
        with sessions() as session:
            repository = session.get(Repository, repository_id)
            if repository is None:
                raise HTTPException(404, "Repository not found")
            decisions = session.scalars(
                select(Decision).where(Decision.repository_id == repository_id)
            ).all()
            review_run_count = session.scalar(
                select(func.count())
                .select_from(ReviewRun)
                .join(PullRequest, ReviewRun.pr_id == PullRequest.id)
                .where(PullRequest.repository_id == repository_id)
            )
            return {
                "repository_id": repository.id,
                "slug": repository.slug,
                "display_name": repository.display_name,
                "pr_count": session.scalar(
                    select(func.count())
                    .select_from(PullRequest)
                    .where(PullRequest.repository_id == repository_id)
                )
                or 0,
                "decision_count": len(decisions),
                "active_decisions": sum(1 for item in decisions if item.status == "active"),
                "superseded_decisions": sum(
                    1 for item in decisions if item.status == "superseded"
                ),
                "pending_decisions": sum(1 for item in decisions if item.status == "proposed"),
                "review_run_count": int(review_run_count or 0),
                "hindsight": get_runtime().status,
            }

    @app.get("/api/repositories/{repository_id}/decisions")
    def decisions(repository_id: str) -> list[dict[str, Any]]:
        with sessions() as session:
            rows = session.scalars(
                select(Decision)
                .where(Decision.repository_id == repository_id)
                .order_by(Decision.effective_at, Decision.id)
            ).all()
            return [_decision_list_item(session, row) for row in rows]

    @app.get("/api/decisions/{decision_id}")
    def decision_detail(decision_id: str) -> dict[str, Any]:
        with sessions() as session:
            decision = session.get(Decision, decision_id)
            if decision is None:
                raise HTTPException(404, "Decision not found")
            try:
                chain = _lineage(session, decision.id)
            except ValueError:
                raise HTTPException(409, "invalid_decision_lineage") from None
            index = next(i for i, item in enumerate(chain) if item.id == decision.id)
            successor = chain[index + 1] if index + 1 < len(chain) else None
            payload = _decision_list_item(session, decision)
            payload["superseded_by_decision_id"] = None if successor is None else successor.id
            payload["memory"] = _memory_payload(session, decision.id)
            return payload

    @app.post("/api/decisions/{decision_id}/retention/retry")
    def retry_retention(decision_id: str) -> dict[str, Any]:
        """Retry a failed document only after an explicit request."""
        if memory_client_factory is None and get_runtime().status != "ready":
            raise HTTPException(503, "hindsight_unavailable")
        try:
            factory = memory_client_factory or shared_memory_client
            with factory() as client, sessions() as session:
                if client is None:
                    raise HTTPException(503, "hindsight_unavailable")
                if session.bind is not None and session.bind.dialect.name == "sqlite":
                    session.connection().exec_driver_sql("BEGIN IMMEDIATE")
                decision = session.get(Decision, decision_id)
                if decision is None:
                    raise HTTPException(404, "Decision not found")
                document = session.scalar(select(MemoryDocument).where(MemoryDocument.decision_id == decision_id))
                repository = session.get(Repository, decision.repository_id)
                if document is None or repository is None:
                    raise HTTPException(409, "memory_document_missing")
                if document.ingestion_status != "failed":
                    raise HTTPException(409, "memory_document_not_failed")
                HindsightMemoryService(session, client).retain_decision(repository.slug, decision_id)
                return {"decision_id": decision_id, "ingestion_status": "ready"}
        except HTTPException:
            raise
        except MemoryRetentionError:
            raise HTTPException(503, "hindsight_retain_failed") from None
        except ValueError:
            raise HTTPException(409, "invalid_memory_provenance") from None
        except Exception:
            raise HTTPException(503, "hindsight_unavailable") from None

    @app.get("/api/decisions/{decision_id}/lineage")
    def decision_lineage(decision_id: str) -> dict[str, Any]:
        try:
            with sessions() as session:
                items = _lineage(session, decision_id)
                return {
                    "decision_id": decision_id,
                    "items": [_lineage_item(session, item) for item in items],
                }
        except ValueError as exc:
            if str(exc) == "invalid_decision_lineage":
                raise HTTPException(409, "invalid_decision_lineage") from None
            raise HTTPException(404, "Decision not found") from exc

    @app.post("/api/findings/{finding_id}/feedback", status_code=201)
    def feedback(finding_id: str, request: FeedbackRequest) -> dict[str, Any]:
        try:
            with sessions() as session:
                event = record_feedback(
                    session,
                    finding_id=finding_id,
                    action=request.action,
                    actor_label=request.actor_label,
                    reason=request.reason,
                    confirm_as_policy=request.confirm_as_policy,
                    submission_id=request.submission_id,
                )
                return {"id": event.id, "finding_id": event.finding_id, "action": event.action, "binding": event.binding, "created_at": event.created_at}
        except FeedbackConflict as exc:
            raise HTTPException(409, str(exc)) from exc
        except ValueError as exc:
            raise HTTPException(422, str(exc)) from exc

    @app.post("/api/decisions/{decision_id}/supersede", status_code=201)
    def supersede(decision_id: str, request: SupersedeRequest) -> dict[str, Any]:
        try:
            factory = memory_client_factory or shared_memory_client
            with factory() as client, sessions() as session:
                replacement = supersede_decision(
                    session,
                    decision_id=decision_id,
                    source_pr_id=request.source_pr_id,
                    title=request.title,
                    rule_text=request.rule_text,
                    rationale=request.rationale,
                    scope=request.scope,
                    actor_label=request.actor_label,
                    memory_client=client,
                )
                document = session.query(MemoryDocument).filter_by(decision_id=replacement.id).one()
                return {"id": replacement.id, "status": replacement.status, "authority": replacement.authority, "source_pr_id": replacement.source_pr_id, "memory": {"document_id": document.document_id, "ingestion_status": document.ingestion_status}}
        except MemoryRetentionError as exc:
            raise HTTPException(503, "Decision saved; Hindsight retention failed.") from exc
        except PolicyConflict as exc:
            raise HTTPException(409, str(exc)) from exc
        except ValueError as exc:
            raise HTTPException(422, str(exc)) from exc

    @app.post("/api/prs/{pr_id}/reviews", response_model=ReviewCreated)
    def create_review(pr_id: str, request: ReviewRequest) -> ReviewCreated:
        model = None
        try:
            model = (model_factory or _default_model)()
            with sessions() as session:
                if request.memory_enabled:
                    factory = memory_client_factory or shared_memory_client
                    with factory() as client:
                        if client is None:
                            raise ValueError("hindsight_unavailable")
                        run = ReviewService(session, model).run(pr_id=pr_id, memory_client=client)
                else:
                    run = ReviewService(session, model).run(pr_id=pr_id, memory_client=None)
                return ReviewCreated(run_id=run.id, status=run.status, mode=run.mode)
        except ReviewModelResponseError:
            raise HTTPException(503, "review_model_invalid_response") from None
        except ReviewModelTimeoutError:
            raise HTTPException(503, "review_model_timeout") from None
        except MemoryRecallTimeoutError:
            raise HTTPException(503, "hindsight_recall_timeout") from None
        except DiffValidationError as exc:
            raise HTTPException(422, str(exc)) from None
        except ValueError as exc:
            code = str(exc)
            if code in {"pull_request_not_found", "repository_not_found"}:
                raise HTTPException(422, code) from None
            if code == "hindsight_unavailable":
                raise HTTPException(503, code) from None
            raise HTTPException(503, "review_service_unavailable") from None
        except Exception:
            logger.warning("Synchronous review service failed")
            raise HTTPException(503, "review_service_unavailable") from None
        finally:
            close_review_model(model)

    @app.post("/api/prs/{pr_id}/review-jobs", status_code=202)
    def queue_review(
        pr_id: str, request: ReviewRequest, background_tasks: BackgroundTasks
    ) -> dict[str, Any]:
        try:
            with sessions() as session:
                claim = claim_review_job(
                    session, pr_id=pr_id, memory_enabled=request.memory_enabled
                )
            if claim.created:
                background_tasks.add_task(
                    execute_review_job,
                    sessions,
                    job_id=claim.job.id,
                    model_factory=model_factory or _default_model,
                    memory_client_factory=(memory_client_factory or shared_memory_client)
                    if request.memory_enabled
                    else None,
                )
            return {
                "pr_id": claim.job.pr_id,
                "job_id": claim.job.id,
                "kind": claim.job.kind,
                "status": claim.job.status,
                "stage": claim.job.stage,
                "reused": not claim.created,
                **_job_timestamps(claim.job),
            }
        except ReviewModeConflict as exc:
            raise HTTPException(409, str(exc)) from exc
        except ValueError as exc:
            raise HTTPException(422, str(exc)) from exc

    @app.get("/api/review-jobs/{job_id}")
    def review_job(job_id: str) -> dict[str, Any]:
        with sessions() as session:
            job = session.get(ReviewJob, job_id)
            if job is None:
                raise HTTPException(404, "Review job not found")
            payload: dict[str, Any] = {
                "job_id": job.id,
                "pr_id": job.pr_id,
                "status": job.status,
                "stage": job.stage,
                "kind": job.kind,
                "review_mode": ("memory" if job.memory_enabled else "baseline") if job.kind == "review" else None,
                "error_code": job.error_code,
                "review_run_id": job.review_run_id,
                **_job_timestamps(job),
            }
            if job.status == "complete" and job.kind == "comparison":
                comparison = _serialize_comparison(session, job)
                if comparison is not None:
                    payload["comparison"] = comparison
            elif job.status == "complete" and job.review_run_id:
                run = session.get(ReviewRun, job.review_run_id)
                expected_mode = "memory" if job.memory_enabled else "baseline"
                if (
                    run is not None
                    and run.pr_id == job.pr_id
                    and run.mode == expected_mode
                    and run.status == "complete"
                ):
                    payload["review"] = serialize_review(session, run)
                else:
                    payload["review_run_id"] = None
            return payload

    @app.get("/api/prs/{pr_id}/review-jobs/active")
    def active_review_job(pr_id: str, kind: str = "review") -> dict[str, Any]:
        if kind not in {"review", "comparison"}:
            raise HTTPException(422, "Review job kind must be review or comparison")
        with sessions() as session:
            if session.get(PullRequest, pr_id) is None:
                raise HTTPException(404, "Pull request not found")
            job = find_active_review_job(session, pr_id=pr_id, kind=kind)
            return {
                "pr_id": pr_id,
                "kind": kind,
                "job_id": None if job is None else job.id,
                "status": None if job is None else job.status,
                "stage": None if job is None else job.stage,
                "review_mode": None if job is None or kind != "review" else ("memory" if job.memory_enabled else "baseline"),
                "created_at": None if job is None else _utc_timestamp(job.created_at),
                "updated_at": None if job is None else _utc_timestamp(job.updated_at),
            }

    @app.get("/api/repositories/{repository_id}/review-jobs/active")
    def repository_active_review_jobs(repository_id: str) -> list[dict[str, Any]]:
        try:
            with sessions() as session:
                rows = list_repository_active_jobs(
                    session, repository_id=repository_id
                )
                return [
                    {
                        "repository_id": pull_request.repository_id,
                        "job_id": job.id,
                        "pr_id": pull_request.id,
                        "pr_number": pull_request.number,
                        "pr_title": pull_request.title,
                        "kind": job.kind,
                        "review_mode": ("memory" if job.memory_enabled else "baseline") if job.kind == "review" else None,
                        "status": job.status,
                        "stage": job.stage,
                        **_job_timestamps(job),
                    }
                    for job, pull_request in rows
                ]
        except ValueError as exc:
            raise HTTPException(404, "Repository not found") from exc

    @app.post("/api/prs/{pr_id}/comparison", status_code=202)
    def queue_comparison(pr_id: str, background_tasks: BackgroundTasks) -> dict[str, Any]:
        try:
            with sessions() as session:
                claim = claim_review_job(
                    session, pr_id=pr_id, memory_enabled=True, kind="comparison"
                )
            if claim.created:
                background_tasks.add_task(
                    execute_review_job,
                    sessions,
                    job_id=claim.job.id,
                    model_factory=model_factory or _default_model,
                    memory_client_factory=memory_client_factory or shared_memory_client,
                )
            return {
                "pr_id": claim.job.pr_id,
                "job_id": claim.job.id,
                "kind": claim.job.kind,
                "status": claim.job.status,
                "stage": claim.job.stage,
                "reused": not claim.created,
                **_job_timestamps(claim.job),
            }
        except ValueError as exc:
            raise HTTPException(422, str(exc)) from exc

    @app.get("/api/prs/{pr_id}/reviews/latest")
    def latest_review(pr_id: str, mode: str = "memory") -> dict[str, Any]:
        if mode not in {"memory", "baseline"}:
            raise HTTPException(422, "Review mode must be memory or baseline")
        with sessions() as session:
            if session.get(PullRequest, pr_id) is None:
                raise HTTPException(404, "Pull request not found")
            run = session.scalar(
                select(ReviewRun)
                .where(
                    ReviewRun.pr_id == pr_id,
                    ReviewRun.mode == mode,
                    ReviewRun.status == "complete",
                    ~select(ReviewJob.id).where(
                        ReviewJob.kind == "comparison",
                        or_(ReviewJob.review_run_id == ReviewRun.id, ReviewJob.baseline_run_id == ReviewRun.id),
                    ).correlate(ReviewRun).exists(),
                )
                .order_by(ReviewRun.created_at.desc(), ReviewRun.id.desc())
            )
            return {
                "pr_id": pr_id,
                "mode": mode,
                "review": None if run is None else serialize_review(session, run),
            }

    @app.get("/api/prs/{pr_id}/comparisons/latest")
    def latest_comparison(pr_id: str) -> dict[str, Any]:
        with sessions() as session:
            if session.get(PullRequest, pr_id) is None:
                raise HTTPException(404, "Pull request not found")
            job = _latest_comparison_job(session, pr_id)
            comparison = None if job is None else _serialize_comparison(session, job)
            return {
                "pr_id": pr_id,
                "job_id": None if job is None else job.id,
                "comparison": comparison,
            }

    @app.get("/api/reviews/{run_id}")
    def review(run_id: str) -> dict[str, Any]:
        with sessions() as session:
            run = session.get(ReviewRun, run_id)
            if run is None:
                raise HTTPException(404, "Review not found")
            return serialize_review(session, run)

    @app.get("/api/reviews/{run_id}/evidence")
    def review_evidence(run_id: str) -> dict[str, Any]:
        with sessions() as session:
            run = session.get(ReviewRun, run_id)
            if run is None:
                raise HTTPException(404, "Review not found")
            payload = serialize_review(session, run)
            ids = {item for finding in payload["findings"] for item in finding["evidence_ids"]}
            decisions_by_id = [session.get(Decision, item) for item in sorted(ids)]
            return {
                "run_id": run_id,
                "decisions": [
                    _decision_list_item(session, item)
                    for item in decisions_by_id
                    if item is not None
                ],
            }

    return app


app = create_app()
