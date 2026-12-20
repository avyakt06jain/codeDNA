from concurrent.futures import ThreadPoolExecutor
from contextlib import nullcontext
from datetime import datetime
from pathlib import Path
from threading import Barrier, local
from types import SimpleNamespace

import pytest
from fastapi import BackgroundTasks, HTTPException
from sqlalchemy import event, select, update

from codedna_memory.api import create_app
from codedna_memory.constants import CANDIDATE_PR_ID, SOURCE_PR_ID
from codedna_memory.database import create_database_engine, initialize_schema, seed_synthetic_provenance, session_factory
from codedna_memory.models import ReviewJob, ReviewRun
from codedna_memory.review_jobs import claim_review_job, create_review_job, execute_review_job, find_active_review_job, list_repository_active_jobs, reconcile_interrupted_jobs
from codedna_memory.review_schemas import CandidateFinding, ReviewModelOutput
from codedna_memory.review_schemas import ReviewRequest


class JobModel:
    provider = "test"
    model_name = "job-model"

    def generate(self, parsed, evidence):
        return ReviewModelOutput(
            findings=[CandidateFinding(file_path="src/orders/update.ts", new_line=16, severity="warning", category="general", title="Review direct persistence update", explanation="The direct persistence update deserves explicit review before merge.", confidence="medium")]
        )


@pytest.mark.parametrize("kind", ["review", "comparison"])
def test_memory_job_reports_recall_and_generation_separately(tmp_path, kind):
    engine = create_database_engine(f"sqlite:///{tmp_path / 'stages.sqlite3'}")
    initialize_schema(engine)
    sessions = session_factory(engine)
    with sessions() as session:
        seed_synthetic_provenance(session)
        job_id = create_review_job(session, pr_id=CANDIDATE_PR_ID, memory_enabled=True, kind=kind).id

    observed = []

    def observe():
        with sessions() as session:
            job = session.get(ReviewJob, job_id)
            observed.append((job.stage, job.updated_at))

    class Memory:
        def recall(self, **kwargs):
            observe()
            return SimpleNamespace(results=[], chunks={})

    class Model(JobModel):
        def generate(self, parsed, evidence):
            observe()
            return ReviewModelOutput(findings=[])

    execute_review_job(sessions, job_id=job_id, model_factory=Model, memory_client_factory=lambda: nullcontext(Memory()))
    assert [stage for stage, _ in observed] == [
        "recalling_memory", "generating_memory_review",
        *(["reviewing_baseline"] if kind == "comparison" else []),
    ]
    assert observed[1][1] >= observed[0][1]
    with sessions() as session:
        assert session.get(ReviewJob, job_id).status == "complete"


def test_recall_timeout_is_safe_for_job_and_sync_review(tmp_path):
    class TimedOutMemory:
        def recall(self, **_kwargs):
            raise TimeoutError("private transport details")

    url = f"sqlite:///{tmp_path / 'recall-timeout.sqlite3'}"
    engine = create_database_engine(url)
    initialize_schema(engine)
    sessions = session_factory(engine)
    with sessions() as session:
        seed_synthetic_provenance(session)
        job_id = create_review_job(session, pr_id=CANDIDATE_PR_ID, memory_enabled=True).id
    factory = lambda: nullcontext(TimedOutMemory())
    execute_review_job(sessions, job_id=job_id, model_factory=JobModel, memory_client_factory=factory)
    with sessions() as session:
        job = session.get(ReviewJob, job_id)
        assert (job.status, job.error_code) == ("failed", "hindsight_recall_timeout")
        assert session.scalars(select(ReviewRun)).all() == []
    app = create_app(database_url=url, model_factory=JobModel, memory_client_factory=factory)
    route = next(item.endpoint for item in app.routes if getattr(item, "path", None) == "/api/prs/{pr_id}/reviews")
    with pytest.raises(HTTPException) as error:
        route(CANDIDATE_PR_ID, ReviewRequest(memory_enabled=True))
    assert (error.value.status_code, error.value.detail) == (503, "hindsight_recall_timeout")


@pytest.mark.parametrize("corruption", [None, "other_pr", "other_mode", "incomplete"])
def test_completed_review_job_only_returns_matching_run(tmp_path, corruption):
    url = f"sqlite:///{tmp_path / 'review-result.sqlite3'}"
    app = create_app(database_url=url)
    sessions = session_factory(create_database_engine(url))
    with sessions() as session:
        job = create_review_job(session, pr_id=CANDIDATE_PR_ID, memory_enabled=False)
        run = ReviewRun(
            id="review-result-test",
            pr_id=SOURCE_PR_ID if corruption == "other_pr" else CANDIDATE_PR_ID,
            mode="memory" if corruption == "other_mode" else "baseline",
            status="running" if corruption == "incomplete" else "complete",
        )
        session.add(run)
        session.flush()
        job.review_run_id = run.id
        job.status = job.stage = "complete"
        session.commit()
        job_id = job.id
    endpoint = next(item.endpoint for item in app.routes if getattr(item, "path", None) == "/api/review-jobs/{job_id}")
    payload = endpoint(job_id)
    assert payload["review_mode"] == "baseline"
    if corruption is None:
        assert payload["review"]["run_id"] == "review-result-test"
    else:
        assert "review" not in payload
        assert payload["review_run_id"] is None


def test_model_cleanup_failure_preserves_completed_job(tmp_path):
    class ClosingModel(JobModel):
        def close(self):
            raise RuntimeError("private cleanup error")

    engine = create_database_engine(f"sqlite:///{tmp_path / 'cleanup-job.sqlite3'}")
    initialize_schema(engine)
    sessions = session_factory(engine)
    with sessions() as session:
        seed_synthetic_provenance(session)
        job_id = create_review_job(session, pr_id=CANDIDATE_PR_ID, memory_enabled=False).id
    execute_review_job(sessions, job_id=job_id, model_factory=ClosingModel, memory_client_factory=None)
    with sessions() as session:
        job = session.get(ReviewJob, job_id)
        assert job.status == "complete"
        assert job.review_run_id is not None


def test_active_job_discovery_is_scoped_to_pr_and_kind(tmp_path: Path):
    engine = create_database_engine(f"sqlite:///{tmp_path / 'active-jobs.sqlite3'}")
    initialize_schema(engine)
    sessions = session_factory(engine)
    with sessions() as session:
        seed_synthetic_provenance(session)
        review = create_review_job(session, pr_id=CANDIDATE_PR_ID, memory_enabled=True)
        comparison = create_review_job(
            session, pr_id=CANDIDATE_PR_ID, memory_enabled=True, kind="comparison"
        )
        assert find_active_review_job(
            session, pr_id=CANDIDATE_PR_ID, kind="review"
        ).id == review.id
        assert find_active_review_job(
            session, pr_id=CANDIDATE_PR_ID, kind="comparison"
        ).id == comparison.id
        review.status = "complete"
        review.stage = "complete"
        session.commit()
        assert find_active_review_job(
            session, pr_id=CANDIDATE_PR_ID, kind="review"
        ) is None


def test_repository_active_jobs_are_scoped_and_exclude_terminal_work(tmp_path: Path):
    engine = create_database_engine(f"sqlite:///{tmp_path / 'repo-active-jobs.sqlite3'}")
    initialize_schema(engine)
    sessions = session_factory(engine)
    with sessions() as session:
        seed_synthetic_provenance(session)
        active = create_review_job(
            session, pr_id=CANDIDATE_PR_ID, memory_enabled=True, kind="comparison"
        )
        terminal = create_review_job(
            session, pr_id=CANDIDATE_PR_ID, memory_enabled=False
        )
        terminal.status = "complete"
        terminal.stage = "complete"
        session.commit()

        rows = list_repository_active_jobs(
            session, repository_id="repo-acme-commerce"
        )
        assert [(job.id, pull_request.id) for job, pull_request in rows] == [
            (active.id, CANDIDATE_PR_ID)
        ]
        assert list_repository_active_jobs(
            session, repository_id="repo-analytics-service"
        ) == []


def test_concurrent_claims_reuse_one_active_job(tmp_path: Path):
    engine = create_database_engine(f"sqlite:///{tmp_path / 'claimed-jobs.sqlite3'}")
    initialize_schema(engine)
    sessions = session_factory(engine)
    with sessions() as session:
        seed_synthetic_provenance(session)

    def claim():
        with sessions() as session:
            return claim_review_job(
                session,
                pr_id=CANDIDATE_PR_ID,
                memory_enabled=True,
            )

    with ThreadPoolExecutor(max_workers=2) as workers:
        claims = list(workers.map(lambda _index: claim(), range(2)))

    assert len({item.job.id for item in claims}) == 1
    assert sum(item.created for item in claims) == 1
    with sessions() as session:
        jobs = session.scalars(
            select(ReviewJob).where(
                ReviewJob.pr_id == CANDIDATE_PR_ID,
                ReviewJob.kind == "review",
                ReviewJob.status.in_(("queued", "running")),
            )
        ).all()
        assert len(jobs) == 1


@pytest.mark.parametrize("existing_mode", [True, False])
def test_review_creation_rejects_opposite_active_mode(tmp_path: Path, existing_mode: bool):
    database_url = f"sqlite:///{tmp_path / 'mode-conflict.sqlite3'}"
    app = create_app(database_url=database_url)
    sessions = session_factory(create_database_engine(database_url))
    with sessions() as session:
        existing = claim_review_job(
            session, pr_id=CANDIDATE_PR_ID, memory_enabled=existing_mode
        )
        existing_id = existing.job.id
    endpoint = next(
        route.endpoint for route in app.routes
        if getattr(route, "path", None) == "/api/prs/{pr_id}/review-jobs"
    )
    tasks = BackgroundTasks()
    with pytest.raises(HTTPException) as error:
        endpoint(CANDIDATE_PR_ID, ReviewRequest(memory_enabled=not existing_mode), tasks)
    assert error.value.status_code == 409
    assert not tasks.tasks
    with sessions() as session:
        assert [job.id for job in session.scalars(select(ReviewJob))] == [existing_id]


def test_background_job_persists_progress_and_result(tmp_path: Path):
    engine = create_database_engine(f"sqlite:///{tmp_path / 'jobs.sqlite3'}")
    initialize_schema(engine)
    sessions = session_factory(engine)
    with sessions() as session:
        seed_synthetic_provenance(session)
        job = create_review_job(session, pr_id=CANDIDATE_PR_ID, memory_enabled=False)
        assert job.status == "queued"

    execute_review_job(sessions, job_id=job.id, model_factory=JobModel, memory_client_factory=None)

    with sessions() as session:
        stored = session.get(ReviewJob, job.id)
        assert stored is not None
        assert stored.status == "complete"
        assert stored.stage == "complete"
        assert stored.review_run_id is not None
        assert stored.error_code is None


def test_concurrent_execution_claims_one_queued_job(tmp_path: Path):
    engine = create_database_engine(f"sqlite:///{tmp_path / 'execute-once.sqlite3'}")
    initialize_schema(engine)
    sessions = session_factory(engine)
    with sessions() as session:
        seed_synthetic_provenance(session)
        job_id = create_review_job(session, pr_id=CANDIDATE_PR_ID, memory_enabled=False).id

    barrier = Barrier(2, timeout=10)
    thread_state = local()
    model_starts = []

    def synchronize_initial_reads(_connection, _cursor, statement, _params, _context, _many):
        if (statement.lstrip().upper().startswith("SELECT") and "FROM review_jobs" in statement
                and not getattr(thread_state, "seen", False)):
            thread_state.seen = True
            barrier.wait()

    def model_factory():
        model_starts.append(True)
        return JobModel()

    event.listen(engine, "after_cursor_execute", synchronize_initial_reads)
    try:
        with ThreadPoolExecutor(max_workers=2) as workers:
            futures = [workers.submit(
                execute_review_job, sessions, job_id=job_id, model_factory=model_factory,
                memory_client_factory=None,
            ) for _ in range(2)]
            for future in futures:
                future.result(timeout=20)
    finally:
        event.remove(engine, "after_cursor_execute", synchronize_initial_reads)

    with sessions() as session:
        assert session.get(ReviewJob, job_id).status == "complete"
        assert len(session.scalars(select(ReviewRun)).all()) == 1
    assert len(model_starts) == 1


@pytest.mark.parametrize("another_worker_claimed", [False, True])
def test_claim_error_only_fails_a_still_queued_job(tmp_path: Path, another_worker_claimed: bool):
    engine = create_database_engine(f"sqlite:///{tmp_path / 'claim-error.sqlite3'}")
    initialize_schema(engine)
    sessions = session_factory(engine)
    with sessions() as session:
        seed_synthetic_provenance(session)
        job_id = create_review_job(session, pr_id=CANDIDATE_PR_ID, memory_enabled=False).id

    injected = False

    def fail_first_claim(connection, _cursor, statement, _params, _context, _many):
        nonlocal injected
        if statement.startswith("UPDATE review_jobs") and not injected:
            injected = True
            if another_worker_claimed:
                with engine.begin() as other:
                    other.execute(update(ReviewJob).where(ReviewJob.id == job_id).values(
                        status="running", stage="reviewing_diff"
                    ))
            raise RuntimeError("test claim failure")

    event.listen(engine, "before_cursor_execute", fail_first_claim)
    try:
        execute_review_job(sessions, job_id=job_id, model_factory=JobModel, memory_client_factory=None)
    finally:
        event.remove(engine, "before_cursor_execute", fail_first_claim)

    with sessions() as session:
        stored = session.get(ReviewJob, job_id)
        assert stored.status == ("running" if another_worker_claimed else "failed")
        assert stored.error_code == (None if another_worker_claimed else "review_service_unavailable")
        assert session.scalars(select(ReviewRun)).all() == []


@pytest.mark.parametrize("error", [
    RuntimeError("credential should not be persisted"),
    ValueError("credential should not be persisted"),
    ValueError("x" * 200),
])
def test_background_job_records_sanitized_failure(tmp_path: Path, error):
    engine = create_database_engine(f"sqlite:///{tmp_path / 'failed-jobs.sqlite3'}")
    initialize_schema(engine)
    sessions = session_factory(engine)
    with sessions() as session:
        seed_synthetic_provenance(session)
        job = create_review_job(session, pr_id=CANDIDATE_PR_ID, memory_enabled=False)

    def broken_model():
        raise error

    execute_review_job(sessions, job_id=job.id, model_factory=broken_model, memory_client_factory=None)

    with sessions() as session:
        stored = session.get(ReviewJob, job.id)
        assert stored is not None
        assert stored.status == "failed"
        assert stored.error_code == "review_service_unavailable"


@pytest.mark.parametrize("kind", ["review", "comparison"])
@pytest.mark.parametrize("factory", [None, lambda: nullcontext(None)])
def test_memory_jobs_fail_closed_without_a_client(tmp_path: Path, kind, factory):
    engine = create_database_engine(f"sqlite:///{tmp_path / 'missing-memory.sqlite3'}")
    initialize_schema(engine)
    sessions = session_factory(engine)
    with sessions() as session:
        seed_synthetic_provenance(session)
        job = create_review_job(session, pr_id=CANDIDATE_PR_ID, memory_enabled=True, kind=kind)
        job_id = job.id

    execute_review_job(
        sessions, job_id=job_id, model_factory=JobModel, memory_client_factory=factory
    )

    with sessions() as session:
        stored = session.get(ReviewJob, job_id)
        assert stored.status == stored.stage == "failed"
        assert stored.error_code == "hindsight_unavailable"
        assert session.scalars(select(ReviewRun)).all() == []


def test_comparison_keeps_completed_memory_run_when_baseline_fails(tmp_path: Path):
    class FailingBaselineModel:
        provider = "test"
        model_name = "partial-comparison-test"

        def __init__(self):
            self.calls = 0

        def generate(self, parsed, evidence):
            self.calls += 1
            if self.calls == 2:
                raise RuntimeError("test baseline failure")
            return ReviewModelOutput(findings=[])

    class EmptyRecallClient:
        def recall(self, **kwargs):
            return SimpleNamespace(results=[], chunks={})

    engine = create_database_engine(f"sqlite:///{tmp_path / 'partial-comparison.sqlite3'}")
    initialize_schema(engine)
    sessions = session_factory(engine)
    with sessions() as session:
        seed_synthetic_provenance(session)
        job = create_review_job(session, pr_id=CANDIDATE_PR_ID, memory_enabled=True, kind="comparison")
        job_id = job.id

    execute_review_job(
        sessions, job_id=job_id, model_factory=FailingBaselineModel,
        memory_client_factory=lambda: nullcontext(EmptyRecallClient()),
    )
    with sessions() as session:
        stored = session.get(ReviewJob, job_id)
        assert stored.status == "failed"
        assert stored.error_code == "review_service_unavailable"
        assert stored.review_run_id is not None
        assert session.get(ReviewRun, stored.review_run_id).mode == "memory"
        assert stored.baseline_run_id is None
        assert len(session.scalars(select(ReviewRun)).all()) == 1

    app = create_app(database_url=f"sqlite:///{tmp_path / 'partial-comparison.sqlite3'}")
    latest = next(route.endpoint for route in app.routes if getattr(route, "path", None) == "/api/prs/{pr_id}/reviews/latest")
    assert latest(CANDIDATE_PR_ID, mode="memory")["review"] is None


def test_restart_reconciliation_fails_only_nonterminal_jobs(tmp_path: Path):
    engine = create_database_engine(f"sqlite:///{tmp_path / 'reconcile-jobs.sqlite3'}")
    initialize_schema(engine)
    sessions = session_factory(engine)
    with sessions() as session:
        seed_synthetic_provenance(session)
        queued = create_review_job(session, pr_id=CANDIDATE_PR_ID, memory_enabled=False)
        running = create_review_job(session, pr_id=CANDIDATE_PR_ID, memory_enabled=True)
        running.status = "running"
        running.stage = "recalling_and_reviewing"
        complete = create_review_job(session, pr_id=CANDIDATE_PR_ID, memory_enabled=False)
        complete.status = "complete"
        complete.stage = "complete"
        already_failed = create_review_job(session, pr_id=CANDIDATE_PR_ID, memory_enabled=False)
        already_failed.status = "failed"
        already_failed.stage = "failed"
        already_failed.error_code = "review_service_unavailable"
        session.commit()
        ids = queued.id, running.id, complete.id, already_failed.id

    assert reconcile_interrupted_jobs(sessions) == 2
    assert reconcile_interrupted_jobs(sessions) == 0

    with sessions() as session:
        queued, running, complete, already_failed = (
            session.get(ReviewJob, job_id) for job_id in ids
        )
        assert queued.status == running.status == "failed"
        assert queued.stage == running.stage == "failed"
        assert queued.error_code == running.error_code == "job_interrupted_by_restart"
        assert complete.status == "complete"
        assert complete.error_code is None
        assert already_failed.error_code == "review_service_unavailable"


def test_comparison_results_do_not_replace_standalone_reviews(tmp_path):
    url = f"sqlite:///{tmp_path / 'isolated-results.sqlite3'}"
    app = create_app(database_url=url)
    sessions = session_factory(create_database_engine(url))
    latest = next(route.endpoint for route in app.routes if getattr(route, "path", None) == "/api/prs/{pr_id}/reviews/latest")

    class Memory:
        def recall(self, **kwargs):
            return SimpleNamespace(results=[], chunks={})

    with sessions() as session:
        standalone = create_review_job(session, pr_id=CANDIDATE_PR_ID, memory_enabled=False).id
    execute_review_job(sessions, job_id=standalone, model_factory=JobModel, memory_client_factory=None)
    original = latest(CANDIDATE_PR_ID, mode="baseline")["review"]["run_id"]

    with sessions() as session:
        comparison = create_review_job(session, pr_id=CANDIDATE_PR_ID, memory_enabled=True, kind="comparison").id
    execute_review_job(sessions, job_id=comparison, model_factory=JobModel, memory_client_factory=lambda: nullcontext(Memory()))
    with sessions() as session:
        job = session.get(ReviewJob, comparison)
        assert job.status == "complete"
        assert job.baseline_run_id != original
        assert session.get(ReviewRun, job.review_run_id).mode == "memory"
    assert latest(CANDIDATE_PR_ID, mode="baseline")["review"]["run_id"] == original
    assert latest(CANDIDATE_PR_ID, mode="memory")["review"] is None


def test_job_timestamps_advance_at_browser_precision_when_clock_stalls(tmp_path, monkeypatch):
    import codedna_memory.review_jobs as jobs

    engine = create_database_engine(f"sqlite:///{tmp_path / 'clock.sqlite3'}")
    initialize_schema(engine)
    sessions = session_factory(engine)
    with sessions() as session:
        seed_synthetic_provenance(session)
        job = create_review_job(session, pr_id=CANDIDATE_PR_ID, memory_enabled=True, kind="comparison")
        job_id = job.id
        timestamps = [job.updated_at.replace(tzinfo=None)]

    monkeypatch.setattr(jobs, "utc_now", lambda: datetime(2000, 1, 1))

    def observe():
        with sessions() as session:
            timestamps.append(session.get(ReviewJob, job_id).updated_at)

    class Memory:
        def recall(self, **kwargs):
            observe()
            return SimpleNamespace(results=[], chunks={})

    class Model(JobModel):
        def generate(self, parsed, evidence):
            observe()
            return ReviewModelOutput(findings=[])

    execute_review_job(sessions, job_id=job_id, model_factory=Model, memory_client_factory=lambda: nullcontext(Memory()))
    observe()
    assert len(timestamps) == 5
    assert all(
        current.replace(microsecond=current.microsecond // 1000 * 1000)
        > previous.replace(microsecond=previous.microsecond // 1000 * 1000)
        for previous, current in zip(timestamps, timestamps[1:])
    )
    with sessions() as session:
        assert session.get(ReviewJob, job_id).status == "complete"
        queued = create_review_job(session, pr_id=CANDIDATE_PR_ID, memory_enabled=False)
        queued_id, queued_time = queued.id, queued.updated_at.replace(tzinfo=None)
    assert reconcile_interrupted_jobs(sessions) == 1
    with sessions() as session:
        assert session.get(ReviewJob, queued_id).updated_at > queued_time
    engine.dispose()
