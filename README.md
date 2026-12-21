# CodeDNA

Review-page API reads time out after 15 seconds. A transient pull-request read failure offers **Retry saved review recovery**, which reloads the PR and saved review state without starting a review.

When a saved review job is no longer available, automatic and manual recovery check the latest saved review in that job's recorded mode.

Startup marks pending documents failed when retention cannot begin. Check Team DNA for failed documents after correcting their provenance or storage issues. Startup does not retry failed documents.

If a Team DNA retention retry times out, use **Check memory status** to refresh the stored state. The check does not start another retention request.

Background job timestamps advance across stage changes even if the local clock stalls.

Review citations are checked again against current stored provenance after generation. A changed source or memory document can cause a finding to be dropped.

Review Workspace restores standalone reviews separately from Memory Lab comparisons. A failed comparison's partial result remains attached to its job.

Memory Lab includes a synthetic Ledger Service case for balanced postings. Its held-out refund omits the historical posting helper. Live verification remains pending.

In Team DNA, a failed memory document can be retried explicitly when Hindsight is ready. The retry uses its existing document ID and repository bank.

Memory Lab includes a synthetic Payments Service case for retrying a delayed capture. Its bank is separate and its held-out candidate omits the historical key rule. Live verification remains pending.

Review feedback retries reuse a submission ID during the current workspace session. Identical retries return the saved nonbinding event.

Active-work monitoring checks that continuing jobs retain their identity and advance consistently. If a summary fails validation, use the read-only retry in the overview.

The overview labels active reviews as memory-assisted or baseline and shows their persisted stage. The summary is read-only.

Review polling checks the persisted job mode against the requested or recovered mode and the final result.

Job creation and active-work discovery validate stage compatibility before reattaching to work.

Memory Lab includes a synthetic Access Service case on permission changes. Its bank and held-out candidate are checked offline; live verification remains pending.

The workspace rejects backward or incompatible job-stage updates without starting replacement work.

Review Workspace and Memory Lab show separate memory recall and generation stages while a job is running.

Unexpected synchronous review failures return a safe service-unavailable response. Review jobs remain the workspace's observable execution path.

Memory-assisted reviews report a recall timeout when the Hindsight request times out. Start a new review explicitly when the service is ready.

Review jobs report model timeouts and offer a manual retry when the user is ready. The adapter configures a 45-second HTTP request timeout.

Memory Lab includes a synthetic Notifications Service case on delivery consistency. Its isolated bank and held-out candidate are verified offline; live provider results remain unverified.

The workspace reports failed memory retention across repositories. Inspect document status in Team DNA for the affected decisions.

The workspace explains unavailable Hindsight startup using a safe reason when the API supplies one. A failed initialization requires checking local setup before restarting the API.

Memory Lab rechecks historical source provenance when restoring stored comparisons.

Memory Lab comparison prompts exclude decisions sourced from the candidate or later PRs and decisions effective after the candidate.

Memory Lab requires historical sources to predate the held-out candidate and guidance to be effective by then.

Memory Lab omits stored comparisons with missing or mismatched provider and model identities.

Completed review jobs omit results whose PR, mode, or status does not match the job.

Memory Lab excludes cases with unconfirmed guidance or a candidate used as its own historical source.

Memory Lab omits stored comparisons whose runs have invalid roles or incomplete status.

Decision reads reject source PRs from another repository and ambiguous successor histories.

Decision lineage reads reject ambiguous or cross-repository histories with HTTP 409.

Policy supersession supports independent decision lineages and subsequent transitions. The original Acme demo keeps its fixed IDs.

Only confirmed active or superseded decisions can be retained. Proposed and revoked decisions are rejected before Hindsight is called.

Retention validates repository and bank provenance before sending a decision to Hindsight.

Recall displays each validated decision once. Duplicate facts remain visible in retrieval diagnostics.

Model cleanup failures are logged safely and do not replace the review result.

Repeated valid citations in a model finding are stored once. Invalid citations still cause the finding to be rejected.

Hindsight startup attempts to stop the local server if its client cannot initialize. Startup failures leave memory unavailable.

Memory Lab includes a synthetic Warehouse Service case covering concurrent stock reservations. Its history is seeded locally with a pending memory document. Live Hindsight/Gemini results remain unverified.

Stopping the API during Hindsight startup prevents the late startup from publishing a server. Its resources are closed when startup returns.

Synchronous reviews redact unexpected provider value errors and return HTTP 503. Invalid diffs retain their validation codes.

Concurrent reviews use independent caller-thread Hindsight clients. A slow review no longer blocks other requests on the application client lock.

Diff validation checks both header paths and rejects unsafe paths, including Windows drive paths.

Memory Lab checks citations on each team finding before reporting a grounded result.

Hindsight startup retains pending documents. Interrupted processing is marked failed, and failed documents require an explicit Team DNA retry when Hindsight is ready.

An absent or malformed model response fails the review. A completed review with no findings requires an explicit empty findings array from the model.

Concurrent supersession attempts leave one winning policy transition. A conflicting request receives HTTP 409.

Reviews write results after provider calls, allowing other jobs to update their status during generation. Decisions changed during generation are excluded from citations.

**Engineering memory for better code.**

CodeDNA is a repository-aware AI code reviewer that catches changes which compile and work but violate the team’s current architectural decisions. It retains confirmed engineering experience in Hindsight, validates current authority in SQLite, and produces line-linked findings with source provenance.

> Most AI reviewers understand your code. CodeDNA remembers why your team writes it that way.

![CodeDNA architecture](assets/codedna-architecture.png)

## Why CodeDNA

Important design decisions are often buried in closed pull requests: required workflows, incident lessons, approved helpers, and conventions that later evolve. A compiler cannot enforce that history, and a generic model should not invent it.

CodeDNA separates memory from authority:

- **Hindsight remembers** semantically relevant historical decisions.
- **SQLite governs** whether a decision is confirmed, active, or superseded.
- **Gemini explains** how an allowlisted current decision applies to the diff.
- **CodeDNA validates** files, added lines, repository scope, and citations before displaying a finding.

## Implemented demo

- Repository overview and isolated Hindsight bank per repository
- Pull-request review with memory or an independent no-memory baseline
- Line-linked design-mismatch findings with validated historical evidence
- Team DNA decision catalog and active/superseded evolution timeline
- Non-binding accept/dismiss feedback
- Memory Lab comparison using the same pull request and model
- Persisted background review and comparison jobs
- Same-job recovery controls after temporary status polling outages, without duplicate provider requests
- Collapsed active-job diagnostics limited to the opaque job ID and human-readable status
- Sanitized started/updated ages with exact local times for active-job diagnosis
- Conservative three-minute no-progress warning that keeps observing the same job without replaying providers
- One warm Hindsight runtime reused by all review clicks
- Latest memory review restored after refreshing the pull-request page
- Latest completed Memory Lab comparison restored after refresh without rerunning providers
- Active Review Workspace and Memory Lab jobs reattached after a same-tab refresh without posting duplicate provider work
- Refreshed and cross-tab discovered review jobs retain their expected memory or baseline mode and reject a completed result for the other mode
- Memory Lab catalog retries restore keyboard focus after a successful or failed refresh
- An explicit health check returns focus to the updated memory-status announcement
- Bounded reconnect for transient job-status failures, with visible review/comparison-specific status and no replacement POST
- Ten-second client timeout for read-only job status/recovery requests; timeout preserves the existing locator or actionable GET-only recovery and never replays creation
- Ambiguity-safe creation timeout with a GET-only `Check creation status` action that resolves active, completed, empty, and failed boundaries without replaying the POST; late-claim, read-outage, and just-completed result behavior is regression tested
- Bounded persisted run IDs in Review Workspace and both Memory Lab columns for inspectable result correlation without placing identifiers in live status output
- Fail-closed Memory Lab correlation checks: optional evaluation run IDs must match the persisted memory/baseline runs or the comparison is rejected
- Mandatory paired-run correlation: every Memory Lab result requires valid bounded memory and baseline run IDs even when optional evaluation correlation metadata is absent
- Exact ablation roles: the paired memory slot must explicitly be memory-assisted and the baseline slot memory-disabled; missing or swapped mode labels reject the comparison
- Complete ablation branches: both paired runs must explicitly report `complete`; partial, failed, or missing branch status rejects the comparison before guardrails render
- Consistent ablation outcome: when the evaluation includes a pass headline, it must equal the conjunction of its Boolean guardrail checks or the comparison is rejected
- Complete guardrail evidence: a completed ablation must include all six backend-defined Boolean checks; partial or non-Boolean check sets are rejected before rendering
- Explicit ablation outcome: every completed comparison must include a Boolean pass/fail result consistent with its guardrails; a missing outcome is rejected
- Independently matched ablation inputs: nested memory and baseline runs must carry the same non-empty PR, provider, and model identities, and the corresponding guardrails must be true
- Mandatory evaluation correlation: both evaluation run IDs must be present, bounded, and equal their nested persisted memory/baseline run IDs
- Reconciled evaluation counts: all seven numeric counts must be non-negative integers and match the normalized nested evidence, findings, team findings, and unique citations
- Reconciled content guardrails: validated-source, grounded-team-finding, baseline-citation, and baseline-policy claims must match the normalized nested evidence and findings
- Request-bound comparisons: both nested candidate IDs must match the selected/requested pull request, not merely each other
- Precise completed-comparison failures: a missing payload and rejected correlation metadata have distinct terminal errors while both clear recovery state without replaying work
- Truthful latest-comparison recovery: a null result is empty, while a present payload that fails correlation validation produces an actionable integrity alert instead of `No comparison yet`
- Truthful latest-review recovery: a null result is empty, while a present review must carry a valid bounded run ID or produce an actionable integrity alert instead of rendering uncorrelated findings
- Fail-closed active review completion: a terminal job without a valid bounded review run ID clears its recovery locator and renders an integrity error instead of findings
- Request-bound reviews: active and latest single-review results must identify the route/request pull request before findings can render
- Explicit review state: single-review results must declare terminal completion and a valid requested memory/baseline mode rather than relying on frontend defaults
- Review model identity: single-review results require trimmed provider/model fields bounded to the backend's 80/160-character storage limits before findings can render
- Explicit findings contract: completed single-review results require an array containing only finding objects; malformed collections cannot masquerade as a valid empty review
- Fail-closed finding schema: required text bounds, location shape, category/severity/confidence enums, optional suggestion, and evidence IDs are validated before frontend normalization
- Validated review timing: completed single-review elapsed time must be a finite non-negative integer before it is displayed
- Category/citation integrity: team-convention findings require evidence IDs, while general findings cannot present policy evidence
- Same-result citation resolution: every team-policy citation must match validated retrieval evidence returned with that review
- Complete evidence provenance: cited evidence must include fact, document, decision, source PR, repository, and bank identity before policy findings render
- Same-repository evidence: all cited evidence in one review must agree on repository ID, repository slug, and bank ID
- Route-bound evidence: cited evidence's repository ID must match the repository selected by Review Workspace
- Route-bound pull requests: the fetched PR must belong to the selected repository before its diff or saved review state can render
- Catalog-bound evidence: cited evidence's repository slug must match the selected API catalog entry
- Validated repository catalog: malformed or duplicate repository identities fail closed before workspace recovery
- Validated PR payloads: malformed metadata and diffs over 100,000 UTF-8 bytes fail closed before rendering or recovery
- Validated diff grammar: unsafe paths, binary patches, malformed hunk counts, and addition-free diffs fail closed before display
- Validated PR catalogs: malformed or duplicate PR identities cannot drive navigation or Memory Lab recovery
- Validated decision catalogs: malformed, duplicate, off-repository, or self-superseding policies cannot drive Team DNA
- Validated evidence details: run, repository, source PR, and exact citation-set integrity are required before source links render
- Validated policy evolution: decision detail, memory status, lineage identity, ordering, and predecessor links fail closed
- Validated repository summaries: aggregate counts render only after route and PR/decision catalog correlation
- Validated evaluation fixtures: malformed, contradictory, or duplicate cases cannot partially populate Memory Lab
- Validated active-work summaries: malformed, duplicate, or cross-repository jobs cannot partially populate Overview
- Validated health state: malformed or contradictory dependency/restart data closes the memory gate as unknown
- Safe stale-job recovery that clears a missing locator and restores the latest persisted same-PR result without rerunning providers
- Read-only same-PR active-job discovery after tab/session loss, before any completed-result fallback
- Correlated same-PR active-job discovery: partial, cross-PR, or cross-kind locators are rejected before storage or polling
- Atomic same-PR active-job reuse so simultaneous tabs schedule only one provider task
- Explicit Review Workspace and Memory Lab status when a click reattaches to that existing work
- Keyboard focus enters evidence and feedback surfaces, feedback traps focus, Escape closes it, and both surfaces return focus to their trigger
- Review and Memory Lab background stages use one polite, atomic announcement region per page with task-specific completion language
- Finding location controls move keyboard focus to the cited changed line, or to the diff region when no line is available

The synthetic Acme Commerce scenario evolves from `DEC-0042` to active `DEC-0103`. Analytics Service has an isolated UTC-timestamp decision, `DEC-0211`.

## Technology

- React 19, TypeScript, Vite, React Router
- Python 3.12, FastAPI, Pydantic
- SQLAlchemy and SQLite
- Hindsight 1.1 with embedded pg0
- Gemini `gemini-3.1-flash-lite`
- `unidiff`, pytest, Vitest and React Testing Library

## Local setup

Verified on Windows with Python 3.12 and Node 24.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e "backend[dev,service]"
if (-not (Test-Path -LiteralPath .env)) {
  Copy-Item -LiteralPath .env.example -Destination .env
}
```

Set `HINDSIGHT_API_LLM_API_KEY` in the ignored `.env`. No paid fallback is selected.

### Start the evolved judge demo

Run the API from `backend`:

```powershell
Set-Location backend
$env:CODEDNA_DEMO_SCENE='evolved'
$env:CODEDNA_HINDSIGHT_AUTOSTART='1'
$env:PYTHONUTF8='1'
$env:PYTHONIOENCODING='utf-8'
..\.venv\Scripts\python.exe -m uvicorn codedna_memory.api:app --host 127.0.0.1 --port 8000
```

The API starts Hindsight once. Wait until `GET http://127.0.0.1:8000/api/health` reports `"hindsight":"ready"` before the demo. With models already on disk, the verified warm-up took 91 seconds. Later review clicks reuse that process instead of starting Hindsight again. The visible browser rechecks ready dependency state every 30 seconds and successful starting/unavailable state every two seconds; each GET aborts after 10 seconds, and consecutive request failures back off at 2/4/8/16/30 seconds. A successful response resets that sequence. Hidden tabs pause checks and reconcile immediately when visible, so a later outage is not left displayed as connected. Health payloads require one complete consistent application/memory/Hindsight/interrupted-job state; malformed or contradictory values are treated as a failed current read. The indicator shows the latest successful check as a localized semantic timestamp and does not advance it after a failed read. A failed, timed-out, or invalid application-health request displays `Memory status unknown`; a valid response reporting unavailable Hindsight displays `Memory unavailable`. Both disable memory work, and neither discards the last successful observation. `Check health again` bypasses pending backoff with one application-health GET, disables duplicate activation, and returns focus to the resulting status. These health reads do not start Hindsight or Gemini. If a previous API process stopped during a queued/running review, startup marks that job failed, returns its count as `interrupted_jobs`, and the UI asks for an explicit safe retry instead of duplicating provider calls.

In a second terminal:

```powershell
Set-Location frontend
npm install
npm run dev
```

Open:

- `http://127.0.0.1:5173/` — repository overview
- `http://127.0.0.1:5173/repos/repo-acme-commerce/prs/pr-acme-87` — design-aware review
- `http://127.0.0.1:5173/repos/repo-acme-commerce/dna` — Team DNA
- `http://127.0.0.1:5173/repos/repo-acme-commerce/dna/DEC-0103` — decision evolution
- `http://127.0.0.1:5173/repos/repo-acme-commerce/lab` — Memory Lab

The repository overview includes a read-only Active work panel when queued or running reviews/comparisons exist, or a timestamped `No active work` card after a successful empty check. `Check for active work` can discover work queued in another tab without reloading. Active rows link to their PR and show sanitized job diagnostics. The catalog is accepted only when every row matches the requested repository and the complete response has valid, non-conflicting job/PR/claim/timestamp identity; one bad row rejects the whole list. While visible and rows remain, the summary refreshes every five seconds; hidden tabs pause summary reads and reconcile once when visible again. Transient summary failures receive bounded 1/2/4-second retries, followed by an explicit summary-only retry action if needed. Completion is announced conservatively, and keyboard focus follows manual recovery/discovery. The overview never starts work or polls individual job results.

Review Workspace is a named busy region while the selected PR and its active/latest persisted review recovery load. `Run CodeDNA Review` remains disabled until both have completed. Those recovery reads are GET-only, abort after 10 seconds, and a reused active review is announced before existing-job polling completes. Same-PR discovery accepts only an exact requested PR/kind response with either a fully explicit empty state or a valid active locator/status/stage/timestamp state; rejected data is never stored or polled. Each existing-job status GET has the same 10-second boundary; timeout uses the transient reconnect loop against the unchanged job ID. A recovery failure clears the busy state, states that no provider call was started by recovery, and offers a GET-only saved-recovery retry before the normally gated run control is used. Manual retry focuses restored findings, the recreated retry action after another failure, or the named workspace when no result exists. An empty successful retry is announced politely and explicitly confirms that no provider work started. Any latest-result recovery is labeled `Latest saved review restored`, while an observed job completion remains `Review complete`. A creation response also has a 10-second bound, but is never replayed: three GET-only active-claim checks reattach committed work. If none is visible, `Check creation status` keeps creation disabled while it checks the same claim and latest persisted result; active/completed work is restored, a successful empty boundary reenables the explicit run control, and failure remains fail-closed with deterministic focus.

Creation responses are trusted only after exact PR/kind correlation and validation of the job ID, Boolean reuse signal, active status, safe stage, and chronological timestamps. A malformed response cannot seed session storage or wrong-job polling; it enters the same GET-only claim reconciliation used for a lost response and never causes an automatic second POST.

Each individual status response is independently correlated to the requested job, PR, and kind before progress or results are accepted. Unknown status, unsafe or contradictory stage/error state, and invalid timestamps fail terminally: the returned content is not rendered, the untrusted locator is cleared, and no latest-result fallback or replacement POST is issued.

Successive accepted polls must also preserve the creation time, move status and update time only forward, and attach a strictly later update time to any status or stage change. A regressed observation is rejected before progress or result callbacks and does not replay provider work.

The first poll inherits the validated creation or active-discovery timestamps as a floor, so an older first observation cannot replace the locator that authorized it. Explicit same-job retry similarly starts from the latest trusted timing.

Per-tab recovery stores that opaque ID and trusted timing in a versioned JSON locator. A refresh therefore keeps the same floor without an extra discovery request; malformed records are removed, and terminal completion or failure clears the locator.

Memory Lab lists the synthetic held-out cases from `GET /api/evaluation-cases` before the run controls. Repository, source PR, candidate PR, active decision, and the newest stored guardrail result are resolved from SQLite; each completed result explicitly says `Passed` or `Needs attention`, then shows its guardrail count, validated opaque comparison job ID, and localized machine-readable update time. Each concise case link has a unique accessible name containing its repository and held-out PR, and the selected case is marked as the current page. Opening a case selects that repository's fetched candidate and does not start a comparison. The named comparison workspace remains busy and `Run comparison` remains disabled until active/latest persisted recovery finishes for that exact selected PR, so recovery cannot race a new or reattached job; those reads and existing-job status GETs abort after 10 seconds and start no provider work. Comparison creation uses the same ambiguity-safe timeout and GET-only claim reconciliation as review creation, never a replacement POST. If automatic claim checks remain inconclusive, the same `Check creation status` active/latest boundary resolves visible, completed, empty, or failed state before another comparison can be requested. A recovery failure clears the busy state, states that neither provider branch was started by recovery, and offers a GET-only saved-recovery retry before comparison creation. That manual retry focuses restored guardrails, the recreated retry action after another failure, or the named workspace when no result exists. An empty successful retry is announced politely and explicitly confirms that neither provider branch started. Temporary catalog failures receive bounded 1/2/4-second GET retries, followed by an explicit GET-only retry action. A healthy catalog can also be refreshed to observe comparisons completed elsewhere, and a local comparison completion refreshes it automatically through the same GET-only boundary. The fixture region has an independent `aria-busy` lifecycle for initial and refresh activity; refreshing keeps trusted rows and their visible `Last checked` time available. Exhausted refreshes explicitly label those rows as last-known-good and repeat the preserved check time; an initial failure cannot claim fallback data. Only a successful GET advances the parseable timestamp. Only manual recovery moves keyboard focus. A material automatic result change is announced with its repository, explicit outcome, and exact guardrail count, while an unchanged result does not duplicate the comparison-complete announcement.

Memory Lab requires matching, nonblank candidate, provider, and model identifiers for a passing comparison.

See [docs/DEMO.md](docs/DEMO.md) for the verified presentation path.

## Verification

```powershell
.\.venv\Scripts\python.exe -m pytest backend\tests -q
Set-Location frontend
npm test -- --run
npm run build
```

Latest results:

- Backend: **passed** (`pytest -q`; the configured quiet output does not print a count)
- Frontend: **361 passed across 5 files**
- Production frontend build: **passed**
- Memory Lab: **8** repository-isolated synthetic held-out cases are registered. The original Acme and Analytics cases have recorded live results with **6/6 guardrails**; live provider verification for the six later cases remains pending.

These are controlled, case-specific demo results, not a generalized accuracy benchmark. The most recent check did not have the local API available; persisted live results were not rechecked.

## Additional smoke checks

From `backend`:

```powershell
..\.venv\Scripts\codedna-memory-smoke.exe seed-and-recall --runtime in-process
..\.venv\Scripts\codedna-memory-smoke.exe recall-only --runtime in-process
..\.venv\Scripts\codedna-memory-smoke.exe isolation-check --runtime in-process
..\.venv\Scripts\codedna-review-smoke.exe
..\.venv\Scripts\codedna-policy-smoke.exe
..\.venv\Scripts\codedna-evaluation-smoke.exe
```

The guarded reset is available only for designated synthetic state:

```powershell
..\.venv\Scripts\codedna-demo-reset.exe --confirm-demo-reset
```

## Current limits

If a background job cannot be claimed, the worker records a failure when the job is still queued and the database is available.

Background workers claim queued jobs before provider work. Duplicate execution attempts leave the claimed job alone.

Failed comparisons can retain a completed memory run for diagnostics. Only completed paired jobs are shown as comparison results.

Synchronous memory reviews fail with HTTP 503 when Hindsight is unavailable. Baseline reviews must be requested explicitly.

Superseding a decision requires explicit valid `scope.paths`; invalid scopes leave the active policy unchanged.

Hindsight retention failures store a safe error code. A failed supersession retain can leave the new decision saved; the API reports that state explicitly.

Team findings require a validated decision whose path scope matches the finding's file. Operation-level applicability is assessed by the review model.

The catalog also includes a synthetic Billing Service invoice-access case. Its live provider comparison has not been verified.

An active review in the opposite memory mode produces a conflict. Wait for it to finish before requesting the other mode.

Background job errors expose bounded application codes and redact unexpected provider exception messages.

Memory-enabled background jobs fail explicitly when their memory client is unavailable. Baseline jobs can run independently.

- Fixtures are synthetic and the labeled evaluation set is small.
- Gemini free-tier availability can produce transient `429` or `503` failures.
- The first API boot must load local embedding and reranking models.
- Demo authorization is not production authentication or RBAC.
- In-process jobs do not survive an API-process termination.
- Active-job refresh recovery uses per-tab session storage; closing the tab discards its in-progress locator, while completed results remain in SQLite.
- GitHub import and comment posting are future integrations.
