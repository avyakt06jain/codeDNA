from types import SimpleNamespace

import pytest
from fastapi import HTTPException
from httpx import ReadTimeout
from sqlalchemy import select

from codedna_memory.api import create_app
from codedna_memory.constants import CANDIDATE_PR_ID
from codedna_memory.database import create_database_engine, initialize_schema, seed_synthetic_provenance, session_factory
from codedna_memory.diff_parser import parse_unified_diff
from codedna_memory.models import ReviewJob, ReviewRun
from codedna_memory.review_jobs import create_review_job, execute_review_job
from codedna_memory.review_model import GeminiReviewModel, REVIEW_HTTP_TIMEOUT_MS, ReviewModelResponseError, ReviewModelTimeoutError
from codedna_memory.review_schemas import ReviewRequest


def model_with_response(parsed=None, text=None):
    model = GeminiReviewModel.__new__(GeminiReviewModel)
    model.model_name = "test-model"
    model._client = SimpleNamespace(
        models=SimpleNamespace(generate_content=lambda **_kwargs: SimpleNamespace(parsed=parsed, text=text)),
        close=lambda: None,
    )
    return model


def diff():
    return parse_unified_diff("--- a/src/test.ts\n+++ b/src/test.ts\n@@ -0,0 +1 @@\n+changed();\n")


def test_client_bounds_requests_and_disables_sdk_retries(monkeypatch):
    captured = {}

    def client(**kwargs):
        captured.update(kwargs)
        return SimpleNamespace(close=lambda: None)

    monkeypatch.setattr("codedna_memory.review_model.genai.Client", client)
    model = GeminiReviewModel(api_key="test-only", model_name="test-model")
    options = captured["http_options"]
    assert options.timeout == REVIEW_HTTP_TIMEOUT_MS
    assert options.retry_options.attempts == 1
    model.close()


def test_provider_timeout_is_safe_and_marks_job_failed(tmp_path):
    def timed_out_model():
        model = model_with_response()

        def fail(**_kwargs):
            raise ReadTimeout("private request details")

        model._client.models.generate_content = fail
        return model

    with pytest.raises(ReviewModelTimeoutError, match="^review_model_timeout$"):
        timed_out_model().generate(diff(), [])
    url = f"sqlite:///{tmp_path / 'timeout.sqlite3'}"
    engine = create_database_engine(url)
    initialize_schema(engine)
    sessions = session_factory(engine)
    with sessions() as session:
        seed_synthetic_provenance(session)
        job_id = create_review_job(session, pr_id=CANDIDATE_PR_ID, memory_enabled=False).id
    execute_review_job(sessions, job_id=job_id, model_factory=timed_out_model, memory_client_factory=None)
    with sessions() as session:
        assert session.get(ReviewJob, job_id).error_code == "review_model_timeout"
        assert session.scalars(select(ReviewRun)).all() == []
    app = create_app(database_url=url, model_factory=timed_out_model)
    route = next(item.endpoint for item in app.routes if getattr(item, "path", None) == "/api/prs/{pr_id}/reviews")
    with pytest.raises(HTTPException) as error:
        route(CANDIDATE_PR_ID, ReviewRequest(memory_enabled=False))
    assert (error.value.status_code, error.value.detail) == (503, "review_model_timeout")


@pytest.mark.parametrize("parsed,text", [(None, None), (None, "  "), (None, "{}"), (None, "null"), ({}, None)])
def test_missing_structured_review_is_an_error(parsed, text):
    with pytest.raises(ReviewModelResponseError, match="^review_model_invalid_response$"):
        model_with_response(parsed, text).generate(diff(), [])


@pytest.mark.parametrize("parsed,text", [({"findings": []}, None), (None, '{"findings": []}')])
def test_explicit_empty_findings_are_valid(parsed, text):
    assert model_with_response(parsed, text).generate(diff(), []).findings == []


def test_missing_provider_response_is_an_error():
    model = model_with_response()
    model._client.models.generate_content = lambda **_kwargs: None
    with pytest.raises(ReviewModelResponseError, match="^review_model_invalid_response$"):
        model.generate(diff(), [])


def test_invalid_provider_response_fails_job_and_sync_request(tmp_path):
    url = f"sqlite:///{tmp_path / 'invalid-model.sqlite3'}"
    engine = create_database_engine(url)
    initialize_schema(engine)
    sessions = session_factory(engine)
    with sessions() as session:
        seed_synthetic_provenance(session)
        job_id = create_review_job(session, pr_id=CANDIDATE_PR_ID, memory_enabled=False).id
    execute_review_job(sessions, job_id=job_id, model_factory=model_with_response, memory_client_factory=None)
    with sessions() as session:
        job = session.get(ReviewJob, job_id)
        assert (job.status, job.error_code) == ("failed", "review_model_invalid_response")
        assert session.scalars(select(ReviewRun)).all() == []
    app = create_app(database_url=url, model_factory=model_with_response)
    route = next(item.endpoint for item in app.routes if getattr(item, "path", None) == "/api/prs/{pr_id}/reviews")
    with pytest.raises(HTTPException) as error:
        route(CANDIDATE_PR_ID, ReviewRequest(memory_enabled=False))
    assert (error.value.status_code, error.value.detail) == (503, "review_model_invalid_response")
