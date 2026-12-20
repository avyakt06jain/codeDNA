from __future__ import annotations

import json
import time
import uuid
from dataclasses import asdict
from datetime import datetime, timezone
from fnmatch import fnmatchcase
from typing import Any, Callable

from sqlalchemy import select
from sqlalchemy.orm import Session

from .diff_parser import ParsedDiff, build_memory_query, parse_unified_diff
from .hindsight_service import HindsightMemoryService
from .models import Decision, Finding, FindingEvidence, MemoryDocument, PullRequest, Repository, ReviewRun
from .review_model import ReviewModel
from .review_schemas import CandidateFinding


def _elapsed_ms(started: float) -> int:
    return max(0, int((time.perf_counter() - started) * 1000))


def _utc(value: datetime) -> datetime:
    return value.replace(tzinfo=timezone.utc) if value.tzinfo is None else value.astimezone(timezone.utc)


def decision_is_historical(session: Session, decision: Decision, candidate: PullRequest) -> bool:
    source = session.get(PullRequest, decision.source_pr_id, populate_existing=True)
    return (
        source is not None
        and source.repository_id == candidate.repository_id
        and source.id != candidate.id
        and _utc(source.created_at) < _utc(candidate.created_at)
        and _utc(decision.effective_at) <= _utc(candidate.created_at)
    )


def decision_applies_to_path(decision: Decision, path: str) -> bool:
    """Require an explicit matching path scope before citing a decision."""
    try:
        scope = json.loads(decision.scope_json)
    except (TypeError, ValueError):
        return False
    paths = scope.get("paths") if isinstance(scope, dict) else None
    return (
        isinstance(paths, list)
        and bool(paths)
        and all(isinstance(pattern, str) and bool(pattern.strip()) for pattern in paths)
        and any(fnmatchcase(path, pattern) for pattern in paths)
    )


def evidence_identity_is_current(
    session: Session, item: dict[str, Any], decision: Decision, repository: Repository
) -> bool:
    """Recheck the stored provenance of a previously validated evidence snapshot."""
    document = session.get(MemoryDocument, item["document_id"], populate_existing=True)
    source = session.get(PullRequest, decision.source_pr_id, populate_existing=True)
    return (
        document is not None
        and document.decision_id == decision.id
        and document.repository_id == repository.id
        and document.bank_id == repository.hindsight_bank_id == item["bank_id"]
        and document.ingestion_status == "ready"
        and item["repository_id"] == repository.id
        and item["repository_slug"] == repository.slug
        and source is not None
        and source.id == item["source_pr_id"]
        and source.repository_id == repository.id
        and source.number == item["source_pr_number"]
    )


def validate_candidate(
    candidate: CandidateFinding,
    *,
    parsed: ParsedDiff,
    allowed_decision_ids: set[str],
) -> str | None:
    if not parsed.allows(candidate.file_path, candidate.new_line):
        return "invalid_file_or_new_line"
    cited = set(candidate.evidence_ids)
    if candidate.category == "team_convention":
        if not cited:
            return "team_finding_missing_evidence"
        if not cited.issubset(allowed_decision_ids):
            return "team_finding_unallowlisted_evidence"
    elif cited:
        return "general_finding_has_evidence"
    return None


class ReviewService:
    def __init__(self, session: Session, model: ReviewModel) -> None:
        self._session = session
        self._model = model

    def run(
        self,
        *,
        pr_id: str,
        memory_client: Any | None,
        historical_only: bool = False,
        on_stage: Callable[[str], None] | None = None,
        commit: bool = True,
    ) -> ReviewRun:
        started = time.perf_counter()
        pull_request = self._session.get(PullRequest, pr_id)
        if pull_request is None:
            raise ValueError("pull_request_not_found")
        repository = self._session.get(Repository, pull_request.repository_id)
        if repository is None:
            raise ValueError("repository_not_found")
        parsed = parse_unified_diff(pull_request.diff_text)
        mode = "memory" if memory_client is not None else "baseline"
        run = ReviewRun(
            id=f"review-{uuid.uuid4().hex[:16]}",
            pr_id=pr_id,
            mode=mode,
            provider=self._model.provider,
            model_name=self._model.model_name,
            status="running",
        )
        retrieval: dict[str, Any] = {"query": None, "validated_evidence": []}
        evidence_prompt: list[dict[str, object]] = []
        fact_by_decision: dict[str, str] = {}
        decisions_by_id: dict[str, Decision] = {}
        prompt_rules: dict[str, tuple[str, str]] = {}
        query_ms = 0
        recall_ms = 0
        if memory_client is not None:
            if on_stage is not None:
                on_stage("recalling_memory")
            query_started = time.perf_counter()
            query = build_memory_query(parsed)
            query_ms = _elapsed_ms(query_started)
            recall_started = time.perf_counter()
            recalled = HindsightMemoryService(
                self._session, memory_client
            ).recall_validated(repository.slug, query)
            recall_ms = _elapsed_ms(recall_started)
            retrieval = recalled
            applicable_evidence = []
            for item in recalled["validated_evidence"]:
                decision = self._session.get(Decision, item["decision_id"])
                if decision is not None and historical_only and not decision_is_historical(
                    self._session, decision, pull_request
                ):
                    retrieval["rejected_evidence"].append({
                        "fact_id": item["fact_id"], "reason": "decision_not_historical",
                    })
                    continue
                if decision is None or not any(
                    decision_applies_to_path(decision, path) for path in parsed.files
                ):
                    retrieval["rejected_evidence"].append({
                        "fact_id": item["fact_id"], "reason": "decision_scope_mismatch",
                    })
                    continue
                applicable_evidence.append(item)
                decisions_by_id[decision.id] = decision
                prompt_rules[decision.id] = (decision.rule_text, decision.rationale)
                evidence_prompt.append(
                    {
                        "decision_id": decision.id,
                        "source_pr_number": item["source_pr_number"],
                        "rule_text": decision.rule_text,
                        "rationale": decision.rationale,
                    }
                )
                fact_by_decision[decision.id] = item["fact_id"]
            retrieval["validated_evidence"] = applicable_evidence

        if memory_client is not None and on_stage is not None:
            on_stage("generating_memory_review")
        generation_started = time.perf_counter()
        output = self._model.generate(parsed, evidence_prompt)
        generation_ms = _elapsed_ms(generation_started)
        # Avoid holding a SQLite write lock across remote recall and generation.
        self._session.add(run)
        self._session.flush()
        # Policy may have changed while the provider was running. Refresh under
        # the write transaction before accepting citations to the earlier prompt.
        if decisions_by_id:
            current = self._session.scalars(
                select(Decision).where(Decision.id.in_(decisions_by_id))
                .with_for_update().execution_options(populate_existing=True)
            ).all()
            decisions_by_id = {
                decision.id: decision for decision in current
                if decision.repository_id == repository.id
                and decision.status == "active"
                and decision.authority == "reviewer_confirmed"
                and (not historical_only or decision_is_historical(self._session, decision, pull_request))
                and (decision.rule_text, decision.rationale) == prompt_rules[decision.id]
            }
            repository = self._session.get(Repository, repository.id, populate_existing=True)
            retained = []
            for item in retrieval["validated_evidence"]:
                decision = decisions_by_id.get(item["decision_id"])
                if repository is not None and decision is not None and evidence_identity_is_current(
                    self._session, item, decision, repository
                ):
                    retained.append(item)
                else:
                    decisions_by_id.pop(item["decision_id"], None)
                    retrieval["rejected_evidence"].append({
                        "fact_id": item["fact_id"], "reason": "decision_changed_during_review",
                    })
            retrieval["validated_evidence"] = retained
        dropped: list[dict[str, str]] = []
        validation_started = time.perf_counter()
        for candidate in output.findings:
            allowed = {
                decision_id for decision_id, decision in decisions_by_id.items()
                if decision_applies_to_path(decision, candidate.file_path)
            }
            reason = validate_candidate(
                candidate, parsed=parsed, allowed_decision_ids=allowed
            )
            if reason:
                dropped.append({"title": candidate.title, "reason": reason})
                continue
            finding = Finding(
                id=f"finding-{uuid.uuid4().hex[:16]}",
                review_run_id=run.id,
                file_path=candidate.file_path,
                new_line=candidate.new_line,
                severity=candidate.severity,
                category=candidate.category,
                title=candidate.title,
                explanation=candidate.explanation,
                suggested_change=candidate.suggested_change,
                confidence=candidate.confidence,
            )
            self._session.add(finding)
            self._session.flush()
            # A model may repeat a valid citation. Persist each relationship
            # once because finding/decision is the composite primary key.
            for decision_id in dict.fromkeys(candidate.evidence_ids):
                self._session.add(
                    FindingEvidence(
                        finding_id=finding.id,
                        decision_id=decision_id,
                        memory_fact_id=fact_by_decision.get(decision_id),
                    )
                )
        validation_ms = _elapsed_ms(validation_started)
        retrieval["timings_ms"] = {
            "query": query_ms,
            "recall": recall_ms,
            "validation": validation_ms,
            "generation": generation_ms,
        }

        run.status = "complete"
        run.retrieval_trace_json = json.dumps(retrieval, sort_keys=True, default=str)
        run.validation_trace_json = json.dumps({"dropped": dropped}, sort_keys=True)
        run.elapsed_ms = int((time.perf_counter() - started) * 1000)
        if commit:
            self._session.commit()
        else:
            self._session.flush()
        return run


def serialize_review(session: Session, run: ReviewRun) -> dict[str, Any]:
    findings = session.scalars(
        select(Finding).where(Finding.review_run_id == run.id)
    ).all()
    result_findings: list[dict[str, Any]] = []
    for finding in findings:
        evidence = session.scalars(
            select(FindingEvidence).where(FindingEvidence.finding_id == finding.id)
        ).all()
        result_findings.append(
            {
                "id": finding.id,
                "category": finding.category,
                "file_path": finding.file_path,
                "new_line": finding.new_line,
                "severity": finding.severity,
                "title": finding.title,
                "explanation": finding.explanation,
                "suggested_change": finding.suggested_change,
                "confidence": finding.confidence,
                "evidence_ids": [item.decision_id for item in evidence],
            }
        )
    retrieval = json.loads(run.retrieval_trace_json)
    payload = {
        "run_id": run.id,
        "status": run.status,
        "mode": run.mode,
        "model": run.model_name,
        "provider": run.provider,
        "pr_id": run.pr_id,
        "elapsed_ms": run.elapsed_ms,
        "retrieval": retrieval,
        "validation": json.loads(run.validation_trace_json),
        "findings": result_findings,
    }
    stored_timings = retrieval.get("timings_ms")
    if isinstance(stored_timings, dict):
        payload["timings_ms"] = stored_timings
    return payload
