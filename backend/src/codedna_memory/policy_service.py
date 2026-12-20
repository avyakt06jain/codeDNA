from __future__ import annotations

import json
import uuid
from datetime import datetime, timezone
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from .constants import (
    DECISION_ID,
    SHIPPING_DECISION_RATIONALE,
    SHIPPING_DECISION_RULE,
    SHIPPING_DECISION_SCOPE,
    SHIPPING_DECISION_TITLE,
    SUPERSEDING_DECISION_ID,
    SUPERSEDING_DOCUMENT_ID,
    SUPERSESSION_SOURCE_PR_ID,
)
from .hindsight_service import HindsightMemoryService
from .models import Decision, FeedbackEvent, Finding, MemoryDocument, PullRequest, Repository


class FeedbackConflict(ValueError):
    """A submission ID was already used for different feedback."""


class PolicyConflict(ValueError):
    """The requested policy transition is no longer available."""


def _as_utc(value: datetime) -> datetime:
    return value.replace(tzinfo=timezone.utc) if value.tzinfo is None else value.astimezone(timezone.utc)


def record_feedback(
    session: Session,
    *,
    finding_id: str,
    action: str,
    actor_label: str,
    reason: str | None,
    confirm_as_policy: bool,
    submission_id: uuid.UUID | None = None,
) -> FeedbackEvent:
    if confirm_as_policy:
        raise ValueError("feedback_cannot_directly_create_policy")
    if submission_id is not None and session.bind is not None and session.bind.dialect.name == "sqlite":
        session.connection().exec_driver_sql("BEGIN IMMEDIATE")
    event_id = f"feedback-{submission_id.hex}" if submission_id else f"feedback-{uuid.uuid4().hex[:16]}"
    existing = session.get(FeedbackEvent, event_id)
    if existing is not None:
        if (existing.finding_id, existing.action, existing.actor_label, existing.reason) != (
            finding_id, action, actor_label, reason
        ):
            session.rollback()
            raise FeedbackConflict("feedback_submission_conflict")
        session.commit()
        return existing
    if session.get(Finding, finding_id) is None:
        session.rollback()
        raise ValueError("finding_not_found")
    event = FeedbackEvent(
        id=event_id,
        finding_id=finding_id,
        action=action,
        actor_label=actor_label,
        reason=reason,
        binding=False,
    )
    session.add(event)
    session.commit()
    return event


def supersede_decision(
    session: Session,
    *,
    decision_id: str,
    source_pr_id: str,
    title: str,
    rule_text: str,
    rationale: str,
    scope: dict[str, object],
    actor_label: str,
    memory_client: Any | None = None,
) -> Decision:
    try:
        if session.bind is not None and session.bind.dialect.name == "sqlite":
            session.connection().exec_driver_sql("BEGIN IMMEDIATE")
        return _supersede_decision_locked(
            session, decision_id=decision_id, source_pr_id=source_pr_id, title=title,
            rule_text=rule_text, rationale=rationale, scope=scope,
            actor_label=actor_label, memory_client=memory_client,
        )
    except Exception:
        session.rollback()
        raise


def _supersede_decision_locked(
    session: Session, *, decision_id: str, source_pr_id: str, title: str,
    rule_text: str, rationale: str, scope: dict[str, object], actor_label: str,
    memory_client: Any | None,
) -> Decision:
    previous = session.scalar(
        select(Decision).where(Decision.id == decision_id).with_for_update()
        .execution_options(populate_existing=True)
    )
    if previous is None:
        raise ValueError("active_decision_not_found")
    if previous.status != "active":
        raise PolicyConflict("active_decision_not_found")
    source = session.get(PullRequest, source_pr_id)
    if source is None or source.repository_id != previous.repository_id:
        raise ValueError("supersession_source_pr_mismatch")
    if _as_utc(source.created_at) < _as_utc(previous.effective_at):
        raise ValueError("supersession_source_predates_decision")
    if actor_label != "demo-maintainer":
        raise ValueError("maintainer_authority_required")
    successor = session.scalar(
        select(Decision.id).where(Decision.supersedes_decision_id == previous.id)
    )
    replacement_id = (
        SUPERSEDING_DECISION_ID if previous.id == DECISION_ID
        else f"DEC-{uuid.uuid5(uuid.NAMESPACE_URL, f'codedna:supersedes:{previous.id}').hex}"
    )
    document_id = (
        SUPERSEDING_DOCUMENT_ID if previous.id == DECISION_ID
        else f"decision-{replacement_id}"
    )
    if successor is not None or session.get(Decision, replacement_id, populate_existing=True) is not None:
        raise PolicyConflict("superseding_decision_already_exists")
    paths = scope.get("paths")
    if not isinstance(paths, list) or not paths or not all(
        isinstance(path, str) and bool(path.strip()) and path == path.strip()
        and not path.startswith(("/", "~")) and "\\" not in path
        and ".." not in path.split("/")
        for path in paths
    ):
        raise ValueError("invalid_decision_scope")
    repository = session.get(Repository, previous.repository_id)
    if repository is None:
        raise ValueError("repository_not_found")

    previous.status = "superseded"
    replacement = Decision(
        id=replacement_id,
        repository_id=previous.repository_id,
        source_pr_id=source.id,
        title=title,
        rule_text=rule_text,
        rationale=rationale,
        scope_json=json.dumps({**scope, "supersedes": previous.id}, sort_keys=True),
        authority="reviewer_confirmed",
        status="active",
        effective_at=source.created_at,
        supersedes_decision_id=previous.id,
    )
    session.add(replacement)
    session.flush()
    session.add(
        MemoryDocument(
            document_id=document_id,
            repository_id=repository.id,
            decision_id=replacement.id,
            bank_id=repository.hindsight_bank_id,
            ingestion_status="pending",
        )
    )
    session.commit()
    if memory_client is not None:
        HindsightMemoryService(session, memory_client).retain_decision(
            repository.slug, replacement.id
        )
    return replacement


def prepare_evolved_demo(session: Session, memory_client: Any | None = None) -> Decision:
    """Apply the shipping-workflow scene once. A second call only retries a failed retain."""
    existing = session.get(Decision, SUPERSEDING_DECISION_ID)
    if existing is None:
        return supersede_decision(
            session,
            decision_id=DECISION_ID,
            source_pr_id=SUPERSESSION_SOURCE_PR_ID,
            title=SHIPPING_DECISION_TITLE,
            rule_text=SHIPPING_DECISION_RULE,
            rationale=SHIPPING_DECISION_RATIONALE,
            scope=dict(SHIPPING_DECISION_SCOPE),
            actor_label="demo-maintainer",
            memory_client=memory_client,
        )
    document = session.get(MemoryDocument, SUPERSEDING_DOCUMENT_ID)
    if (
        memory_client is not None
        and document is not None
        and document.ingestion_status == "failed"
    ):
        repository = session.get(Repository, existing.repository_id)
        if repository is None:
            raise ValueError("repository_not_found")
        HindsightMemoryService(session, memory_client).retain_decision(
            repository.slug, existing.id
        )
    return existing
