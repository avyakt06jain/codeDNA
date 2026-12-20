from __future__ import annotations

import logging
import uuid
from contextlib import nullcontext
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Any, Callable

from sqlalchemy import select, update
from sqlalchemy.orm import Session, sessionmaker

from .hindsight_service import MemoryRecallTimeoutError
from .models import PullRequest, Repository, ReviewJob
from .review_model import ReviewModel, ReviewModelResponseError, ReviewModelTimeoutError, close_review_model
from .review_service import ReviewService

logger = logging.getLogger(__name__)


PUBLIC_REVIEW_ERRORS = frozenset({
    "hindsight_unavailable",
    "pull_request_not_found",
    "repository_not_found",
    "demo_provenance_not_seeded",
    "demo_provenance_repository_mismatch",
    "source_pr_not_found",
})


class ReviewModeConflict(ValueError):
    """An active review uses a different memory mode."""


@dataclass(frozen=True)
class ReviewJobClaim:
    job: ReviewJob
    created: bool


def utc_now() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)


def next_job_timestamp(previous: datetime) -> datetime:
    """Advance at browser millisecond precision even if the wall clock stalls."""
    if previous.tzinfo is not None:
        previous = previous.astimezone(timezone.utc).replace(tzinfo=None)
    floor = previous.replace(microsecond=(previous.microsecond // 1000) * 1000)
    return max(utc_now(), floor + timedelta(milliseconds=1))


def create_review_job(
    session: Session,
    *,
    pr_id: str,
    memory_enabled: bool,
    kind: str = "review",
) -> ReviewJob:
    if kind not in {"review", "comparison"}:
        raise ValueError("invalid_review_job_kind")
    if session.get(PullRequest, pr_id) is None:
        raise ValueError("pull_request_not_found")
    job = ReviewJob(
        id=f"job-{uuid.uuid4().hex[:16]}",
        pr_id=pr_id,
        memory_enabled=memory_enabled,
        kind=kind,
        status="queued",
        stage="queued",
    )
    session.add(job)
    session.commit()
    return job


def find_active_review_job(
    session: Session,
    *,
    pr_id: str,
    kind: str,
) -> ReviewJob | None:
    """Return the newest observable job for one stored PR and job kind."""
    if kind not in {"review", "comparison"}:
        raise ValueError("invalid_review_job_kind")
    if session.get(PullRequest, pr_id) is None:
        raise ValueError("pull_request_not_found")
    return session.scalar(
        select(ReviewJob)
        .where(
            ReviewJob.pr_id == pr_id,
            ReviewJob.kind == kind,
            ReviewJob.status.in_(("queued", "running")),
        )
        .order_by(ReviewJob.updated_at.desc(), ReviewJob.created_at.desc(), ReviewJob.id.desc())
    )


def list_repository_active_jobs(
    session: Session, *, repository_id: str
) -> list[tuple[ReviewJob, PullRequest]]:
    """Return nonterminal work for one repository without exposing other banks."""

    if session.get(Repository, repository_id) is None:
        raise ValueError("Repository not found")
    return list(
        session.execute(
            select(ReviewJob, PullRequest)
            .join(PullRequest, ReviewJob.pr_id == PullRequest.id)
            .where(
                PullRequest.repository_id == repository_id,
                ReviewJob.status.in_(("queued", "running")),
            )
            .order_by(ReviewJob.updated_at.desc(), ReviewJob.id.desc())
        ).all()
    )


def claim_review_job(
    session: Session,
    *,
    pr_id: str,
    memory_enabled: bool,
    kind: str = "review",
) -> ReviewJobClaim:
    """Atomically create work or reuse the active same-PR/same-kind job."""
    if kind not in {"review", "comparison"}:
        raise ValueError("invalid_review_job_kind")

    if session.bind is not None and session.bind.dialect.name == "sqlite":
        session.connection().exec_driver_sql("BEGIN IMMEDIATE")
        pull_request = session.get(PullRequest, pr_id)
    else:
        pull_request = session.scalar(
            select(PullRequest)
            .where(PullRequest.id == pr_id)
            .with_for_update()
        )
    if pull_request is None:
        session.rollback()
        raise ValueError("pull_request_not_found")

    active = session.scalar(
        select(ReviewJob)
        .where(
            ReviewJob.pr_id == pr_id,
            ReviewJob.kind == kind,
            ReviewJob.status.in_(("queued", "running")),
        )
        .order_by(ReviewJob.updated_at.desc(), ReviewJob.created_at.desc(), ReviewJob.id.desc())
    )
    if active is not None:
        if kind == "review" and active.memory_enabled != memory_enabled:
            session.rollback()
            raise ReviewModeConflict("A review with a different memory mode is already running.")
        session.commit()
        return ReviewJobClaim(job=active, created=False)

    job = ReviewJob(
        id=f"job-{uuid.uuid4().hex[:16]}",
        pr_id=pr_id,
        memory_enabled=memory_enabled,
        kind=kind,
        status="queued",
        stage="queued",
    )
    session.add(job)
    session.commit()
    return ReviewJobClaim(job=job, created=True)


def reconcile_interrupted_jobs(sessions: sessionmaker[Session]) -> int:
    """Fail nonterminal jobs left behind by a previous API process.

    Retrying a partially executed review could duplicate provider calls or persisted
    review runs. A new request is therefore required after a restart.
    """
    with sessions() as session:
        jobs = session.scalars(
            select(ReviewJob).where(ReviewJob.status.in_(("queued", "running")))
        ).all()
        if not jobs:
            return 0
        for job in jobs:
            job.status = "failed"
            job.stage = "failed"
            job.error_code = "job_interrupted_by_restart"
            job.updated_at = next_job_timestamp(job.updated_at)
        session.commit()
        return len(jobs)


def execute_review_job(
    sessions: sessionmaker[Session],
    *,
    job_id: str,
    model_factory: Callable[[], ReviewModel],
    memory_client_factory: Callable[[], Any] | None,
) -> None:
    model: ReviewModel | None = None
    owns_job = False
    try:
        with sessions() as session:
            job = session.get(ReviewJob, job_id)
            if job is None or job.status != "queued":
                return
            comparison = job.kind == "comparison"
            stage = (
                "starting_hindsight"
                if comparison or job.memory_enabled
                else "reviewing_diff"
            )
            claimed = session.execute(
                update(ReviewJob)
                .where(ReviewJob.id == job_id, ReviewJob.status == "queued")
                .values(status="running", stage=stage, updated_at=next_job_timestamp(job.updated_at))
                .execution_options(synchronize_session=False)
            )
            if claimed.rowcount != 1:
                session.rollback()
                return
            session.commit()
            owns_job = True
            session.refresh(job)

            if (comparison or job.memory_enabled) and memory_client_factory is None:
                raise ValueError("hindsight_unavailable")
            model = model_factory()

            def report_memory_stage(stage: str) -> None:
                job.stage = stage
                job.updated_at = next_job_timestamp(job.updated_at)
                session.commit()

            if comparison:
                assert memory_client_factory is not None
                with memory_client_factory() as client:
                    if client is None:
                        raise ValueError("hindsight_unavailable")
                    memory_run = ReviewService(session, model).run(
                        pr_id=job.pr_id, memory_client=client, historical_only=True,
                        on_stage=report_memory_stage, commit=False,
                    )
                    job.review_run_id = memory_run.id
                    job.updated_at = next_job_timestamp(job.updated_at)
                    session.commit()
                job.stage = "reviewing_baseline"
                job.updated_at = next_job_timestamp(job.updated_at)
                session.commit()
                baseline_run = ReviewService(session, model).run(
                    pr_id=job.pr_id, memory_client=None, commit=False
                )
                job.baseline_run_id = baseline_run.id
            else:
                memory_context = (
                    memory_client_factory()
                    if job.memory_enabled and memory_client_factory is not None
                    else nullcontext(None)
                )
                with memory_context as client:
                    if job.memory_enabled and client is None:
                        raise ValueError("hindsight_unavailable")
                    if not job.memory_enabled:
                        job.stage = "reviewing_diff"
                        job.updated_at = next_job_timestamp(job.updated_at)
                        session.commit()
                    run = ReviewService(session, model).run(
                        pr_id=job.pr_id, memory_client=client, on_stage=report_memory_stage, commit=False,
                    )
                job.review_run_id = run.id
            job.status = "complete"
            job.stage = "complete"
            job.updated_at = next_job_timestamp(job.updated_at)
            session.commit()
    except Exception as exc:
        if not owns_job:
            logger.warning("Review job claim failed for %s", job_id)
            try:
                with sessions() as session:
                    pending = session.get(ReviewJob, job_id)
                    if pending is not None and pending.status == "queued":
                        session.execute(
                            update(ReviewJob)
                            .where(ReviewJob.id == job_id, ReviewJob.status == "queued")
                            .values(status="failed", stage="failed", error_code="review_service_unavailable",
                                    updated_at=next_job_timestamp(pending.updated_at))
                        )
                        session.commit()
            except Exception:
                logger.warning("Could not record review job claim failure for %s", job_id)
            return
        with sessions() as session:
            job = session.get(ReviewJob, job_id)
            if job is not None:
                job.status = "failed"
                job.stage = "failed"
                code = str(exc) if isinstance(exc, ValueError) else ""
                job.error_code = (
                    "review_model_invalid_response" if isinstance(exc, ReviewModelResponseError)
                    else "review_model_timeout" if isinstance(exc, ReviewModelTimeoutError)
                    else "hindsight_recall_timeout" if isinstance(exc, MemoryRecallTimeoutError)
                    else code if code in PUBLIC_REVIEW_ERRORS else "review_service_unavailable"
                )
                job.updated_at = next_job_timestamp(job.updated_at)
                session.commit()
    finally:
        close_review_model(model)
