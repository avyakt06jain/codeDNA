# Review Engine

Unexpected synchronous review exceptions return HTTP 503 with `review_service_unavailable`. A generic warning omits exception details. Known input and timeout errors retain their specific responses.

Hindsight recall transport timeouts fail a review with `hindsight_recall_timeout`. The synchronous endpoint returns HTTP 503; background jobs retain the safe code and the workspace explains the failure. No baseline or automatic retry is started in response.

The Gemini adapter configures a 45-second HTTP request timeout and disables SDK retries. Its own bounded retries handle HTTP 429/503 responses. A transport timeout fails the job with `review_model_timeout` and requires an explicit new request. The SDK's [HTTP options](https://googleapis.github.io/python-genai/genai.html) define timeout units in milliseconds.

Retention accepts confirmed active and superseded decisions. Proposed and revoked decisions fail before provider calls; recall still requires an active confirmed decision for review evidence.

Before retention, the decision, source PR, document, and bank must all belong to the requested repository. Mismatches fail before any provider call.

Recall keeps the first valid fact for each decision. Later valid facts for that decision are recorded as `duplicate_decision` in the rejection trace.

Model cleanup is best effort. A cleanup exception is logged without its message and preserves the review outcome.

Each finding stores a validated decision ID at most once. Repeated IDs in model output are normalized during persistence; unallowlisted IDs still reject the finding.

The synchronous review endpoint returns HTTP 422 for invalid diffs and missing stored inputs. Unexpected provider value errors return HTTP 503 with a safe application code.

Both diff header paths are checked for traversal, absolute paths and Windows drive paths. The `/dev/null` sentinel is supported for new and deleted files.

The Gemini adapter requires a structured response with an explicit `findings` array. Empty or malformed responses fail with `review_model_invalid_response`; an explicit empty array is valid. Background jobs record the safe code and synchronous requests return HTTP 503.

Before persisting findings, the engine also refreshes the memory document, source PR and repository. Changed document status, bank, source identity or PR number removes the evidence and rejects its citations with the existing decision-changed reason.

Remote recall and generation precede the review's first database write. Before persisting findings, the engine refreshes decision status, authority, repository and prompt text. Changed decisions are removed from validated evidence and their citations are rejected. This keeps SQLite write transactions short while protecting the policy boundary.

The synchronous review endpoint returns HTTP 503 when a requested memory client is unavailable, without creating a review run. Explicit baseline requests remain available independently.

The engine filters recalled decisions by their explicit `scope.paths` globs and validates each citation against the finding's file. Missing or malformed path scopes fail closed. Operation applicability remains a model judgment.

**Status:** Verified for the synthetic PR #87 G2 slice on 2026-10-27.

## Contract

The engine accepts a stored pull-request ID and a server-selected mode. It parses a bounded unified diff, maps added new-side lines, optionally recalls repository-scoped Hindsight evidence, calls the same structured Gemini adapter in both modes, validates every candidate, and persists the run and accepted findings.

`team_convention` findings require at least one decision ID that was returned by Hindsight for this run and then resolved to an active, reviewer-confirmed decision and source PR in the same repository. `general` findings cannot cite team evidence. Invalid files, lines, decision IDs, or categories are dropped with a private validation reason.

## Trust and ablation boundary

Diffs, PR text, recalled text, and model output are untrusted data. The backend selects the repository bank and evidence allowlist. Baseline mode receives the same diff, model, schema, temperature, and system instruction, but no Hindsight call and no historical-evidence block.

## Errors

Empty, malformed, oversized, binary, or traversal-bearing diffs fail before model invocation. Missing PRs fail explicitly. External provider failures do not produce fabricated findings. Review creation is synchronous for the current fixture and will move to a persisted background job if workloads grow.

## Verification

- Twelve backend tests cover provenance, diff/line validation, citation rejection, baseline isolation, persistence, and FastAPI contracts.
- The real memory run cited only `DEC-0042` on an actual added line and resolved its Hindsight fact to PR #42.
- The paired baseline emitted a generic finding with no historical IDs or team-policy category.
