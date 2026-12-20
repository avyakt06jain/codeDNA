from contextlib import nullcontext
from datetime import timedelta
import json
from types import SimpleNamespace

import pytest

from codedna_memory.api import create_app
from codedna_memory.constants import (
    LEDGER_BANK_ID,
    LEDGER_CANDIDATE_PR_DIFF,
    LEDGER_CANDIDATE_PR_ID,
    LEDGER_DECISION_ID,
    LEDGER_DOCUMENT_ID,
    LEDGER_PR_ID,
    PAYMENTS_BANK_ID,
    PAYMENTS_CANDIDATE_PR_DIFF,
    PAYMENTS_CANDIDATE_PR_ID,
    PAYMENTS_DECISION_ID,
    PAYMENTS_DOCUMENT_ID,
    PAYMENTS_PR_ID,
    ACCESS_BANK_ID,
    ACCESS_CANDIDATE_PR_DIFF,
    ACCESS_CANDIDATE_PR_ID,
    ACCESS_DECISION_ID,
    ACCESS_DOCUMENT_ID,
    ACCESS_PR_ID,
    NOTIFICATIONS_BANK_ID,
    NOTIFICATIONS_CANDIDATE_PR_DIFF,
    NOTIFICATIONS_CANDIDATE_PR_ID,
    NOTIFICATIONS_DECISION_ID,
    NOTIFICATIONS_DOCUMENT_ID,
    NOTIFICATIONS_PR_ID,
    WAREHOUSE_BANK_ID,
    WAREHOUSE_CANDIDATE_PR_DIFF,
    WAREHOUSE_CANDIDATE_PR_ID,
    WAREHOUSE_DECISION_ID,
    WAREHOUSE_DOCUMENT_ID,
    WAREHOUSE_PR_ID,
    BILLING_BANK_ID,
    BILLING_CANDIDATE_PR_DIFF,
    BILLING_CANDIDATE_PR_ID,
    BILLING_DECISION_ID,
    BILLING_DOCUMENT_ID,
    BILLING_PR_ID,
    ANALYTICS_BANK_ID,
    ANALYTICS_CANDIDATE_PR_DIFF,
    ANALYTICS_CANDIDATE_PR_ID,
    ANALYTICS_DECISION_ID,
    ANALYTICS_DOCUMENT_ID,
    ANALYTICS_PR_ID,
)
from codedna_memory.database import (
    create_database_engine,
    initialize_schema,
    seed_synthetic_provenance,
    session_factory,
)
from codedna_memory.diff_parser import build_memory_query, parse_unified_diff
from codedna_memory.evaluation import evaluate_comparison
from codedna_memory.models import Decision, MemoryDocument, PullRequest, Repository, ReviewJob, ReviewRun
from codedna_memory.provenance import ProvenanceError, validate_recalled_fact
from codedna_memory.review_schemas import CandidateFinding, ReviewModelOutput
from codedna_memory.review_service import ReviewService, serialize_review
from codedna_memory.review_jobs import create_review_job, execute_review_job


def review(mode, *, findings, validated=None):
    return {
        "run_id": f"run-{mode}",
        "pr_id": "pr-120",
        "mode": mode,
        "provider": "test",
        "model": "same-model",
        "findings": findings,
        "retrieval": {"validated_evidence": validated or []},
    }


def test_memory_lab_accepts_grounded_difference():
    memory = review(
        "memory",
        findings=[{"category": "team_convention", "evidence_ids": ["DEC-0103"]}],
        validated=[{"decision_id": "DEC-0103"}],
    )
    baseline = review(
        "baseline", findings=[{"category": "general", "evidence_ids": []}]
    )
    result = evaluate_comparison(memory, baseline)
    assert result["passed"] is True
    assert result["counts"]["memory_citations"] == 1
    assert result["counts"]["baseline_citations"] == 0


def test_memory_lab_rejects_baseline_contamination():
    memory = review(
        "memory",
        findings=[{"category": "team_convention", "evidence_ids": ["DEC-0103"]}],
        validated=[{"decision_id": "DEC-0103"}],
    )
    baseline = review(
        "baseline",
        findings=[{"category": "team_convention", "evidence_ids": ["DEC-0103"]}],
    )
    result = evaluate_comparison(memory, baseline)
    assert result["passed"] is False
    assert result["checks"]["baseline_has_no_memory_citations"] is False


@pytest.mark.parametrize("corruption", ["candidate_is_source", "unconfirmed", "future_source", "same_time_source", "future_decision"])
def test_catalog_omits_invalid_historical_cases(tmp_path, corruption):
    url = f"sqlite:///{tmp_path / 'catalog-provenance.sqlite3'}"
    app = create_app(database_url=url)
    catalog = next(item.endpoint for item in app.routes if getattr(item, "path", None) == "/api/evaluation-cases")
    original_ids = {case["candidate_pr_id"] for case in catalog()}
    assert ANALYTICS_CANDIDATE_PR_ID in original_ids
    with session_factory(create_database_engine(url))() as session:
        decision = session.get(Decision, ANALYTICS_DECISION_ID)
        if corruption == "candidate_is_source":
            decision.source_pr_id = ANALYTICS_CANDIDATE_PR_ID
        elif corruption == "unconfirmed":
            decision.authority = "proposed"
        elif corruption == "future_decision":
            candidate = session.get(PullRequest, ANALYTICS_CANDIDATE_PR_ID)
            decision.effective_at = candidate.created_at + timedelta(seconds=1)
        else:
            candidate = session.get(PullRequest, ANALYTICS_CANDIDATE_PR_ID)
            source = session.get(PullRequest, decision.source_pr_id)
            source.created_at = candidate.created_at + timedelta(seconds=int(corruption == "future_source"))
        session.commit()
    cases = catalog()
    assert {case["candidate_pr_id"] for case in cases} == original_ids - {ANALYTICS_CANDIDATE_PR_ID}


@pytest.mark.parametrize("chronology", ["valid", "future_source", "future_decision"])
def test_comparison_worker_excludes_future_evidence(tmp_path, chronology):
    engine = create_database_engine(f"sqlite:///{tmp_path / 'historical-review.sqlite3'}")
    initialize_schema(engine)
    sessions = session_factory(engine)
    with sessions() as session:
        seed_synthetic_provenance(session)
        session.get(MemoryDocument, ANALYTICS_DOCUMENT_ID).ingestion_status = "ready"
        candidate = session.get(PullRequest, ANALYTICS_CANDIDATE_PR_ID)
        if chronology == "future_source":
            session.get(PullRequest, ANALYTICS_PR_ID).created_at = candidate.created_at
        elif chronology == "future_decision":
            session.get(Decision, ANALYTICS_DECISION_ID).effective_at = candidate.created_at + timedelta(seconds=1)
        session.commit()
        job_id = create_review_job(session, pr_id=ANALYTICS_CANDIDATE_PR_ID, memory_enabled=True, kind="comparison").id
    execute_review_job(sessions, job_id=job_id, model_factory=AnalyticsEvaluationModel,
                       memory_client_factory=lambda: nullcontext(AnalyticsRecallClient()))
    with sessions() as session:
        job = session.get(ReviewJob, job_id)
        assert job.status == "complete"
        result = serialize_review(session, session.get(ReviewRun, job.review_run_id))
        assert bool(result["retrieval"]["validated_evidence"]) == (chronology == "valid")
        if chronology != "valid":
            assert result["retrieval"]["rejected_evidence"] == [
                {"fact_id": "fact-analytics-1", "reason": "decision_not_historical"}
            ]
            assert not any(f["evidence_ids"] for f in result["findings"])


@pytest.mark.parametrize("corruption", ["none", "memory_mode", "baseline_mode", "memory_status", "baseline_status", "same_run", "provider", "model", "missing_identity", "future_source", "foreign_source"])
def test_comparison_reads_require_complete_runs_in_their_expected_roles(tmp_path, corruption):
    url = f"sqlite:///{tmp_path / 'comparison-roles.sqlite3'}"
    app = create_app(database_url=url)
    with session_factory(create_database_engine(url))() as session:
        memory = ReviewRun(id="review-memory-test", pr_id=ANALYTICS_CANDIDATE_PR_ID,
                           mode="baseline" if corruption == "memory_mode" else "memory",
                           status="failed" if corruption == "memory_status" else "complete",
                           retrieval_trace_json=json.dumps({"validated_evidence": [{
                               "decision_id": ANALYTICS_DECISION_ID,
                               "source_pr_id": "foreign" if corruption == "foreign_source" else ANALYTICS_PR_ID,
                           }]}),
                           provider="test", model_name="test")
        baseline = ReviewRun(id="review-baseline-test", pr_id=ANALYTICS_CANDIDATE_PR_ID,
                             mode="memory" if corruption == "baseline_mode" else "baseline",
                             status="failed" if corruption == "baseline_status" else "complete",
                             provider="test", model_name="test")
        if corruption == "provider":
            baseline.provider = "other"
        elif corruption == "model":
            baseline.model_name = "other"
        elif corruption == "missing_identity":
            memory.model_name = baseline.model_name = None
        elif corruption == "future_source":
            session.get(PullRequest, ANALYTICS_PR_ID).created_at = session.get(
                PullRequest, ANALYTICS_CANDIDATE_PR_ID
            ).created_at + timedelta(seconds=1)
        session.add_all([memory, baseline])
        session.flush()
        session.add(ReviewJob(
            id="job-comparison-test", pr_id=ANALYTICS_CANDIDATE_PR_ID, memory_enabled=True,
            kind="comparison", status="complete", stage="complete", review_run_id=memory.id,
            baseline_run_id=memory.id if corruption == "same_run" else baseline.id,
        ))
        session.commit()
    routes = {item.path: item.endpoint for item in app.routes if hasattr(item, "path")}
    job = routes["/api/review-jobs/{job_id}"]("job-comparison-test")
    latest = routes["/api/prs/{pr_id}/comparisons/latest"](ANALYTICS_CANDIDATE_PR_ID)
    case = next((item for item in routes["/api/evaluation-cases"]()
                 if item["candidate_pr_id"] == ANALYTICS_CANDIDATE_PR_ID), None)
    if corruption == "none":
        assert job["comparison"] is not None
        assert latest["comparison"] is not None
        assert case["latest_evaluation"] is not None
    else:
        assert "comparison" not in job
        assert latest["comparison"] is None
        if corruption == "future_source":
            assert case is None
        else:
            assert case["latest_evaluation"] is None


@pytest.mark.parametrize("other_category", ["general", "team_convention"])
def test_grounded_guardrail_requires_citations_on_each_team_finding(other_category):
    memory = review("memory", findings=[
        {"category": "team_convention", "evidence_ids": []},
        {"category": other_category, "evidence_ids": ["DEC-0103"]},
    ], validated=[{"decision_id": "DEC-0103"}])
    result = evaluate_comparison(memory, review("baseline", findings=[]))
    assert result["checks"]["memory_produced_grounded_team_finding"] is False
    assert result["passed"] is False


@pytest.mark.parametrize(
    ("field", "check"),
    [("pr_id", "same_candidate"), ("provider", "same_model"), ("model", "same_model")],
)
@pytest.mark.parametrize("value", [None, "", "   "])
def test_memory_lab_rejects_matching_missing_identity(field, check, value):
    memory = review(
        "memory",
        findings=[{"category": "team_convention", "evidence_ids": ["DEC-0103"]}],
        validated=[{"decision_id": "DEC-0103"}],
    )
    baseline = review("baseline", findings=[])
    memory[field] = baseline[field] = value
    result = evaluate_comparison(memory, baseline)
    assert result["checks"][check] is False
    assert result["passed"] is False


class AnalyticsEvaluationModel:
    provider = "test"
    model_name = "analytics-evaluation-model"

    def generate(self, parsed, evidence):
        line = next(
            item for item in parsed.added_lines if "toLocaleString" in item.value
        )
        if evidence:
            return ReviewModelOutput(
                findings=[
                    CandidateFinding(
                        file_path=line.file_path,
                        new_line=line.new_line,
                        severity="warning",
                        category="team_convention",
                        title="Timestamp persistence conflicts with team guidance",
                        explanation=(
                            "The locale-formatted value conflicts with the validated "
                            "repository decision supplied to this review."
                        ),
                        suggested_change="Persist a region-independent timestamp representation.",
                        confidence="high",
                        evidence_ids=[ANALYTICS_DECISION_ID],
                    )
                ]
            )
        return ReviewModelOutput(
            findings=[
                CandidateFinding(
                    file_path=line.file_path,
                    new_line=line.new_line,
                    severity="info",
                    category="general",
                    title="Review locale-formatted timestamp persistence",
                    explanation=(
                        "Locale-formatted values can be difficult to compare consistently "
                        "when stored as application data."
                    ),
                    confidence="medium",
                )
            ]
        )


class AnalyticsRecallClient:
    def __init__(self):
        self.calls = []

    def recall(self, **kwargs):
        self.calls.append(kwargs)
        return SimpleNamespace(
            results=[
                SimpleNamespace(
                    id="fact-analytics-1",
                    document_id=ANALYTICS_DOCUMENT_ID,
                    chunk_id="chunk-analytics-1",
                    metadata={
                        "repository_id": "repo-analytics-service",
                        "repository_slug": "analytics-service",
                        "decision_id": ANALYTICS_DECISION_ID,
                        "source_pr_id": ANALYTICS_PR_ID,
                        "authority": "reviewer_confirmed",
                        "fixture_type": "synthetic",
                    },
                )
            ],
            chunks={"chunk-analytics-1": "validated analytics history"},
        )


def test_review_persists_repeated_valid_citations_once(tmp_path):
    class RepeatedCitationModel(AnalyticsEvaluationModel):
        def generate(self, parsed, evidence):
            output = super().generate(parsed, evidence)
            output.findings[0].evidence_ids.append(ANALYTICS_DECISION_ID)
            return output

    engine = create_database_engine(f"sqlite:///{tmp_path / 'repeated-citation.sqlite3'}")
    initialize_schema(engine)
    with session_factory(engine)() as session:
        seed_synthetic_provenance(session)
        session.get(MemoryDocument, ANALYTICS_DOCUMENT_ID).ingestion_status = "ready"
        session.commit()
        run = ReviewService(session, RepeatedCitationModel()).run(
            pr_id=ANALYTICS_CANDIDATE_PR_ID, memory_client=AnalyticsRecallClient()
        )
        result = serialize_review(session, run)
        assert result["status"] == "complete"
        assert result["findings"][0]["evidence_ids"] == [ANALYTICS_DECISION_ID]


def test_second_held_out_case_is_grounded_and_uncontaminated(tmp_path):
    parsed = parse_unified_diff(ANALYTICS_CANDIDATE_PR_DIFF)
    query = build_memory_query(parsed)
    assert "timestamp persistence" in query
    candidate_blob = f"{ANALYTICS_CANDIDATE_PR_DIFF} {query}".lower()
    for leaked_answer in (
        "utc",
        "toisostring",
        ANALYTICS_DECISION_ID.lower(),
        ANALYTICS_DOCUMENT_ID.lower(),
        ANALYTICS_PR_ID.lower(),
    ):
        assert leaked_answer not in candidate_blob

    database_url = f"sqlite:///{tmp_path / 'analytics-evaluation.sqlite3'}"
    engine = create_database_engine(database_url)
    initialize_schema(engine)
    client = AnalyticsRecallClient()
    with session_factory(engine)() as session:
        seed_synthetic_provenance(session)
        candidate = session.get(PullRequest, ANALYTICS_CANDIDATE_PR_ID)
        document = session.get(MemoryDocument, ANALYTICS_DOCUMENT_ID)
        assert candidate is not None
        assert candidate.repository_id == "repo-analytics-service"
        assert document is not None
        document.ingestion_status = "ready"
        session.commit()

        model = AnalyticsEvaluationModel()
        memory_run = ReviewService(session, model).run(
            pr_id=ANALYTICS_CANDIDATE_PR_ID, memory_client=client
        )
        baseline_run = ReviewService(session, model).run(
            pr_id=ANALYTICS_CANDIDATE_PR_ID, memory_client=None
        )
        memory = serialize_review(session, memory_run)
        baseline = serialize_review(session, baseline_run)
        session.add(
            ReviewJob(
                id="job-analytics-evaluation",
                pr_id=ANALYTICS_CANDIDATE_PR_ID,
                memory_enabled=True,
                kind="comparison",
                status="complete",
                stage="complete",
                review_run_id=memory_run.id,
                baseline_run_id=baseline_run.id,
            )
        )
        session.commit()

    assert len(client.calls) == 1
    assert client.calls[0]["bank_id"] == ANALYTICS_BANK_ID
    assert client.calls[0]["query"] == query
    assert memory["retrieval"]["validated_evidence"] == [
        {
            "fact_id": "fact-analytics-1",
            "document_id": ANALYTICS_DOCUMENT_ID,
            "decision_id": ANALYTICS_DECISION_ID,
            "source_pr_id": ANALYTICS_PR_ID,
            "source_pr_number": 11,
            "repository_id": "repo-analytics-service",
            "repository_slug": "analytics-service",
            "bank_id": ANALYTICS_BANK_ID,
            "chunk_id": "chunk-analytics-1",
        }
    ]
    assert baseline["retrieval"]["validated_evidence"] == []
    result = evaluate_comparison(memory, baseline)
    assert result["passed"] is True
    assert all(result["checks"].values())

    app = create_app(database_url=database_url, model_factory=AnalyticsEvaluationModel)
    route = {item.path: item.endpoint for item in app.routes if hasattr(item, "path")}
    cases = route["/api/evaluation-cases"]()
    analytics = next(item for item in cases if item["candidate_pr_id"] == ANALYTICS_CANDIDATE_PR_ID)
    assert analytics["repository_name"] == "Analytics Service (synthetic)"
    assert analytics["source_pr_id"] == ANALYTICS_PR_ID
    assert analytics["source_pr_number"] == 11
    assert analytics["decision_id"] == ANALYTICS_DECISION_ID
    assert analytics["latest_evaluation"]["job_id"] == "job-analytics-evaluation"
    assert analytics["latest_evaluation"]["passed"] is True
    assert analytics["latest_evaluation"]["passed_checks"] == 6
    assert analytics["latest_evaluation"]["total_checks"] == 6
    assert analytics["latest_evaluation"]["updated_at"].endswith("Z")


def test_billing_fixture_is_held_out_and_repository_isolated(tmp_path):
    parsed = parse_unified_diff(BILLING_CANDIDATE_PR_DIFF)
    query = build_memory_query(parsed)
    assert "invoice lookup" in query
    for answer in (BILLING_DECISION_ID, BILLING_DOCUMENT_ID, BILLING_PR_ID,
                   "scope invoice lookups to the requesting organization"):
        assert answer.lower() not in f"{BILLING_CANDIDATE_PR_DIFF} {query}".lower()

    url = f"sqlite:///{tmp_path / 'billing-fixture.sqlite3'}"
    engine = create_database_engine(url)
    initialize_schema(engine)
    with session_factory(engine)() as session:
        seed_synthetic_provenance(session)
        candidate = session.get(PullRequest, BILLING_CANDIDATE_PR_ID)
        document = session.get(MemoryDocument, BILLING_DOCUMENT_ID)
        assert candidate.repository_id == "repo-billing-service"
        assert document.bank_id == BILLING_BANK_ID
        assert document.ingestion_status == "pending"
        document.ingestion_status = "ready"  # Local test evidence only.
        session.commit()
        fact = SimpleNamespace(
            id="test-billing-fact", document_id=BILLING_DOCUMENT_ID, chunk_id=None,
            metadata={
                "repository_id": "repo-billing-service", "repository_slug": "billing-service",
                "decision_id": BILLING_DECISION_ID, "source_pr_id": BILLING_PR_ID,
                "authority": "reviewer_confirmed", "fixture_type": "synthetic",
            },
        )
        evidence = validate_recalled_fact(session, repository_slug="billing-service", fact=fact)
        assert evidence.decision_id == BILLING_DECISION_ID
        with pytest.raises(ProvenanceError, match="repository_mismatch"):
            validate_recalled_fact(session, repository_slug="analytics-service", fact=fact)

    app = create_app(database_url=url)
    route = next(item.endpoint for item in app.routes if getattr(item, "path", None) == "/api/evaluation-cases")
    case = next(item for item in route() if item["candidate_pr_id"] == BILLING_CANDIDATE_PR_ID)
    assert case["decision_id"] == BILLING_DECISION_ID
    assert case["latest_evaluation"] is None


def test_access_fixture_is_held_out_and_repository_isolated(tmp_path):
    query = build_memory_query(parse_unified_diff(ACCESS_CANDIDATE_PR_DIFF))
    assert "permission mutation" in query
    for answer in ("invalidate", "authorizationCache", "authorization cache", ACCESS_DECISION_ID, ACCESS_DOCUMENT_ID, ACCESS_PR_ID):
        assert answer.lower() not in f"{ACCESS_CANDIDATE_PR_DIFF} {query}".lower()
    url = f"sqlite:///{tmp_path / 'access-fixture.sqlite3'}"
    app = create_app(database_url=url)
    with session_factory(create_database_engine(url))() as session:
        candidate = session.get(PullRequest, ACCESS_CANDIDATE_PR_ID)
        document = session.get(MemoryDocument, ACCESS_DOCUMENT_ID)
        assert candidate.repository_id == "repo-access-service"
        assert document.bank_id == ACCESS_BANK_ID
        document.ingestion_status = "ready"
        session.commit()
        fact = SimpleNamespace(
            id="test-access-fact", document_id=ACCESS_DOCUMENT_ID, chunk_id=None,
            metadata={"repository_id": candidate.repository_id, "repository_slug": "access-service",
                      "decision_id": ACCESS_DECISION_ID, "source_pr_id": ACCESS_PR_ID,
                      "authority": "reviewer_confirmed", "fixture_type": "synthetic"},
        )
        assert validate_recalled_fact(session, repository_slug="access-service", fact=fact).decision_id == ACCESS_DECISION_ID
        with pytest.raises(ProvenanceError):
            validate_recalled_fact(session, repository_slug="notifications-service", fact=fact)
    catalog = next(route.endpoint for route in app.routes if getattr(route, "path", None) == "/api/evaluation-cases")
    case = next(item for item in catalog() if item["candidate_pr_id"] == ACCESS_CANDIDATE_PR_ID)
    assert case["source_pr_id"] == ACCESS_PR_ID
    assert case["decision_id"] == ACCESS_DECISION_ID
    assert case["latest_evaluation"] is None


def test_notifications_fixture_is_held_out_and_repository_isolated(tmp_path):
    parsed = parse_unified_diff(NOTIFICATIONS_CANDIDATE_PR_DIFF)
    query = build_memory_query(parsed)
    assert "event delivery" in query
    for answer in ("outbox", "transaction", NOTIFICATIONS_DECISION_ID, NOTIFICATIONS_DOCUMENT_ID, NOTIFICATIONS_PR_ID):
        assert answer.lower() not in f"{NOTIFICATIONS_CANDIDATE_PR_DIFF} {query}".lower()
    url = f"sqlite:///{tmp_path / 'notifications-fixture.sqlite3'}"
    app = create_app(database_url=url)
    with session_factory(create_database_engine(url))() as session:
        candidate = session.get(PullRequest, NOTIFICATIONS_CANDIDATE_PR_ID)
        document = session.get(MemoryDocument, NOTIFICATIONS_DOCUMENT_ID)
        assert candidate.repository_id == "repo-notifications-service"
        assert document.bank_id == NOTIFICATIONS_BANK_ID
        document.ingestion_status = "ready"
        session.commit()
        fact = SimpleNamespace(
            id="test-notifications-fact", document_id=NOTIFICATIONS_DOCUMENT_ID, chunk_id=None,
            metadata={"repository_id": candidate.repository_id, "repository_slug": "notifications-service",
                      "decision_id": NOTIFICATIONS_DECISION_ID, "source_pr_id": NOTIFICATIONS_PR_ID,
                      "authority": "reviewer_confirmed", "fixture_type": "synthetic"},
        )
        assert validate_recalled_fact(session, repository_slug="notifications-service", fact=fact).decision_id == NOTIFICATIONS_DECISION_ID
        with pytest.raises(ProvenanceError):
            validate_recalled_fact(session, repository_slug="warehouse-service", fact=fact)
    catalog = next(route.endpoint for route in app.routes if getattr(route, "path", None) == "/api/evaluation-cases")
    case = next(item for item in catalog() if item["candidate_pr_id"] == NOTIFICATIONS_CANDIDATE_PR_ID)
    assert case["source_pr_id"] == NOTIFICATIONS_PR_ID
    assert case["decision_id"] == NOTIFICATIONS_DECISION_ID
    assert case["latest_evaluation"] is None


def test_warehouse_fixture_is_held_out_and_repository_isolated(tmp_path):
    parsed = parse_unified_diff(WAREHOUSE_CANDIDATE_PR_DIFF)
    query = build_memory_query(parsed)
    assert "inventory reservation" in query
    for answer in (WAREHOUSE_DECISION_ID, WAREHOUSE_DOCUMENT_ID, WAREHOUSE_PR_ID,
                   "conditional atomic decrement", "updateMany", "decrement"):
        assert answer.lower() not in f"{WAREHOUSE_CANDIDATE_PR_DIFF} {query}".lower()

    url = f"sqlite:///{tmp_path / 'warehouse-fixture.sqlite3'}"
    engine = create_database_engine(url)
    initialize_schema(engine)
    with session_factory(engine)() as session:
        seed_synthetic_provenance(session)
        candidate = session.get(PullRequest, WAREHOUSE_CANDIDATE_PR_ID)
        document = session.get(MemoryDocument, WAREHOUSE_DOCUMENT_ID)
        assert candidate.repository_id == "repo-warehouse-service"
        assert document.bank_id == WAREHOUSE_BANK_ID
        assert document.ingestion_status == "pending"
        document.ingestion_status = "ready"  # Local test evidence only.
        session.commit()
        fact = SimpleNamespace(
            id="test-warehouse-fact", document_id=WAREHOUSE_DOCUMENT_ID, chunk_id=None,
            metadata={
                "repository_id": "repo-warehouse-service", "repository_slug": "warehouse-service",
                "decision_id": WAREHOUSE_DECISION_ID, "source_pr_id": WAREHOUSE_PR_ID,
                "authority": "reviewer_confirmed", "fixture_type": "synthetic",
            },
        )
        evidence = validate_recalled_fact(session, repository_slug="warehouse-service", fact=fact)
        assert evidence.decision_id == WAREHOUSE_DECISION_ID
        with pytest.raises(ProvenanceError, match="repository_mismatch"):
            validate_recalled_fact(session, repository_slug="billing-service", fact=fact)

    app = create_app(database_url=url)
    route = next(item.endpoint for item in app.routes if getattr(item, "path", None) == "/api/evaluation-cases")
    case = next(item for item in route() if item["candidate_pr_id"] == WAREHOUSE_CANDIDATE_PR_ID)
    assert case["decision_id"] == WAREHOUSE_DECISION_ID
    assert case["latest_evaluation"] is None


def test_review_cites_decisions_only_for_matching_file_scope(tmp_path):
    class ScopeTestModel:
        provider = "test"
        model_name = "scope-test"

        def generate(self, parsed, evidence):
            return ReviewModelOutput(findings=[
                CandidateFinding(
                    file_path=path, new_line=line, severity="warning",
                    category="team_convention", title="Check the recorded convention",
                    explanation="The change may conflict with the recorded convention.",
                    confidence="medium", evidence_ids=[ANALYTICS_DECISION_ID],
                )
                for path, line in (("src/events/session.ts", 4), ("src/other.ts", 1))
            ])

    engine = create_database_engine(f"sqlite:///{tmp_path / 'scope.sqlite3'}")
    initialize_schema(engine)
    with session_factory(engine)() as session:
        seed_synthetic_provenance(session)
        session.get(MemoryDocument, ANALYTICS_DOCUMENT_ID).ingestion_status = "ready"
        candidate = session.get(PullRequest, ANALYTICS_CANDIDATE_PR_ID)
        candidate.diff_text += "--- a/src/other.ts\n+++ b/src/other.ts\n@@ -0,0 +1 @@\n+changed();\n"
        session.commit()
        run = ReviewService(session, ScopeTestModel()).run(
            pr_id=ANALYTICS_CANDIDATE_PR_ID, memory_client=AnalyticsRecallClient()
        )
        result = serialize_review(session, run)
        assert [item["file_path"] for item in result["findings"]] == ["src/events/session.ts"], result
        assert result["validation"]["dropped"][0]["reason"] == "team_finding_unallowlisted_evidence"

        session.get(Decision, ANALYTICS_DECISION_ID).scope_json = '{"paths": []}'
        session.commit()
        run = ReviewService(session, ScopeTestModel()).run(
            pr_id=ANALYTICS_CANDIDATE_PR_ID, memory_client=AnalyticsRecallClient()
        )
        result = serialize_review(session, run)
        assert result["findings"] == []
        assert result["retrieval"]["validated_evidence"] == []
        assert result["retrieval"]["rejected_evidence"] == [
            {"fact_id": "fact-analytics-1", "reason": "decision_scope_mismatch"}
        ]


def test_policy_change_during_generation_rejects_stale_citation(tmp_path):
    engine = create_database_engine(f"sqlite:///{tmp_path / 'policy-race.sqlite3'}")
    initialize_schema(engine)
    sessions = session_factory(engine)
    with sessions() as session:
        seed_synthetic_provenance(session)
        session.get(MemoryDocument, ANALYTICS_DOCUMENT_ID).ingestion_status = "ready"
        session.commit()

    class ChangingPolicyModel(AnalyticsEvaluationModel):
        def generate(self, parsed, evidence):
            with sessions() as other:
                other.connection().exec_driver_sql("PRAGMA busy_timeout=0")
                other.get(Decision, ANALYTICS_DECISION_ID).status = "superseded"
                other.commit()
            return super().generate(parsed, evidence)

    with sessions() as session:
        run = ReviewService(session, ChangingPolicyModel()).run(
            pr_id=ANALYTICS_CANDIDATE_PR_ID, memory_client=AnalyticsRecallClient()
        )
        result = serialize_review(session, run)
        assert result["findings"] == []
        assert result["retrieval"]["validated_evidence"] == []
        assert result["retrieval"]["rejected_evidence"] == [
            {"fact_id": "fact-analytics-1", "reason": "decision_changed_during_review"}
        ]


def test_payments_fixture_is_held_out_and_repository_isolated(tmp_path):
    parsed = parse_unified_diff(PAYMENTS_CANDIDATE_PR_DIFF)
    query = build_memory_query(parsed)
    assert "payment capture" in query
    for answer in ("idempotencyKey", "gatewayKey", "idempotency key", PAYMENTS_DECISION_ID,
                   PAYMENTS_DOCUMENT_ID, PAYMENTS_PR_ID):
        assert answer.lower() not in f"{PAYMENTS_CANDIDATE_PR_DIFF} {query}".lower()
    url = f"sqlite:///{tmp_path / 'payments-fixture.sqlite3'}"
    app = create_app(database_url=url)
    with session_factory(create_database_engine(url))() as session:
        candidate = session.get(PullRequest, PAYMENTS_CANDIDATE_PR_ID)
        document = session.get(MemoryDocument, PAYMENTS_DOCUMENT_ID)
        assert candidate.repository_id == "repo-payments-service"
        assert document.bank_id == PAYMENTS_BANK_ID
        assert document.ingestion_status == "pending"
        document.ingestion_status = "ready"  # Local test evidence only.
        session.commit()
        fact = SimpleNamespace(
            id="test-payments-fact", document_id=PAYMENTS_DOCUMENT_ID, chunk_id=None,
            metadata={"repository_id": candidate.repository_id, "repository_slug": "payments-service",
                      "decision_id": PAYMENTS_DECISION_ID, "source_pr_id": PAYMENTS_PR_ID,
                      "authority": "reviewer_confirmed", "fixture_type": "synthetic"},
        )
        assert validate_recalled_fact(session, repository_slug="payments-service", fact=fact).decision_id == PAYMENTS_DECISION_ID
        with pytest.raises(ProvenanceError):
            validate_recalled_fact(session, repository_slug="access-service", fact=fact)
    catalog = next(route.endpoint for route in app.routes if getattr(route, "path", None) == "/api/evaluation-cases")
    case = next(item for item in catalog() if item["candidate_pr_id"] == PAYMENTS_CANDIDATE_PR_ID)
    assert case["source_pr_id"] == PAYMENTS_PR_ID
    assert case["decision_id"] == PAYMENTS_DECISION_ID
    assert case["latest_evaluation"] is None


def test_ledger_fixture_is_held_out_and_repository_isolated(tmp_path):
    parsed = parse_unified_diff(LEDGER_CANDIDATE_PR_DIFF)
    query = build_memory_query(parsed)
    assert "ledger posting" in query
    for answer in ("postBalancedTransfer", "balanced transfer", LEDGER_DECISION_ID,
                   LEDGER_DOCUMENT_ID, LEDGER_PR_ID):
        assert answer.lower() not in f"{LEDGER_CANDIDATE_PR_DIFF} {query}".lower()
    url = f"sqlite:///{tmp_path / 'ledger-fixture.sqlite3'}"
    app = create_app(database_url=url)
    with session_factory(create_database_engine(url))() as session:
        candidate = session.get(PullRequest, LEDGER_CANDIDATE_PR_ID)
        document = session.get(MemoryDocument, LEDGER_DOCUMENT_ID)
        assert candidate.repository_id == "repo-ledger-service"
        assert document.bank_id == LEDGER_BANK_ID
        assert document.ingestion_status == "pending"
        document.ingestion_status = "ready"  # Local test evidence only.
        session.commit()
        fact = SimpleNamespace(
            id="test-ledger-fact", document_id=LEDGER_DOCUMENT_ID, chunk_id=None,
            metadata={"repository_id": candidate.repository_id, "repository_slug": "ledger-service",
                      "decision_id": LEDGER_DECISION_ID, "source_pr_id": LEDGER_PR_ID,
                      "authority": "reviewer_confirmed", "fixture_type": "synthetic"},
        )
        assert validate_recalled_fact(session, repository_slug="ledger-service", fact=fact).decision_id == LEDGER_DECISION_ID
        with pytest.raises(ProvenanceError):
            validate_recalled_fact(session, repository_slug="payments-service", fact=fact)
    catalog = next(route.endpoint for route in app.routes if getattr(route, "path", None) == "/api/evaluation-cases")
    case = next(item for item in catalog() if item["candidate_pr_id"] == LEDGER_CANDIDATE_PR_ID)
    assert case["source_pr_id"] == LEDGER_PR_ID
    assert case["decision_id"] == LEDGER_DECISION_ID
    assert case["latest_evaluation"] is None


@pytest.mark.parametrize("change", ["source", "source_number", "document_status", "document_bank", "repository_bank"])
def test_provenance_change_during_generation_rejects_stale_citation(tmp_path, change):
    engine = create_database_engine(f"sqlite:///{tmp_path / 'provenance-race.sqlite3'}")
    initialize_schema(engine)
    sessions = session_factory(engine)
    with sessions() as session:
        seed_synthetic_provenance(session)
        session.get(MemoryDocument, ANALYTICS_DOCUMENT_ID).ingestion_status = "ready"
        session.commit()

    class ChangingSourceModel(AnalyticsEvaluationModel):
        def generate(self, parsed, evidence):
            with sessions() as other:
                other.connection().exec_driver_sql("PRAGMA busy_timeout=0")
                if change == "source":
                    other.get(Decision, ANALYTICS_DECISION_ID).source_pr_id = ANALYTICS_CANDIDATE_PR_ID
                elif change == "source_number":
                    other.get(PullRequest, ANALYTICS_PR_ID).number = 999
                elif change == "document_status":
                    other.get(MemoryDocument, ANALYTICS_DOCUMENT_ID).ingestion_status = "failed"
                elif change == "document_bank":
                    other.get(MemoryDocument, ANALYTICS_DOCUMENT_ID).bank_id = "foreign-bank"
                else:
                    repository = other.get(Repository, "repo-analytics-service")
                    repository.hindsight_bank_id = "changed-bank"
                other.commit()
            return super().generate(parsed, evidence)

    with sessions() as session:
        run = ReviewService(session, ChangingSourceModel()).run(
            pr_id=ANALYTICS_CANDIDATE_PR_ID, memory_client=AnalyticsRecallClient()
        )
        result = serialize_review(session, run)
        assert result["findings"] == []
        assert result["retrieval"]["validated_evidence"] == []
        assert result["retrieval"]["rejected_evidence"] == [
            {"fact_id": "fact-analytics-1", "reason": "decision_changed_during_review"}
        ]
