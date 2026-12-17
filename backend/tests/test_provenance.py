from __future__ import annotations

from types import SimpleNamespace

import pytest

from codedna_memory.constants import ACME_REPOSITORY_SLUG, ANALYTICS_BANK_ID, ANALYTICS_PR_ID, DOCUMENT_ID
from codedna_memory.database import (
    create_database_engine,
    initialize_schema,
    seed_synthetic_provenance,
    session_factory,
)
from codedna_memory.models import Decision, MemoryDocument
from codedna_memory.hindsight_service import HindsightMemoryService, MemoryRetentionError
from codedna_memory.provenance import ProvenanceError, validate_recalled_fact


@pytest.fixture()
def seeded_session():
    engine = create_database_engine("sqlite+pysqlite:///:memory:")
    initialize_schema(engine)
    sessions = session_factory(engine)
    with sessions() as session:
        seed_synthetic_provenance(session)
        document = session.get(MemoryDocument, DOCUMENT_ID)
        assert document is not None
        document.ingestion_status = "ready"
        session.commit()
        yield session


def fact(**overrides):
    values = {
        "id": "fact-1",
        "document_id": DOCUMENT_ID,
        "chunk_id": "chunk-1",
        "metadata": {
            "repository_id": "repo-acme-commerce",
            "repository_slug": "acme-commerce",
            "decision_id": "DEC-0042",
            "source_pr_id": "pr-acme-42",
            "authority": "reviewer_confirmed",
            "fixture_type": "synthetic",
        },
    }
    values.update(overrides)
    return SimpleNamespace(**values)


def test_valid_source_resolves(seeded_session):
    evidence = validate_recalled_fact(
        seeded_session,
        repository_slug=ACME_REPOSITORY_SLUG,
        fact=fact(),
    )
    assert evidence.decision_id == "DEC-0042"
    assert evidence.source_pr_id == "pr-acme-42"
    assert evidence.source_pr_number == 42


def test_recall_keeps_first_valid_fact_per_decision(seeded_session):
    class Client:
        def recall(self, **kwargs):
            return SimpleNamespace(
                results=[
                    fact(id="invalid", metadata={}),
                    fact(id="first-valid"),
                    fact(id="duplicate", chunk_id="chunk-2"),
                ],
                chunks={"chunk-1": "first", "chunk-2": "second"},
            )

    result = HindsightMemoryService(seeded_session, Client()).recall_validated(
        ACME_REPOSITORY_SLUG, "order guidance"
    )
    assert [item["fact_id"] for item in result["validated_evidence"]] == ["first-valid"]
    assert result["rejected_evidence"] == [
        {"fact_id": "invalid", "reason": "metadata_mismatch:repository_id"},
        {"fact_id": "duplicate", "reason": "duplicate_decision"},
    ]
    assert len(result["raw_results"]) == 3
    assert result["duplicate_document_results"] == 2


@pytest.mark.parametrize("mismatch", ["source", "bank"])
def test_retention_rejects_cross_repository_provenance(seeded_session, mismatch):
    document = seeded_session.get(MemoryDocument, DOCUMENT_ID)
    decision = seeded_session.get(Decision, "DEC-0042")
    if mismatch == "source":
        decision.source_pr_id = ANALYTICS_PR_ID
    else:
        document.bank_id = ANALYTICS_BANK_ID
    seeded_session.commit()

    class Client:
        calls = 0

        def retain(self, **kwargs):
            self.calls += 1

    client = Client()
    with pytest.raises(ValueError, match="^demo_provenance_repository_mismatch$"):
        HindsightMemoryService(seeded_session, client).retain_decision(ACME_REPOSITORY_SLUG, decision.id)
    assert client.calls == 0
    assert document.ingestion_status == "ready"


@pytest.mark.parametrize(
    ("authority", "status"),
    [("proposed", "proposed"), ("proposed", "active"), ("reviewer_confirmed", "revoked")],
)
def test_retention_rejects_non_authoritative_decisions(seeded_session, authority, status):
    decision = seeded_session.get(Decision, "DEC-0042")
    decision.authority = authority
    decision.status = status
    seeded_session.commit()

    class Client:
        calls = 0

        def retain(self, **kwargs):
            self.calls += 1

    client = Client()
    with pytest.raises(ValueError, match="^demo_provenance_not_authoritative$"):
        HindsightMemoryService(seeded_session, client).retain_decision(ACME_REPOSITORY_SLUG, decision.id)
    assert client.calls == 0
    assert seeded_session.get(MemoryDocument, DOCUMENT_ID).ingestion_status == "ready"


def test_retention_allows_confirmed_historical_decision(seeded_session):
    seeded_session.get(Decision, "DEC-0042").status = "superseded"
    seeded_session.commit()

    class Client:
        calls = []

        def retain(self, **kwargs):
            self.calls.append(kwargs)

    client = Client()
    HindsightMemoryService(seeded_session, client).retain_decision(ACME_REPOSITORY_SLUG, "DEC-0042")
    assert len(client.calls) == 1
    assert seeded_session.get(MemoryDocument, DOCUMENT_ID).ingestion_status == "ready"


@pytest.mark.parametrize("error", [ValueError("private credential"), RuntimeError("private credential")])
def test_retention_failure_persists_only_safe_code(seeded_session, error):
    class FailingClient:
        def retain(self, **kwargs):
            raise error

    service = HindsightMemoryService(seeded_session, FailingClient())
    with pytest.raises(MemoryRetentionError, match="^hindsight_retain_failed$"):
        service.retain_decision(ACME_REPOSITORY_SLUG, "DEC-0042")
    document = seeded_session.get(MemoryDocument, DOCUMENT_ID)
    assert document.ingestion_status == "failed"
    assert document.last_error == "hindsight_retain_failed"


def test_missing_memory_document_is_rejected(seeded_session):
    with pytest.raises(ProvenanceError, match="memory_document_not_found"):
        validate_recalled_fact(
            seeded_session,
            repository_slug=ACME_REPOSITORY_SLUG,
            fact=fact(document_id="unknown-document"),
        )


def test_repository_mismatch_is_rejected(seeded_session):
    with pytest.raises(ProvenanceError, match="repository_mismatch"):
        validate_recalled_fact(
            seeded_session,
            repository_slug="analytics-service",
            fact=fact(),
        )


def test_inactive_decision_is_rejected(seeded_session):
    decision = seeded_session.get(Decision, "DEC-0042")
    assert decision is not None
    decision.status = "superseded"
    seeded_session.commit()
    with pytest.raises(ProvenanceError, match="decision_not_authoritative"):
        validate_recalled_fact(
            seeded_session,
            repository_slug=ACME_REPOSITORY_SLUG,
            fact=fact(),
        )


def test_metadata_mismatch_is_rejected(seeded_session):
    changed = fact()
    changed.metadata = {**changed.metadata, "decision_id": "DEC-FABRICATED"}
    with pytest.raises(ProvenanceError, match="metadata_mismatch:decision_id"):
        validate_recalled_fact(
            seeded_session,
            repository_slug=ACME_REPOSITORY_SLUG,
            fact=changed,
        )


def test_missing_source_pr_is_rejected(seeded_session):
    seeded_session.commit()
    # Deliberately corrupt the source reference through a raw connection to prove
    # that validation fails closed even if application storage is inconsistent.
    raw_connection = seeded_session.get_bind().raw_connection()
    try:
        raw_connection.execute("PRAGMA foreign_keys=OFF")
        raw_connection.execute(
            "UPDATE decisions SET source_pr_id = 'pr-missing' WHERE id = 'DEC-0042'"
        )
        raw_connection.commit()
        raw_connection.execute("PRAGMA foreign_keys=ON")
    finally:
        raw_connection.close()
    seeded_session.expire_all()

    with pytest.raises(ProvenanceError, match="source_pr_not_found"):
        validate_recalled_fact(
            seeded_session,
            repository_slug=ACME_REPOSITORY_SLUG,
            fact=fact(),
        )

