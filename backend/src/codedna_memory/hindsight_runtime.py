from __future__ import annotations

import logging
import os
import threading
from contextlib import contextmanager
from typing import Any, Iterator

from sqlalchemy import select, update
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session, sessionmaker

from .hindsight_service import HindsightMemoryService
from .models import MemoryDocument, Repository
from .policy_service import prepare_evolved_demo

logger = logging.getLogger(__name__)


def autostart_enabled() -> bool:
    return os.getenv("CODEDNA_HINDSIGHT_AUTOSTART", "1") != "0"


def boot_hindsight_server() -> tuple[Any, Any]:
    if not autostart_enabled():
        raise RuntimeError("hindsight_autostart_disabled")
    from hindsight import HindsightServer
    from hindsight_client import Hindsight

    key = os.getenv("HINDSIGHT_API_LLM_API_KEY")
    if not key:
        raise RuntimeError("hindsight_unconfigured")
    provider = os.getenv("HINDSIGHT_API_LLM_PROVIDER", "gemini")
    model = os.getenv(
        "HINDSIGHT_API_LLM_MODEL",
        os.getenv("CODEDNA_REVIEW_MODEL", "gemini-3.1-flash-lite"),
    )
    server = HindsightServer(
        db_url=os.getenv("HINDSIGHT_API_DATABASE_URL", "pg0"),
        llm_provider=provider,
        llm_api_key=key,
        llm_model=model,
        log_level="warning",
    ).start(timeout=180)
    try:
        client = Hindsight(base_url=server.url, timeout=60)
    except BaseException:
        # Ownership transfers to the caller only after both resources exist.
        close_runtime_resources(None, server)
        raise
    return server, client


def retain_outstanding_documents(session: Session, client: Any) -> None:
    # A prior process may have submitted a processing document already. Leave
    # retries to the explicit Team DNA action instead of repeating provider work.
    interrupted = session.scalars(
        select(MemoryDocument).where(MemoryDocument.ingestion_status == "processing")
    ).all()
    for document in interrupted:
        document.ingestion_status = "failed"
        document.last_error = "hindsight_retention_interrupted"
    session.commit()

    documents = session.execute(
        select(MemoryDocument.document_id, MemoryDocument.repository_id, MemoryDocument.decision_id)
        .where(MemoryDocument.ingestion_status == "pending")
    ).all()
    for document_id, repository_id, decision_id in documents:
        try:
            repository = session.get(Repository, repository_id)
            if repository is None:
                raise ValueError("repository_not_found")
            HindsightMemoryService(session, client).retain_decision(
                repository.slug, decision_id
            )
        except Exception as exc:
            # A failure before retention claims the document must remain visible.
            # Preserve any state already written by retention or another caller.
            session.rollback()
            try:
                session.execute(
                    update(MemoryDocument)
                    .where(MemoryDocument.document_id == document_id, MemoryDocument.ingestion_status == "pending")
                    .values(
                        ingestion_status="failed",
                        last_error="hindsight_retention_invalid_provenance" if isinstance(exc, ValueError)
                        else "hindsight_retention_failed",
                    )
                )
                session.commit()
            except SQLAlchemyError:
                session.rollback()
                logger.warning("Could not record startup retention failure")
            continue


def close_runtime_resources(client: Any | None, server: Any | None) -> None:
    close = getattr(client, "close", None)
    if callable(close):
        try:
            close()
        except Exception:
            pass
    stop = getattr(server, "stop", None)
    if callable(stop):
        try:
            stop(timeout=60)
        except Exception:
            pass


class SharedHindsightRuntime:
    def __init__(self) -> None:
        self.status = "unavailable"
        self.unavailable_reason: str | None = None
        self.base_url: str | None = None
        self._client: Any | None = None
        self._server: Any | None = None
        self._thread: threading.Thread | None = None
        self._ready = threading.Event()
        self._state = threading.Lock()
        self._generation = 0

    def begin(self, sessions: sessionmaker[Session]) -> None:
        with self._state:
            if not autostart_enabled():
                if self._client is None:
                    self.status = "unavailable"
                    self.unavailable_reason = "autostart_disabled"
                return
            if self.status in {"starting", "ready"}:
                return
            if not os.getenv("HINDSIGHT_API_LLM_API_KEY"):
                self.status = "unavailable"
                self.unavailable_reason = "unconfigured"
                return
            self.status = "starting"
            self.unavailable_reason = None
            self._ready.clear()
            self._generation += 1
            self._thread = threading.Thread(
                target=self._boot,
                args=(sessions, self._generation),
                name="codedna-hindsight",
                daemon=True,
            )
            self._thread.start()

    def _boot(self, sessions: sessionmaker[Session], generation: int) -> None:
        server = None
        client = None
        published = False
        try:
            server, client = boot_hindsight_server()
            with self._state:
                if generation != self._generation:
                    return
            with sessions() as session:
                if os.getenv("CODEDNA_DEMO_SCENE") == "evolved":
                    prepare_evolved_demo(session)
                retain_outstanding_documents(session, client)
            base_url = str(server.url)
            with self._state:
                if generation != self._generation:
                    return
                self._server = server
                self._client = client
                self.base_url = base_url
                self.status = "ready"
                self.unavailable_reason = None
                published = True
        except Exception:
            with self._state:
                if generation == self._generation:
                    self.status = "unavailable"
                    self.unavailable_reason = "startup_failed"
        finally:
            if not published:
                close_runtime_resources(client, server)
            with self._state:
                if generation == self._generation:
                    self._ready.set()

    def wait_for_client(self, timeout: float = 240) -> Any:
        if not autostart_enabled() and self._client is None:
            raise ValueError("hindsight_unavailable")
        if self.status == "ready" and self._client is not None:
            return self._client
        if self.status == "unavailable":
            raise ValueError("hindsight_unavailable")
        if not self._ready.wait(timeout):
            raise ValueError("hindsight_unavailable")
        if self.status != "ready" or self._client is None:
            raise ValueError("hindsight_unavailable")
        return self._client

    def shutdown(self) -> None:
        with self._state:
            self._generation += 1
            client = self._client
            server = self._server
            self._client = None
            self._server = None
            self.base_url = None
            self.status = "unavailable"
            self.unavailable_reason = None
            self._ready.set()
        close_runtime_resources(client, server)


_runtime = SharedHindsightRuntime()


def get_runtime() -> SharedHindsightRuntime:
    return _runtime


@contextmanager
def shared_memory_client() -> Iterator[Any]:
    """Open a caller-thread Hindsight client for the shared server.

    The SDK binds its HTTP session to the thread that first uses a client.
    The boot client stays on the startup thread; request work gets a new one.
    """
    runtime = get_runtime()
    runtime.wait_for_client()
    base_url = runtime.base_url
    if not base_url:
        raise ValueError("hindsight_unavailable")
    from hindsight_client import Hindsight

    client = Hindsight(base_url=base_url, timeout=60)
    try:
        yield client
    finally:
        close = getattr(client, "close", None)
        if callable(close):
            try:
                close()
            except Exception:
                pass
