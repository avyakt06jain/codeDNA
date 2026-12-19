from __future__ import annotations

from contextlib import nullcontext
from pathlib import Path

import pytest
from fastapi import HTTPException
from sqlalchemy import select

from codedna_memory.api import create_app
from codedna_memory.constants import CANDIDATE_PR_ID
from codedna_memory.database import create_database_engine, initialize_schema, seed_synthetic_provenance, session_factory
from codedna_memory.diff_parser import DiffValidationError, parse_unified_diff
from codedna_memory.models import Decision, PullRequest, ReviewJob, ReviewRun
from codedna_memory.review_jobs import create_review_job
from codedna_memory.review_schemas import CandidateFinding, ReviewModelOutput, ReviewRequest
from codedna_memory.review_service import ReviewService, decision_applies_to_path, serialize_review, validate_candidate


class FakeModel:
    provider = "test"
    model_name = "deterministic-test-model"

    def generate(self, parsed, evidence):
        return ReviewModelOutput(
            findings=[
                CandidateFinding(
                    file_path="src/orders/update.ts",
                    new_line=16,
                    severity="warning",
                    category="general",
                    title="Review direct status mutation",
                    explanation="The added write changes persisted order state directly and merits review.",
                    suggested_change="Route the mutation through the appropriate domain service.",
                    confidence="medium",
                )
            ]
        )


@pytest.mark.parametrize("generation_fails", [False, True])
def test_model_cleanup_failure_does_not_override_sync_review(tmp_path, generation_fails, caplog):
    class ClosingModel(FakeModel):
        def generate(self, parsed, evidence):
            if generation_fails:
                raise ValueError("private provider error")
            return super().generate(parsed, evidence)

        def close(self):
            raise RuntimeError("private cleanup error")

    app = create_app(database_url=f"sqlite:///{tmp_path / 'cleanup.sqlite3'}", model_factory=ClosingModel)
    route = next(item.endpoint for item in app.routes if getattr(item, "path", None) == "/api/prs/{pr_id}/reviews")
    if generation_fails:
        with pytest.raises(HTTPException) as error:
            route(CANDIDATE_PR_ID, ReviewRequest(memory_enabled=False))
        assert (error.value.status_code, error.value.detail) == (503, "review_service_unavailable")
    else:
        assert route(CANDIDATE_PR_ID, ReviewRequest(memory_enabled=False)).status == "complete"
    assert "Review model cleanup failed" in caplog.text
    assert "private cleanup error" not in caplog.text


def candidate(**overrides):
    values = {
        "file_path": "src/orders/update.ts",
        "new_line": 19,
        "severity": "warning",
        "category": "team_convention",
        "title": "Use the approved transition workflow",
        "explanation": "The direct update conflicts with confirmed repository guidance.",
        "suggested_change": "Use the approved service method.",
        "confidence": "high",
        "evidence_ids": ["DEC-0042"],
    }
    values.update(overrides)
    return CandidateFinding(**values)


def parsed_candidate_diff():
    return parse_unified_diff(
        "--- a/src/orders/update.ts\n+++ b/src/orders/update.ts\n"
        "@@ -17,0 +18,3 @@\n+await prisma.order.update({\n"
        "+  data: { status: 'shipped' },\n+});\n"
    )


def test_diff_parser_maps_only_added_new_lines():
    parsed = parsed_candidate_diff()
    assert parsed.files == ("src/orders/update.ts",)
    assert [line.new_line for line in parsed.added_lines] == [18, 19, 20]
    assert parsed.allows("src/orders/update.ts", 19)
    assert not parsed.allows("src/orders/update.ts", 17)


@pytest.mark.parametrize("scope", ["invalid", "null", '{}', '{"paths": []}',
                                    '{"paths": ["src/orders/**", null]}'])
def test_decision_scope_rejects_missing_or_malformed_paths(scope):
    assert not decision_applies_to_path(Decision(scope_json=scope), "src/orders/update.ts")


def test_decision_scope_matches_only_its_path():
    decision = Decision(scope_json='{"paths": ["src/orders/**"]}')
    assert decision_applies_to_path(decision, "src/orders/update.ts")
    assert not decision_applies_to_path(decision, "src/events/update.ts")


def test_diff_parser_rejects_path_traversal():
    text = "--- a/../../secret\n+++ b/../../secret\n@@ -0,0 +1 @@\n+x\n"
    try:
        parse_unified_diff(text)
    except DiffValidationError as exc:
        assert str(exc) == "unsafe_diff_path"
    else:
        raise AssertionError("unsafe path was accepted")


@pytest.mark.parametrize("unsafe", ["a/../../secret", "a/C:/secret", "C:/secret", "a/~user/file", "a//absolute"])
@pytest.mark.parametrize("unsafe_side", ["source", "target"])
def test_diff_parser_validates_both_header_paths(unsafe, unsafe_side):
    source = unsafe if unsafe_side == "source" else "a/src/safe.ts"
    target = unsafe if unsafe_side == "target" else "b/src/safe.ts"
    diff = f"--- {source}\n+++ {target}\n@@ -1 +1 @@\n-old\n+new\n"
    with pytest.raises(DiffValidationError, match="^unsafe_diff_path$"):
        parse_unified_diff(diff)


def test_diff_parser_accepts_new_file_null_source():
    parsed = parse_unified_diff("--- /dev/null\n+++ b/src/new.ts\n@@ -0,0 +1 @@\n+new\n")
    assert parsed.files == ("src/new.ts",)


def test_finding_validation_rejects_invalid_line_and_fabricated_evidence():
    parsed = parsed_candidate_diff()
    assert validate_candidate(candidate(new_line=17), parsed=parsed, allowed_decision_ids={"DEC-0042"}) == "invalid_file_or_new_line"
    assert validate_candidate(candidate(evidence_ids=["DEC-FAKE"]), parsed=parsed, allowed_decision_ids={"DEC-0042"}) == "team_finding_unallowlisted_evidence"


def test_baseline_rejects_team_specific_finding():
    assert validate_candidate(candidate(), parsed=parsed_candidate_diff(), allowed_decision_ids=set()) == "team_finding_unallowlisted_evidence"


def test_baseline_review_persists_validated_finding(tmp_path: Path):
    engine = create_database_engine(f"sqlite:///{tmp_path / 'review.sqlite3'}")
    initialize_schema(engine)
    sessions = session_factory(engine)
    with sessions() as session:
        seed_synthetic_provenance(session)
        run = ReviewService(session, FakeModel()).run(pr_id=CANDIDATE_PR_ID, memory_client=None)
        payload = serialize_review(session, run)
    assert payload["mode"] == "baseline"
    assert payload["status"] == "complete"
    assert len(payload["findings"]) == 1
    assert payload["findings"][0]["new_line"] == 16
    timings = payload["retrieval"]["timings_ms"]
    assert timings["recall"] == 0
    assert timings["query"] == 0
    assert set(timings) == {"query", "recall", "validation", "generation"}
    assert payload["findings"][0]["evidence_ids"] == []


def test_review_does_not_block_job_updates_during_generation(tmp_path: Path):
    engine = create_database_engine(f"sqlite:///{tmp_path / 'concurrent-review.sqlite3'}")
    initialize_schema(engine)
    sessions = session_factory(engine)
    with sessions() as session:
        seed_synthetic_provenance(session)
        job_id = create_review_job(session, pr_id=CANDIDATE_PR_ID, memory_enabled=False).id

    class ConcurrentModel(FakeModel):
        def generate(self, parsed, evidence):
            with sessions() as other:
                other.connection().exec_driver_sql("PRAGMA busy_timeout=0")
                job = other.get(ReviewJob, job_id)
                job.stage = "reviewing_diff"
                other.commit()
            return super().generate(parsed, evidence)

    with sessions() as session:
        run = ReviewService(session, ConcurrentModel()).run(pr_id=CANDIDATE_PR_ID, memory_client=None)
        assert run.status == "complete"
        assert session.get(ReviewJob, job_id).stage == "reviewing_diff"


def test_http_contract_lists_fixture_and_runs_baseline(tmp_path: Path):
    app = create_app(
        database_url=f"sqlite:///{tmp_path / 'api.sqlite3'}",
        model_factory=FakeModel,
    )
    endpoint = {route.path: route.endpoint for route in app.routes if hasattr(route, "path")}
    repositories = endpoint["/api/repositories"]()
    acme = next(item for item in repositories if item["slug"] == "acme-commerce")
    prs = endpoint["/api/repositories/{repository_id}/prs"](acme["id"])
    assert any(item["id"] == CANDIDATE_PR_ID for item in prs)
    created = endpoint["/api/prs/{pr_id}/reviews"](
        CANDIDATE_PR_ID, ReviewRequest(memory_enabled=False)
    )
    result = endpoint["/api/reviews/{run_id}"](created.run_id)
    assert result["findings"][0]["file_path"] == "src/orders/update.ts"


@pytest.mark.parametrize("failure_at", ["construction", "generation"])
@pytest.mark.parametrize("error_type", [ValueError, RuntimeError, OSError])
def test_sync_review_does_not_expose_provider_errors(tmp_path: Path, failure_at, error_type, caplog):
    class FailingModel(FakeModel):
        def generate(self, parsed, evidence):
            raise error_type("private provider credential")

    url = f"sqlite:///{tmp_path / 'provider-error.sqlite3'}"
    def factory():
        if failure_at == "construction":
            raise error_type("private provider credential")
        return FailingModel()

    app = create_app(database_url=url, model_factory=factory)
    route = next(item.endpoint for item in app.routes if getattr(item, "path", None) == "/api/prs/{pr_id}/reviews")
    with pytest.raises(HTTPException) as error:
        route(CANDIDATE_PR_ID, ReviewRequest(memory_enabled=False))
    assert (error.value.status_code, error.value.detail) == (503, "review_service_unavailable")
    assert "private provider credential" not in caplog.text
    with session_factory(create_database_engine(url))() as session:
        assert session.scalars(select(ReviewRun)).all() == []


def test_sync_review_redacts_unexpected_recall_errors(tmp_path: Path, caplog):
    class FailingMemory:
        def recall(self, **kwargs):
            raise OSError("private recall transport details")

    url = f"sqlite:///{tmp_path / 'recall-error.sqlite3'}"
    app = create_app(
        database_url=url, model_factory=FakeModel,
        memory_client_factory=lambda: nullcontext(FailingMemory()),
    )
    route = next(item.endpoint for item in app.routes if getattr(item, "path", None) == "/api/prs/{pr_id}/reviews")
    with pytest.raises(HTTPException) as error:
        route(CANDIDATE_PR_ID, ReviewRequest(memory_enabled=True))
    assert (error.value.status_code, error.value.detail) == (503, "review_service_unavailable")
    assert "private recall transport details" not in caplog.text
    with session_factory(create_database_engine(url))() as session:
        assert session.scalars(select(ReviewRun)).all() == []


@pytest.mark.parametrize("missing_factory", [False, True])
def test_memory_review_cannot_fall_back_to_baseline(tmp_path: Path, missing_factory):
    def unavailable():
        raise ValueError("hindsight_unavailable")

    url = f"sqlite:///{tmp_path / 'missing-client.sqlite3'}"
    app = create_app(
        database_url=url, model_factory=FakeModel,
        memory_client_factory=unavailable if missing_factory else lambda: nullcontext(None),
    )
    route = next(
        item.endpoint for item in app.routes
        if getattr(item, "path", None) == "/api/prs/{pr_id}/reviews"
    )
    with pytest.raises(HTTPException) as error:
        route(CANDIDATE_PR_ID, ReviewRequest(memory_enabled=True))
    assert error.value.status_code == 503
    assert error.value.detail == "hindsight_unavailable"
    with session_factory(create_database_engine(url))() as session:
        assert session.scalars(select(ReviewRun)).all() == []
