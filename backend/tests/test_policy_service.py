from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from contextlib import nullcontext
from threading import Barrier
from uuid import uuid4

import pytest
from fastapi import HTTPException

from codedna_memory.api import create_app
from codedna_memory.constants import ANALYTICS_BANK_ID, ANALYTICS_DECISION_ID, ANALYTICS_PR_ID, CANDIDATE_PR_ID, DECISION_ID, SUPERSESSION_SOURCE_PR_ID, SUPERSEDING_DECISION_ID, SUPERSEDING_DOCUMENT_ID
from codedna_memory.database import create_database_engine, initialize_schema, seed_synthetic_provenance, session_factory
from codedna_memory.models import Decision, FeedbackEvent, MemoryDocument
from codedna_memory.policy_service import FeedbackConflict, PolicyConflict, record_feedback, supersede_decision
from codedna_memory.review_schemas import CandidateFinding, ReviewModelOutput, SupersedeRequest
from codedna_memory.review_service import ReviewService


class GeneralFindingModel:
    provider = "test"
    model_name = "test"

    def generate(self, parsed, evidence):
        return ReviewModelOutput(findings=[CandidateFinding(file_path="src/orders/update.ts", new_line=16, severity="warning", category="general", title="Review this direct update", explanation="This direct persistence update deserves explicit review.", confidence="medium")])


def seeded_session():
    engine = create_database_engine("sqlite+pysqlite:///:memory:")
    initialize_schema(engine)
    sessions = session_factory(engine)
    session = sessions()
    seed_synthetic_provenance(session)
    return session


def test_feedback_is_nonbinding_and_cannot_promote_policy():
    session = seeded_session()
    run = ReviewService(session, GeneralFindingModel()).run(pr_id=CANDIDATE_PR_ID, memory_client=None)
    finding = run.findings[0]
    event = record_feedback(session, finding_id=finding.id, action="accepted", actor_label="reviewer", reason="Useful here", confirm_as_policy=False)
    assert event.binding is False
    assert session.get(FeedbackEvent, event.id) is not None
    try:
        record_feedback(session, finding_id=finding.id, action="accepted", actor_label="reviewer", reason=None, confirm_as_policy=True)
    except ValueError as exc:
        assert str(exc) == "feedback_cannot_directly_create_policy"
    else:
        raise AssertionError("feedback promoted policy")


def test_explicit_maintainer_supersession_changes_authoritative_state():
    session = seeded_session()
    replacement = supersede_decision(
        session,
        decision_id=DECISION_ID,
        source_pr_id=SUPERSESSION_SOURCE_PR_ID,
        title="Shipment transitions use the shipping workflow",
        rule_text="Use OrderWorkflow.shipOrder() for transitions to shipped.",
        rationale="The specialized workflow emits shipment and audit events atomically.",
        scope={"paths": ["src/orders/**"], "operations": ["transition to shipped"]},
        actor_label="demo-maintainer",
    )
    assert replacement.id == SUPERSEDING_DECISION_ID
    assert replacement.supersedes_decision_id == DECISION_ID
    assert replacement.status == "active"
    assert session.get(Decision, DECISION_ID).status == "superseded"
    document = session.get(MemoryDocument, SUPERSEDING_DOCUMENT_ID)
    assert document is not None
    assert document.ingestion_status == "pending"


def test_independent_and_chained_supersessions_have_distinct_documents():
    with seeded_session() as session:
        def transition(decision_id, source_id, path):
            return supersede_decision(
                session, decision_id=decision_id, source_pr_id=source_id,
                title="Updated team guidance", rule_text="Use the approved persistence workflow.",
                rationale="Preserve the required consistency guarantees.",
                scope={"paths": [path]}, actor_label="demo-maintainer",
            )

        acme = transition(DECISION_ID, SUPERSESSION_SOURCE_PR_ID, "src/orders/**")
        analytics = transition(ANALYTICS_DECISION_ID, ANALYTICS_PR_ID, "src/events/**")
        analytics_id = analytics.id
        assert acme.id == SUPERSEDING_DECISION_ID
        assert analytics_id != acme.id
        document = session.query(MemoryDocument).filter_by(decision_id=analytics_id).one()
        assert document.bank_id == ANALYTICS_BANK_ID
        successor = transition(analytics_id, ANALYTICS_PR_ID, "src/events/**")
        assert successor.id not in {acme.id, analytics_id}
        assert successor.supersedes_decision_id == analytics_id
        assert session.get(Decision, analytics_id).status == "superseded"
        assert session.query(MemoryDocument).filter_by(decision_id=successor.id).one().bank_id == ANALYTICS_BANK_ID


def test_supersession_cannot_reverse_lineage_time():
    with seeded_session() as session:
        successor = supersede_decision(
            session, decision_id=DECISION_ID, source_pr_id=SUPERSESSION_SOURCE_PR_ID,
            title="Updated team guidance", rule_text="Use the approved persistence workflow.",
            rationale="Preserve the required consistency guarantees.",
            scope={"paths": ["src/orders/**"]}, actor_label="demo-maintainer",
        )
        with pytest.raises(ValueError, match="^supersession_source_predates_decision$"):
            supersede_decision(
                session, decision_id=successor.id, source_pr_id=CANDIDATE_PR_ID,
                title="Updated team guidance", rule_text="Use the approved persistence workflow.",
                rationale="Preserve the required consistency guarantees.",
                scope={"paths": ["src/orders/**"]}, actor_label="demo-maintainer",
            )
        assert session.get(Decision, successor.id).status == "active"
        assert session.query(Decision).filter_by(supersedes_decision_id=successor.id).count() == 0


@pytest.mark.parametrize("corruption", ["cross_parent", "cross_child", "missing", "cycle", "fork"])
def test_lineage_endpoint_rejects_corrupt_graphs(tmp_path, corruption):
    url = f"sqlite:///{tmp_path / 'lineage.sqlite3'}"
    app = create_app(database_url=url)
    engine = create_database_engine(url)
    with session_factory(engine)() as session:
        root = session.get(Decision, DECISION_ID)
        other = session.get(Decision, ANALYTICS_DECISION_ID)
        if corruption == "cross_parent":
            root.supersedes_decision_id = other.id
        elif corruption == "cross_child":
            other.supersedes_decision_id = root.id
        elif corruption == "missing":
            root.supersedes_decision_id = "DEC-missing"
        elif corruption == "cycle":
            root.supersedes_decision_id = root.id
        else:
            for suffix in ("one", "two"):
                session.add(Decision(
                    id=f"DEC-{suffix}", repository_id=root.repository_id,
                    source_pr_id=root.source_pr_id, title="Test successor",
                    rule_text="Test guidance", rationale="Test rationale",
                    scope_json=root.scope_json, authority="reviewer_confirmed",
                    status="active", effective_at=root.effective_at,
                    supersedes_decision_id=root.id,
                ))
        session.commit()
    route = next(item.endpoint for item in app.routes
                 if getattr(item, "path", None) == "/api/decisions/{decision_id}/lineage")
    with pytest.raises(HTTPException) as error:
        route(DECISION_ID)
    assert (error.value.status_code, error.value.detail) == (409, "invalid_decision_lineage")
    if corruption == "fork":
        with pytest.raises(HTTPException) as child_error:
            route("DEC-one")
        assert (child_error.value.status_code, child_error.value.detail) == (409, "invalid_decision_lineage")
    detail = next(item.endpoint for item in app.routes
                  if getattr(item, "path", None) == "/api/decisions/{decision_id}")
    with pytest.raises(HTTPException) as detail_error:
        detail(DECISION_ID)
    assert (detail_error.value.status_code, detail_error.value.detail) == (409, "invalid_decision_lineage")


def test_decision_reads_reject_cross_repository_source(tmp_path):
    url = f"sqlite:///{tmp_path / 'source.sqlite3'}"
    app = create_app(database_url=url)
    with session_factory(create_database_engine(url))() as session:
        session.get(Decision, DECISION_ID).source_pr_id = ANALYTICS_PR_ID
        session.commit()
    routes = {item.path: item.endpoint for item in app.routes if hasattr(item, "path")}
    reads = [
        lambda: routes["/api/repositories/{repository_id}/decisions"]("repo-acme-commerce"),
        lambda: routes["/api/decisions/{decision_id}"](DECISION_ID),
        lambda: routes["/api/decisions/{decision_id}/lineage"](DECISION_ID),
    ]
    for read in reads:
        with pytest.raises(HTTPException) as error:
            read()
        assert (error.value.status_code, error.value.detail) == (409, "invalid_decision_provenance")


def test_concurrent_supersession_has_one_winner(tmp_path):
    engine = create_database_engine(f"sqlite:///{tmp_path / 'supersession.sqlite3'}")
    initialize_schema(engine)
    sessions = session_factory(engine)
    with sessions() as session:
        seed_synthetic_provenance(session)
    start = Barrier(2)

    def supersede():
        with sessions() as session:
            start.wait()
            try:
                return supersede_decision(
                    session, decision_id=DECISION_ID, source_pr_id=SUPERSESSION_SOURCE_PR_ID,
                    title="Shipment transitions", rule_text="Use the shipping workflow.",
                    rationale="Preserve shipment audit events.", scope={"paths": ["src/orders/**"]},
                    actor_label="demo-maintainer",
                ).id
            except PolicyConflict as exc:
                return str(exc)

    with ThreadPoolExecutor(max_workers=2) as workers:
        results = list(workers.map(lambda _: supersede(), range(2)))
    assert sorted(results) == sorted([SUPERSEDING_DECISION_ID, "active_decision_not_found"])
    with sessions() as session:
        assert session.get(Decision, DECISION_ID).status == "superseded"
        assert session.get(Decision, SUPERSEDING_DECISION_ID).status == "active"
        assert session.get(MemoryDocument, SUPERSEDING_DOCUMENT_ID).ingestion_status == "pending"


def test_supersession_endpoint_reports_conflict(tmp_path):
    app = create_app(database_url=f"sqlite:///{tmp_path / 'policy-api.sqlite3'}",
                     memory_client_factory=lambda: nullcontext(None))
    route = next(item.endpoint for item in app.routes
                 if getattr(item, "path", None) == "/api/decisions/{decision_id}/supersede")
    request = SupersedeRequest(
        source_pr_id=SUPERSESSION_SOURCE_PR_ID, title="Shipment transitions",
        rule_text="Use the shipping workflow.", rationale="Preserve shipment audit events.",
        scope={"paths": ["src/orders/**"]}, actor_label="demo-maintainer",
    )
    assert route(DECISION_ID, request)["id"] == SUPERSEDING_DECISION_ID
    with pytest.raises(HTTPException) as error:
        route(DECISION_ID, request)
    assert error.value.status_code == 409
    assert error.value.detail == "active_decision_not_found"


@pytest.mark.parametrize("scope", [
    {}, {"paths": None}, {"paths": []}, {"paths": [" "]},
    {"paths": ["src/orders/**", None]}, {"paths": ["../secret"]},
    {"paths": ["/src/orders/**"]}, {"paths": ["src\\orders\\**"]},
])
def test_invalid_scope_cannot_supersede_active_policy(scope):
    with seeded_session() as session:
        with pytest.raises(ValueError, match="^invalid_decision_scope$"):
            supersede_decision(
                session, decision_id=DECISION_ID, source_pr_id=SUPERSESSION_SOURCE_PR_ID,
                title="Shipment transitions", rule_text="Use the shipping workflow.",
                rationale="Preserve the shipment audit events.", scope=scope,
                actor_label="demo-maintainer",
            )
        assert session.get(Decision, DECISION_ID).status == "active"
        assert session.get(Decision, SUPERSEDING_DECISION_ID) is None
        assert session.get(MemoryDocument, SUPERSEDING_DOCUMENT_ID) is None


def test_feedback_submission_is_idempotent_under_concurrent_retries(tmp_path):
    engine = create_database_engine(f"sqlite:///{tmp_path / 'feedback-retry.sqlite3'}")
    initialize_schema(engine)
    sessions = session_factory(engine)
    with sessions() as session:
        seed_synthetic_provenance(session)
        run = ReviewService(session, GeneralFindingModel()).run(pr_id=CANDIDATE_PR_ID, memory_client=None)
        finding_id = run.findings[0].id
    submission_id = uuid4()
    barrier = Barrier(2)

    def submit():
        with sessions() as session:
            barrier.wait()
            return record_feedback(
                session, finding_id=finding_id, action="accepted", actor_label="reviewer",
                reason="Useful here", confirm_as_policy=False, submission_id=submission_id,
            ).id

    with ThreadPoolExecutor(max_workers=2) as pool:
        futures = [pool.submit(submit) for _ in range(2)]
        ids = [future.result() for future in futures]
    assert ids == [f"feedback-{submission_id.hex}"] * 2
    with sessions() as session:
        assert len(session.query(FeedbackEvent).all()) == 1
        with pytest.raises(FeedbackConflict, match="feedback_submission_conflict"):
            record_feedback(
                session, finding_id=finding_id, action="rejected", actor_label="reviewer",
                reason="Useful here", confirm_as_policy=False, submission_id=submission_id,
            )
        assert len(session.query(FeedbackEvent).all()) == 1


def test_failed_memory_retention_can_be_retried_explicitly(tmp_path):
    url = f"sqlite+pysqlite:///{tmp_path / 'retry.db'}"

    class Client:
        def __init__(self):
            self.calls = []
            self.fail = False

        def retain(self, **kwargs):
            self.calls.append(kwargs["document_id"])
            if self.fail:
                raise RuntimeError("private provider details")

    client = Client()
    app = create_app(database_url=url, memory_client_factory=lambda: nullcontext(client))
    endpoint = next(route.endpoint for route in app.routes if route.path == "/api/decisions/{decision_id}/retention/retry")
    engine = create_database_engine(url)
    with session_factory(engine)() as session:
        document = session.get(MemoryDocument, "decision-DEC-0042")
        assert document is not None
        document.ingestion_status = "failed"
        session.commit()

    assert endpoint(DECISION_ID) == {"decision_id": DECISION_ID, "ingestion_status": "ready"}
    assert client.calls == ["decision-DEC-0042"]
    with pytest.raises(HTTPException) as conflict:
        endpoint(DECISION_ID)
    assert conflict.value.status_code == 409
    assert len(client.calls) == 1

    with session_factory(engine)() as session:
        document = session.get(MemoryDocument, "decision-DEC-0042")
        document.ingestion_status = "failed"
        session.commit()
    client.fail = True
    with pytest.raises(HTTPException) as failure:
        endpoint(DECISION_ID)
    assert failure.value.status_code == 503
    assert failure.value.detail == "hindsight_retain_failed"
    with session_factory(engine)() as session:
        document = session.get(MemoryDocument, "decision-DEC-0042")
        assert document.ingestion_status == "failed"
        assert document.last_error == "hindsight_retain_failed"
        document.bank_id = "foreign-bank"
        session.commit()
    with pytest.raises(HTTPException) as provenance:
        endpoint(DECISION_ID)
    assert provenance.value.status_code == 409
    assert len(client.calls) == 2
    engine.dispose()
