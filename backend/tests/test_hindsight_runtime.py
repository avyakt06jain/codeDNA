import sys
from concurrent.futures import ThreadPoolExecutor
from contextlib import nullcontext
from threading import Barrier, Event, Lock, get_ident
from types import SimpleNamespace

import pytest

from codedna_memory.constants import LEDGER_DOCUMENT_ID, ACCESS_DOCUMENT_ID, ANALYTICS_DOCUMENT_ID, BILLING_DOCUMENT_ID, DOCUMENT_ID, WAREHOUSE_DOCUMENT_ID, NOTIFICATIONS_DOCUMENT_ID, PAYMENTS_DOCUMENT_ID
from codedna_memory.database import create_database_engine, initialize_schema, seed_synthetic_provenance, session_factory
from codedna_memory.hindsight_runtime import SharedHindsightRuntime, boot_hindsight_server, retain_outstanding_documents, shared_memory_client
from codedna_memory.hindsight_service import HindsightMemoryService
from codedna_memory.models import MemoryDocument


def test_boot_stops_started_server_when_client_construction_fails(monkeypatch):
    monkeypatch.setenv("CODEDNA_HINDSIGHT_AUTOSTART", "1")
    monkeypatch.setenv("HINDSIGHT_API_LLM_API_KEY", "test-only")
    stopped = []
    server = SimpleNamespace(url="http://test", stop=lambda **kwargs: stopped.append(kwargs))

    class Server:
        def __init__(self, **kwargs):
            pass

        def start(self, **kwargs):
            return server

    def failing_client(**kwargs):
        raise RuntimeError("test client initialization failure")

    monkeypatch.setitem(sys.modules, "hindsight", SimpleNamespace(HindsightServer=Server))
    monkeypatch.setitem(sys.modules, "hindsight_client", SimpleNamespace(Hindsight=failing_client))
    with pytest.raises(RuntimeError, match="test client initialization failure"):
        boot_hindsight_server()
    assert stopped == [{"timeout": 60}]


def test_startup_retains_pending_without_repeating_failed_or_interrupted_requests(tmp_path):
    engine = create_database_engine(f"sqlite:///{tmp_path / 'retention.sqlite3'}")
    initialize_schema(engine)
    with session_factory(engine)() as session:
        seed_synthetic_provenance(session)
        session.get(MemoryDocument, DOCUMENT_ID).ingestion_status = "processing"
        session.get(MemoryDocument, ANALYTICS_DOCUMENT_ID).ingestion_status = "pending"
        session.get(MemoryDocument, BILLING_DOCUMENT_ID).ingestion_status = "failed"
        session.get(MemoryDocument, WAREHOUSE_DOCUMENT_ID).ingestion_status = "ready"
        session.get(MemoryDocument, NOTIFICATIONS_DOCUMENT_ID).ingestion_status = "ready"
        session.get(MemoryDocument, ACCESS_DOCUMENT_ID).ingestion_status = "ready"
        session.get(MemoryDocument, PAYMENTS_DOCUMENT_ID).ingestion_status = "ready"
        session.get(MemoryDocument, LEDGER_DOCUMENT_ID).ingestion_status = "ready"
        session.commit()

        class Client:
            calls = []

            def retain(self, **kwargs):
                self.calls.append(kwargs["document_id"])
                if kwargs["document_id"] == BILLING_DOCUMENT_ID:
                    raise RuntimeError("private provider error")
                return object()

        client = Client()
        retain_outstanding_documents(session, client)
        assert client.calls == [ANALYTICS_DOCUMENT_ID]
        interrupted = session.get(MemoryDocument, DOCUMENT_ID)
        assert interrupted.ingestion_status == "failed"
        assert interrupted.last_error == "hindsight_retention_interrupted"
        assert session.get(MemoryDocument, ANALYTICS_DOCUMENT_ID).ingestion_status == "ready"
        assert session.get(MemoryDocument, BILLING_DOCUMENT_ID).ingestion_status == "failed"
        retain_outstanding_documents(session, client)
        assert client.calls == [ANALYTICS_DOCUMENT_ID]


def test_startup_continues_after_a_failed_database_transaction(tmp_path, monkeypatch):
    engine = create_database_engine(f"sqlite:///{tmp_path / 'rollback.sqlite3'}")
    initialize_schema(engine)
    with session_factory(engine)() as session:
        seed_synthetic_provenance(session)
        original = HindsightMemoryService.retain_decision
        calls = []

        def fail_first(service, repository_slug, decision_id):
            calls.append(decision_id)
            if len(calls) == 1:
                session.add(MemoryDocument(
                    document_id="invalid-document", repository_id="missing-repository",
                    decision_id=decision_id, bank_id="test-bank", ingestion_status="pending",
                ))
                session.flush()
            return original(service, repository_slug, decision_id)

        monkeypatch.setattr(HindsightMemoryService, "retain_decision", fail_first)
        client = type("Client", (), {"retain": lambda self, **kwargs: object()})()
        retain_outstanding_documents(session, client)
        assert len(calls) == 8
        assert session.get(MemoryDocument, "invalid-document") is None
        failed = session.get(MemoryDocument, DOCUMENT_ID)
        assert failed.ingestion_status == "failed"
        assert failed.last_error == "hindsight_retention_failed"
        assert len(session.query(MemoryDocument).filter_by(ingestion_status="ready").all()) == 7
        retain_outstanding_documents(session, client)
        assert len(calls) == 8


def test_startup_marks_invalid_pending_provenance_failed_without_retaining(tmp_path):
    engine = create_database_engine(f"sqlite:///{tmp_path / 'invalid-provenance.sqlite3'}")
    initialize_schema(engine)
    with session_factory(engine)() as session:
        seed_synthetic_provenance(session)
        document = session.get(MemoryDocument, DOCUMENT_ID)
        document.bank_id = "wrong-bank"
        session.commit()
        calls = []
        client = SimpleNamespace(retain=lambda **kwargs: calls.append(kwargs["document_id"]))

        retain_outstanding_documents(session, client)
        session.refresh(document)
        assert document.ingestion_status == "failed"
        assert document.last_error == "hindsight_retention_invalid_provenance"
        assert DOCUMENT_ID not in calls
        assert len(calls) == 7
        retain_outstanding_documents(session, client)
        assert len(calls) == 7


def test_health_counts_failed_memory_documents(tmp_path):
    from codedna_memory.api import create_app

    url = f"sqlite:///{tmp_path / 'health-documents.sqlite3'}"
    app = create_app(database_url=url)
    with session_factory(create_database_engine(url))() as session:
        document = session.get(MemoryDocument, DOCUMENT_ID)
        document.ingestion_status = "failed"
        session.commit()
    health = next(route.endpoint for route in app.routes if getattr(route, "path", None) == "/api/health")
    assert health()["failed_memory_documents"] == 1


def test_unavailable_runtime_reports_safe_reasons(monkeypatch):
    runtime = SharedHindsightRuntime()
    monkeypatch.setenv("CODEDNA_HINDSIGHT_AUTOSTART", "0")
    runtime.begin(None)
    assert runtime.status == "unavailable" and runtime.unavailable_reason == "autostart_disabled"
    monkeypatch.setenv("CODEDNA_HINDSIGHT_AUTOSTART", "1")
    monkeypatch.delenv("HINDSIGHT_API_LLM_API_KEY", raising=False)
    runtime.begin(None)
    assert runtime.unavailable_reason == "unconfigured"
    monkeypatch.setenv("HINDSIGHT_API_LLM_API_KEY", "test-only")

    def fail_boot():
        raise RuntimeError("private provider details")

    monkeypatch.setattr("codedna_memory.hindsight_runtime.boot_hindsight_server", fail_boot)
    runtime.begin(None)
    runtime._thread.join(timeout=10)
    assert runtime.status == "unavailable" and runtime.unavailable_reason == "startup_failed"
    runtime.shutdown()


def test_request_clients_can_overlap_and_close_on_their_own_threads(monkeypatch):
    runtime = SharedHindsightRuntime()
    runtime.status = "ready"
    runtime.base_url = "http://127.0.0.1:63071"
    runtime._client = object()
    monkeypatch.setattr("codedna_memory.hindsight_runtime.get_runtime", lambda: runtime)

    class Client:
        def __init__(self, **_kwargs):
            self.owner = get_ident()
            self.closed = False

        def close(self):
            assert self.owner == get_ident()
            self.closed = True

    monkeypatch.setattr("hindsight_client.Hindsight", Client)
    overlap = Barrier(2, timeout=5)

    def request():
        with shared_memory_client() as client:
            overlap.wait()
        return client

    with ThreadPoolExecutor(max_workers=2) as workers:
        clients = list(workers.map(lambda _: request(), range(2)))
    assert clients[0] is not clients[1]
    assert all(client.closed for client in clients)


def test_shutdown_during_boot_cannot_publish_or_stop_a_newer_runtime(monkeypatch):
    monkeypatch.setenv("CODEDNA_HINDSIGHT_AUTOSTART", "1")
    monkeypatch.setenv("HINDSIGHT_API_LLM_API_KEY", "test-only")
    monkeypatch.delenv("CODEDNA_DEMO_SCENE", raising=False)
    entered, release = Event(), Event()
    lock = Lock()
    resources = []

    class Server:
        def __init__(self, url):
            self.url, self.stopped = url, False

        def stop(self, timeout):
            self.stopped = True

    class Client:
        def __init__(self):
            self.closed = False

        def close(self):
            self.closed = True

    def boot():
        with lock:
            index = len(resources)
            pair = (Server(f"http://test-{index}"), Client())
            resources.append(pair)
        if index == 0:
            entered.set()
            assert release.wait(10)
        return pair

    monkeypatch.setattr("codedna_memory.hindsight_runtime.boot_hindsight_server", boot)
    monkeypatch.setattr("codedna_memory.hindsight_runtime.retain_outstanding_documents", lambda *_: None)
    runtime = SharedHindsightRuntime()
    sessions = lambda: nullcontext(None)
    runtime.begin(sessions)
    first_thread = runtime._thread
    assert entered.wait(10)
    runtime.shutdown()
    runtime.begin(sessions)
    assert runtime.wait_for_client(timeout=10) is resources[1][1]
    release.set()
    first_thread.join(timeout=10)
    assert not first_thread.is_alive()
    assert resources[0][0].stopped and resources[0][1].closed
    assert not resources[1][0].stopped and not resources[1][1].closed
    assert runtime.status == "ready" and runtime.base_url == "http://test-1"
    runtime.shutdown()


def test_evolved_startup_does_not_retain_failed_document(tmp_path, monkeypatch):
    from codedna_memory.constants import SUPERSEDING_DOCUMENT_ID
    from codedna_memory.policy_service import prepare_evolved_demo

    engine = create_database_engine(f"sqlite:///{tmp_path / 'evolved-retry.sqlite3'}")
    initialize_schema(engine)
    sessions = session_factory(engine)
    with sessions() as session:
        seed_synthetic_provenance(session)
        prepare_evolved_demo(session)
        for document in session.query(MemoryDocument).all():
            document.ingestion_status = "ready"
        session.get(MemoryDocument, SUPERSEDING_DOCUMENT_ID).ingestion_status = "failed"
        session.commit()

    calls = []
    client = SimpleNamespace(retain=lambda **kwargs: calls.append(kwargs["document_id"]))
    server = SimpleNamespace(url="http://localhost:1234", stop=lambda **kwargs: None)
    monkeypatch.setenv("CODEDNA_DEMO_SCENE", "evolved")
    monkeypatch.setattr("codedna_memory.hindsight_runtime.boot_hindsight_server", lambda: (server, client))
    runtime = SharedHindsightRuntime()
    runtime._boot(sessions, runtime._generation)
    assert runtime.status == "ready"
    assert calls == []
    with sessions() as session:
        assert session.get(MemoryDocument, SUPERSEDING_DOCUMENT_ID).ingestion_status == "failed"
    runtime.shutdown()
    engine.dispose()
