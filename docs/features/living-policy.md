# Living policy and feedback

If startup cannot begin retention for a pending document, it records a safe failure code and continues with other documents. Invalid provenance is never sent to Hindsight. A failed document requires an explicit retry after the underlying issue is corrected.

Team DNA bounds retry requests to 70 seconds and status reads to 10 seconds. After an uncertain retry it reads the stored decision once. If the state remains unknown or processing, the user can check again without sending another retry. Only a verified failed state enables another retry when Hindsight is ready. A timeout does not cancel work already received by the server.

A failed memory document can be retried from Team DNA when Hindsight is ready. The retry endpoint accepts only failed documents, validates their repository and source provenance, and uses the existing document ID. Concurrent or completed attempts return HTTP 409. Provider failures return HTTP 503 and preserve the failed status without exposing provider details. Opening the page never initiates retention. Live retry remains unverified.

Feedback may include a UUID `submission_id`. Repeating the same finding, action, actor and reason returns the original event; conflicting reuse returns HTTP 409. The workspace retains IDs in memory for the current page, including after a failed response. Reloading or leaving the page discards those IDs. Requests without an ID create a new event.

Decision catalog, detail, and lineage reads require source PRs in the decision's repository. A mismatch returns HTTP 409 without returning the foreign source.

Lineage reads validate the full chain from its root. Missing parents, cycles, forks, and cross-repository links return HTTP 409 without exposing partial history.

Supersession checks the selected predecessor for an existing successor. Other lineages use deterministic IDs derived from the predecessor; the original Acme demo retains its fixed IDs. Each new memory document uses the predecessor's repository bank.

The source PR must be at least as recent as the predecessor's effective time, keeping lineage chronology valid.

Startup retains pending documents by stable ID. Interrupted processing is marked failed with `hindsight_retention_interrupted`. Failed documents require an explicit Team DNA retry. A provider may have received an interrupted request already, so a retry can repeat extraction. Ready documents are skipped.

SQLite serializes the predecessor check and policy mutation. A competing supersession receives HTTP 409 when the predecessor is no longer active or the replacement already exists. Retention runs after the policy commit.

Supersession requires a nonempty list of relative POSIX path globs in `scope.paths`. Blank, absolute, traversal, and backslash paths are rejected before the old decision changes.

If retention fails after supersession commits, the API returns HTTP 503 stating that the decision was saved. The memory document is marked failed with `hindsight_retain_failed`; provider exception text is not stored. Failed documents can be retried explicitly in Team DNA.

**Status:** Verified on 2026-10-27.

## Contract

- A finding may receive accepted, rejected, corrected, or not-applicable feedback.
- Feedback is historical evidence and is always nonbinding. The feedback endpoint refuses direct policy promotion.
- A policy changes only through the separate supersession operation, which requires the controlled `demo-maintainer` actor, an active predecessor, and a source PR in the same repository.
- Supersession preserves the old decision as historical truth, creates a new active decision with a stable memory document, and retains it in the backend-selected repository bank.
- Recall results are reconciled against SQLite. Relevant but superseded facts never become allowlisted review evidence.
- Team DNA accepts a repository decision catalog only when every policy carries the requested repository identity, valid unique decision/source identities, bounded text, explicit lifecycle/authority, object scope, and a non-self predecessor that resolves within the catalog when present. A single invalid row blocks selection and detail reads.

## Verified scenario

Synthetic PR #103 establishes `DEC-0103`: shipping transitions use `OrderWorkflow.shipOrder()`. It supersedes `DEC-0042` without deleting its source history. Synthetic PR #120 uses the old workflow.

`codedna-policy-smoke` starts real Hindsight, recalls both decision documents, rejects `DEC-0042` as non-authoritative, and produces a line-31 finding citing only `DEC-0103` and PR #103. A stored reviewer acceptance remains `binding: false`.

## Errors and trust boundaries

- Unknown finding, inactive predecessor, cross-repository source, or unauthorized actor: reject without policy mutation.
- Hindsight retention failure: preserve truthful ingestion status; do not claim the new decision is retrievable.
- Missing or stale citations: deterministic review validation drops the finding.
- Malformed, duplicated, off-repository, or self-superseding decision catalog row: reject the full catalog before rendering policy content.
- Evidence-detail run mismatch or a malformed, missing, extra, duplicate, or cross-repository cited decision: reject the full response and render no partial provenance links.
- Decision detail or lineage mismatch: reject off-route IDs/repositories, invalid memory metadata, duplicate/missing chain members, broken predecessor links, regressing effective time, or multiple active policies before evolution rendering.
- Repository-summary mismatch: Team DNA ignores untrusted aggregate counts and derives lifecycle totals from the validated decision catalog.
- `demo-maintainer` is a local demonstration boundary, not production authentication.

## Checks

- Unit tests cover nonbinding feedback, blocked direct promotion, and transactional supersession state.
- The live smoke proves real retain/recall, historical-versus-active reconciliation, and current-policy review behavior.
- Evolution contract tests prove valid history renders while malformed detail/lineage payloads cannot replace route-bound policy state.
