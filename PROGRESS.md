# CodeDNA Progress

> Observed implementation state. Requirements and examples in the design documents are not evidence of working behavior.

## Current State

- 2026-12-21: API reads have a browser deadline; transient pull-request load failures offer GET-only page recovery.

- 2026-12-21: Automatic and manual missing review-job recovery select the latest saved review using the known job mode.

- 2026-12-20: Startup records pending retention failures before provider submission, preserving failed documents for explicit recovery.

- 2026-12-20: Team DNA bounds retention retries and offers read-only recovery after an uncertain response.

- 2026-12-20: Startup leaves failed retention for explicit retry and marks interrupted processing failed.

- 2026-12-20: Job timestamps advance at browser precision when the clock stalls or regresses.

- 2026-12-20: Review citations recheck stored provenance after generation.

- 2026-12-20: Standalone review recovery excludes comparison-linked runs, including partial comparisons.

- 2026-12-20: Memory Lab includes an isolated synthetic Ledger Service balanced-posting case; live verification remains pending.

- 2026-12-20: Team DNA supports explicit retries for failed memory documents when Hindsight is ready; live retry remains unverified.

- 2026-12-20: Memory Lab includes an isolated synthetic Payments Service capture-retry case; live verification remains pending.

- 2026-12-20: Feedback submissions support idempotent retries with a client submission ID.

- 2026-12-19: Active-work refreshes validate continuing job identity and progression.

- 2026-12-19: Active-work summaries display validated review modes alongside job stages.

- 2026-12-19: Review job status includes mode identity, which polling binds to the final result.

- 2026-12-19: Creation and active-job discovery validate stage compatibility consistently with polling.

- 2026-12-19: Memory Lab includes an isolated synthetic Access Service permission-cache case; live verification remains pending.

- 2026-12-19: Job polling rejects incompatible and backward running stages.

- 2026-12-19: Memory-assisted jobs report recall and generation as separate persisted stages.

- 2026-12-19: Unexpected synchronous review failures return a safe service-unavailable response.

- 2026-12-19: Review jobs distinguish Hindsight recall timeouts from model timeouts.

- 2026-12-19: Review HTTP requests have a bounded timeout and report safe timeout errors.

- 2026-12-19: Memory Lab includes a fifth isolated synthetic Notifications Service fixture, verified offline.

- 2026-12-19: Workspace health exposes failed memory retention counts across repositories.

- 2026-12-19: Health reports safe reasons for unavailable Hindsight startup in the workspace.

- 2026-12-19: Stored comparisons recheck historical source provenance during recovery.

- 2026-12-18: Comparison workers and the evaluation CLI filter future or self-sourced evidence before prompting.

- 2026-12-18: Evaluation catalog rejects sources and decisions from the candidate's future.

- 2026-12-18: Stored comparisons require matching provider and model identities.

- 2026-12-18: Single-review job results require matching PR, mode, and completion.

- 2026-12-18: Evaluation catalog entries require confirmed guidance from a distinct historical PR.

- 2026-12-18: Stored comparisons require distinct completed runs in the correct roles.

- 2026-12-18: Decision reads reject cross-repository source PRs and resolve successors through validated lineage.

- 2026-12-18: Lineage reads reject corrupt or cross-repository decision graphs.

- 2026-12-18: Independent and chained policy supersessions use stable IDs and preserve lineage chronology.

- 2026-12-18: Supersession supports independent and chained decision lineages with stable IDs.

- 2026-12-18: Retention rejects proposed and revoked decisions before provider calls.

- 2026-12-17: Retention rejects mismatched source repositories and document banks before provider calls.

- 2026-12-17: Recall deduplicates validated decisions while preserving raw retrieval diagnostics.

- 2026-12-17: Review model cleanup failures preserve synchronous and background outcomes.

- 2026-12-17: Repeated valid model citations are stored once per finding.

- 2026-12-17: Hindsight startup attempts to stop the server if client construction fails.

- 2026-12-17: Added the isolated Warehouse Service held-out stock allocation case. Offline tests pass; live Hindsight/Gemini verification remains pending.

### 2026-12-17 — Warehouse evaluation fixture

- Added synthetic PR #18 and held-out PR #47, an active reservation decision, and a separate pending memory document. The catalog and guarded demo reset include the new repository.
- Offline checks cover answer omission from the candidate/query and cross-repository provenance rejection. The test evidence is a local test double.
- Checks: `python -m pytest backend/tests -q -o addopts=''` passed 109 tests; `npm test -- --run` passed 326 tests; `npm run build` passed.
- Live Hindsight/Gemini verification remains unrun. No paid service was enabled. Next, verify the case when an authorized local provider is available.

- 2026-12-17: Shutdown invalidates in-flight Hindsight startup; late resources are closed without replacing a newer runtime.

- 2026-12-17: Synchronous reviews redact unexpected provider value errors and return HTTP 503.

- 2026-12-17: Request-scoped Hindsight clients can overlap without a global application lock.

- 2026-12-17: Diff validation checks both header paths and rejects Windows drive paths.

- 2026-12-17: Memory Lab requires citations on each team finding for the grounded-finding guardrail.

- 2026-12-16: Startup retries interrupted document retention and rolls back failed database transactions before continuing.

- 2026-12-16: Missing or malformed structured model responses fail explicitly; an explicit empty findings array remains valid.

- 2026-12-16: SQLite supersession serializes policy checks and mutations, with HTTP 409 for conflicting transitions.

- 2026-12-16: Review generation no longer holds a SQLite write lock across provider calls. Decision authority is refreshed before citation acceptance.

- 2026-12-16: Background claim failures attempt to fail still queued jobs while preserving jobs claimed by another worker. Verification recorded in the session log.

- 2026-12-16: Conditional execution claims prevent two workers from starting the same queued job. Verification recorded in the session log.

- 2026-12-16: Comparison jobs persist the memory run link before starting the baseline, preserving diagnostics on partial failure. Verification recorded in the session log.

- 2026-12-16: Synchronous memory reviews fail closed when the memory client is unavailable. Verification recorded in the session log.

- 2026-12-15: Supersession rejects invalid path scopes before changing active policy. Verification recorded in the session log.

- 2026-12-15: Retention failures persist safe codes; supersession reports a saved decision when retention fails. Verification recorded in the session log.

- 2026-12-15: Review citations are restricted to matching decision path scopes. Verification recorded in the session log.

- 2026-12-15: Added a third isolated synthetic evaluation case for invoice access. Live provider verification remains unrun.

- 2026-12-15: Review claims reject active opposite-mode work with HTTP 409 and schedule no replacement. Verification recorded in the session log.

- 2026-12-15: Background jobs now redact unexpected exception messages, including `ValueError`, before persisting failure status. Verification recorded in the session log below.

- 2026-12-15: Background memory reviews and comparisons fail explicitly when the memory client is missing, before persisting a review. Backend pytest **47 passed**, frontend Vitest **325 passed**, frontend build **PASS**. No provider requests were made.

- 2026-12-15: Memory Lab rejects matching missing or blank candidate, provider, and model identities in its guardrails. Backend pytest **43 passed**, frontend Vitest **325 passed**, frontend build **PASS**. No provider requests were made.

- Date: 2026-11-13
- Latest verified checkpoint: same-tab and cross-tab review-job recovery preserve the backend-owned memory/baseline mode and reject results from the other mode.
- Latest checks: frontend focused active-discovery tests **2 passed**; full frontend suite **325 passed across 5 files**; frontend build **PASS**; backend pytest **34 passed**. No provider requests were made.
- Phase: G0–G5 MVP gates complete; the evolved judge demo and review-mode recovery were exercised against a restarted local API.
- Implementation: The retain → recall → validate → review → feedback → supersede → ablate loop is verified locally against real Hindsight and Gemini. `CODEDNA_DEMO_SCENE=evolved` leaves `DEC-0103` active and `DEC-0042` superseded.
- Git: `main` is initialized, connected to GitHub, and verified checkpoints are pushed without rewriting published history.

## Working

- The three authoritative initial documents are present and readable.
- Python 3.12.0, Git 2.51.0, Node 24.14.0, and npm 11.21.0 are available.
- Bootstrap commit `b770321` is present on `origin/main`.
- Native dependencies installed in ignored `.venv`: Hindsight all-in-one/API/client 1.1.0, SQLAlchemy 2.0.55, Pydantic 2.14.1, python-dotenv 1.2.4, and pytest 9.1.1.
- Minimal SQLite provenance models, deterministic synthetic fixtures, source validation, backend-owned bank selection, and three-operation smoke CLI are implemented.
- Six focused provenance tests pass.
- The CLI reports an unavailable Hindsight service as structured failure with exit code 2.
- The official in-process Hindsight server starts on Windows with embedded pg0, reports API 1.1.0, and shuts down cleanly with the extended cleanup timeout.
- Real retain and differently worded recall resolved one returned fact/chunk to `decision-DEC-0042`, active `DEC-0042`, and synthetic source PR #42.
- A fresh process recalled the same fact and chunk without retaining again, proving pg0 persistence across server restart.
- The `analytics-service` bank returned no results for the same query, and reingestion retained exactly one document with no duplicate results.
- Unified diffs are bounded and parsed with `unidiff`; unsafe paths, binary/malformed input, and non-added line citations fail closed.
- Review runs/findings/evidence are persisted in SQLite, and FastAPI exposes repository, PR, decision, review, and evidence read contracts.
- A real paired PR #87 run produced a memory-backed line-18 finding citing validated `DEC-0042`; the independent baseline contained no team-policy category or evidence IDs.
- React/Vite Review Workspace loads live repository/PR data, renders the changed lines, runs memory or baseline reviews, links findings to lines, and opens validated decision provenance.
- Team DNA renders the backend's active decision, authority, rationale, and source PR.
- Finding feedback is stored durably and remains nonbinding; an ordinary review action cannot promote itself to policy.
- An explicit demo-maintainer supersession retained `DEC-0103`, preserved superseded `DEC-0042`, and a later PR #120 review cited only the new active rule.
- The Memory Lab runs paired same-PR/same-model reviews, persists both, and reports deterministic contamination/provenance checks.
- The guarded reset deleted only the two CodeDNA demo banks and designated demo database, then restored deterministic fixtures.
- A clean-state CLI evaluation and a live browser evaluation both passed all six guardrails.
- Review Workspace and Memory Lab both queue persisted background jobs and poll explicit stages.
- The evolved judge scene is idempotent: `DEC-0103` stays the active shipping rule, and Analytics Service keeps UTC decision `DEC-0211`.
- API startup reconciles stale queued/running jobs to explicit failed state, health reports the count, and the UI explains that a new review is required for a safe retry.
- The evaluation set has eight distinct repository cases; Acme shipping and Analytics timestamp cases have recorded live comparisons, while six later fixtures remain pending live provider verification. Analytics PR #29 omits the expected answer and retrieves only validated `DEC-0211` from source PR #11 in its own bank.
- Memory Lab restores the latest completed comparison for the selected PR after refresh from persisted SQLite runs, without posting a job or calling Hindsight/Gemini again.
- Review evidence and feedback now preserve keyboard position: focus enters each surface, returns to its trigger on close, and the feedback dialog contains Tab navigation plus Escape dismissal.
- Review and Memory Lab progress now use one persistent polite/atomic live region per page; duplicate visible status text is hidden from accessibility APIs, and comparison stages use comparison-specific wording.
- Finding location controls now select the cited file and move focus to the validated changed line; line-less findings fall back to the diff region, and manual file selection/new runs clear stale targets.
- Review Workspace and Memory Lab now preserve the current opaque job ID for the browser tab and resume polling that same backend job after refresh without posting another review/comparison.
- Review and comparison polling now survives up to three consecutive transient network/server failures with bounded 1/2/4-second backoff and an accessible reconnecting status; successful polling resumes the existing job without another POST.
- A confirmed missing active job now clears its stale per-tab locator and restores the latest persisted same-PR review/comparison when available, without creating or replaying work.
- After bounded polling is exhausted, both pages preserve the active locator and offer a same-job `Check again` action that performs status GETs only.
- Review Workspace and Memory Lab expose a collapsed active-job disclosure with only the validated job ID and human-readable status, and remove it at terminal completion.
- With no per-tab locator, both pages now discover the newest backend-owned queued/running job for the same PR and kind, save its validated ID, and resume polling without a POST.
- Review and comparison creation now serialize the same-PR claim, reuse queued/running work, and schedule a background task only for the caller that created the job.
- Review Workspace and Memory Lab now preserve the creation response's `reused` flag and announce reattachment before polling, distinguishing existing provider work from a newly scheduled call.
- Active review/comparison diagnostics now carry backend-owned UTC creation/update timestamps through creation, discovery, and polling; the UI rejects malformed values and shows age with exact local time.
- Review Workspace and Memory Lab now show an accessible warning after three minutes without a persisted job update; it conservatively keeps observing the same job and starts no retry/provider work.
- Repository overview now shows repository-scoped queued/running review and comparison jobs with PR links and sanitized diagnostics from one read-only request; no job result polling, creation POST, or provider call is triggered.
- While rows remain active, the overview refreshes only that repository-scoped summary every five seconds and stops automatically when the response is empty, unavailable, navigated away, or unmounted.
- A single polite/atomic status now announces when previously visible active work is no longer running and directs assistive-technology users to inspect the saved result or failure; initial empty state stays silent.
- Transient overview-summary failures now retry at most three times after 1/2/4 seconds, keep existing rows visible while reconnecting, and stop without polling a job result or creating work.
- After overview-summary recovery is exhausted, an explicit `Check active work again` button starts a fresh bounded read-only cycle and disappears on success.
- Manual summary retry now restores focus to the resulting Active work heading, the overview heading for an empty result, or the recreated retry action after another failure.
- Active work now displays a localized, machine-readable `Last checked` time set only after a successful repository-summary response.
- Successful empty summaries now render a compact `No active work` card with its check time rather than leaving monitoring state implicit.
- `No active work` now offers a summary-only refresh that can discover newly queued work from another tab, focus it, and resume normal read-only monitoring.
- Repository summary timers now pause while the document is hidden and resume with one immediate read-only check when visibility returns.
- Memory Lab now reads both held-out cases from a backend-owned SQLite contract, including repository/source/candidate/active-decision metadata, latest stored guardrail results, and direct candidate-selection links.
- Evaluation-catalog reads now recover from transient failures with bounded retries and an explicit GET-only retry action that preserves keyboard position.
- A successfully loaded fixture catalog can now be refreshed through the same GET-only boundary; failed refreshes retain last-known-good case navigation.
- A completed local comparison now refreshes the fixture catalog automatically through one GET-only recovery cycle, without moving focus or creating more provider work.
- Memory Lab's persistent live region announces a selected fixture's automatic stored-result change only when its job, outcome, count, or timestamp changed; unchanged refreshes do not create a second announcement.
- The fixture catalog now displays a parseable localized `Last checked` time set only by a successful response; failed refreshes retain the previous successful observation time.
- The fixture region now exposes initial and refresh activity with `aria-busy`; refresh keeps trusted rows/check time present and uses distinct visible refreshing text.
- Exhausted catalog refreshes explicitly label retained rows as last-known-good with their successful check time; initial failures with no trusted data do not claim a fallback.
- Each fixture's latest stored result now shows its frontend-validated opaque comparison job ID for correlation with persisted background work.
- Each stored comparison update time now uses semantic `time` markup with the API client's normalized ISO UTC value while retaining localized display text.
- Each stored fixture result now states `Passed` or `Needs attention` from its validated pass Boolean beside the guardrail count.
- Automatic stored-result announcements now include the explicit outcome before the exact guardrail count.
- Repeated fixture navigation links now expose repository- and held-out-PR-specific accessible names while retaining concise visible labels.
- The selected fixture link now uses the specific `aria-current="page"` state; unselected links omit it.
- Memory Lab now enables comparison creation only after active/latest persisted recovery has finished for the exact selected PR; controlled async gates verify the barrier and the reused-work announcement without wall-clock timing.
- Review Workspace now enforces the same exact-PR recovery barrier and uses deterministic async gates for both the no-POST readiness check and reused-review announcement.
- Review Workspace now exposes the combined pull-request load and persisted recovery boundary as one named `aria-busy` region; its existing live region remains the only status announcement.
- Memory Lab now exposes comparison-control load/recovery as a named `aria-busy` region independent from the fixture catalog's existing busy state; its existing live region remains the only matching status announcement.
- Initial persisted-recovery failures now leave both run workspaces settled with task-specific alerts, truthful zero-provider-work wording, dependency-aware next steps, and usable normally gated creation controls.
- Review Workspace and Memory Lab now offer task-specific GET-only saved-recovery retries that restore persisted results after a transient failure without a creation POST.
- Manual saved-recovery retries now preserve keyboard position by focusing restored result headings, recreated retry actions after repeated failure, or the named workspace after an empty success.
- Empty successful saved-recovery retries now emit one polite task-specific outcome that confirms no persisted result was found and no provider work started; active reattachment and restored results remain distinct.
- Global Hindsight health remains current after first readiness through 30-second visible-tab checks; starting/unavailable/error states retain two-second checks, hidden tabs issue none, and visibility return reconciles immediately.
- The dependency indicator now shows a localized semantic timestamp for the latest successful health response; failed reads preserve it, while the live region contains only the controlled dependency state label.
- Application-health request failures now preserve the last successful health payload/time but set an explicit read-failure state, force memory work unavailable, and display `Memory status unknown`; a successful response that reports Hindsight unavailable remains separately labeled `Memory unavailable`.
- Consecutive application-health request failures now back off at 2/4/8/16/30 seconds with a 30-second cap; success resets the sequence, while visibility return still triggers an immediate read-only reconciliation.
- An unknown memory state now offers `Check health again`; the single-flight read cancels pending backoff, disables its control while pending, and returns focus to the persistent result status without starting provider work.
- Application-health reads now abort after 10 seconds; timeout enters the same unknown/backoff state, releases the single-flight/manual retry guard, preserves prior successful evidence, and cleanup aborts an outstanding read.
- Read-only review/comparison status, active-job discovery, latest-result recovery, and repository active-summary requests now abort after 10 seconds. Status timeout enters the existing transient reconnect loop for the same locator; saved recovery remains actionable and issues no POST.
- Review and comparison creation responses now time out after 10 seconds without replay: three bounded active-claim GETs reattach a visible backend job, while an unresolved claim clears exact-PR readiness and disables another creation attempt until reconciliation.
- Unresolved creation uncertainty now exposes an exact-PR/kind `Check creation status` action. It checks active work and then the latest persisted result through GET only, keeps creation disabled after read failure, and restores deterministic keyboard focus after resolution.
- Review Workspace now labels latest-result recovery as `Latest saved review restored` across initial load, manual creation-status reconciliation, and missing-job fallback; only a job completion observed through polling says `Review complete`.
- Review Workspace and Memory Lab now display bounded normalized persisted review run IDs in their result summaries. Invalid/overlong IDs are omitted, and the identifiers remain outside live regions and authorization decisions.
- Memory Lab now rejects optional evaluation-level run-ID metadata unless each present ID is valid and matches its nested memory/baseline run. An active completed job with contradictory metadata surfaces a terminal missing-result error and renders no guardrails or misleading ID.
- Memory Lab latest-result recovery now treats only an explicit null comparison as empty. A present result that fails correlation validation surfaces a task-specific integrity alert; manual creation-status reconciliation remains fail-closed, focused, and GET-only.
- Review Workspace latest-result recovery now treats only an explicit null review as empty. A present result must be an object with a valid bounded run ID; otherwise initial/manual recovery surfaces a task-specific integrity alert and renders no findings.
- Completed active-review jobs now pass the same bounded run-ID integrity check. Failure is terminal, clears the active locator, renders no findings, and performs no latest-result fallback or replacement POST.
- Every Memory Lab comparison now requires valid bounded IDs on both nested persisted runs, independent of optional evaluation metadata. Invalid active/latest/manual payloads render no guardrails; active completion clears its locator and recovery starts no replacement work.
- Completed comparison polling now distinguishes an absent payload from present-but-invalid correlation metadata. Both are terminal and clear the locator, but only the latter reports the specific integrity error.
- Every Memory Lab comparison now requires exact nested roles: the memory slot explicitly declares `memory` and the baseline slot explicitly declares `baseline`. Swapped or missing modes fail closed across active and latest/manual recovery.
- Every Memory Lab comparison now requires both nested runs to report `complete`. Partial, failed, or missing branch status fails closed across active and latest/manual recovery without rendering guardrails or replaying work.
- Memory Lab now rejects a present evaluation pass headline unless it equals the conjunction of its normalized Boolean guardrail checks. Contradictory active/latest/manual payloads render no guardrails and start no replacement work.
- Memory Lab now requires all six backend-defined Boolean guardrails before accepting a comparison. Partial or non-Boolean required sets fail closed across active/latest/manual recovery without rendering incomplete evidence.
- Memory Lab now requires an explicit Boolean overall evaluation outcome. Missing outcomes fail closed across active/latest/manual recovery without rendering an outcome-less comparison.
- Memory Lab now independently compares non-empty nested PR/provider/model identities and requires the matching candidate/model guardrails to be true. Missing or mismatched identities fail closed across active/latest/manual recovery.
- Memory Lab now requires both evaluation run IDs to be present, bounded, and equal their nested persisted run IDs. Missing/invalid/mismatched correlation fails closed across active/latest/manual recovery.
- Memory Lab now requires all seven evaluation counts to be finite non-negative integers matching normalized nested evidence/findings/citations. Missing, invalid, or inconsistent counts fail closed across active/latest/manual recovery.
- Memory Lab now independently recomputes all four evidence/content guardrails from normalized nested evidence and findings. Contradictory source, grounding, baseline-citation, or baseline-policy claims fail closed across active/latest/manual recovery.
- Memory Lab now binds comparison normalization to the PR selected for start, polling, or restoration. Two mutually consistent branches for another candidate fail closed across active/latest/manual recovery.
- Review Workspace now binds active and latest single-review results to the route/request PR. Missing or different result identity fails closed across active/latest/manual recovery.
- Review Workspace now requires explicit terminal completion and valid memory/baseline mode on single-review results. Latest and known-mode jobs must match the requested mode; invalid state fails closed across active/latest/manual recovery.
- Review Workspace now trims provider/model identity and enforces the backend's 80/160-character storage limits on single-review results. Missing, blank, or overlong identity fails closed across active/latest/manual recovery.
- Review Workspace now requires an explicit findings array containing only object entries on completed single-review results. Missing/malformed collections fail closed rather than appearing as a legitimate empty review.
- Review Workspace now validates each finding's required bounded text, line shape, enums, optional suggestion, and evidence-list shape before normalization. Invalid fields no longer become default category/severity/confidence or placeholder text.
- Review Workspace now requires completed single-review elapsed time to be a finite non-negative integer. Missing, negative, fractional, or non-finite timing fails closed instead of rendering misleading telemetry.
- Review Workspace now requires team-convention findings to cite evidence and general findings to remain uncited. Contradictory category/citation semantics fail closed rather than rendering misleading policy provenance.
- Review Workspace now resolves every team citation against non-blank decision IDs in the same result's validated retrieval evidence. Missing, malformed, or unrelated evidence fails closed.
- Review Workspace now requires cited validated evidence to carry non-blank fact/document/decision/source-PR/repository/bank identifiers and a positive source PR number. Incomplete provenance fails closed.
- Review Workspace now rejects cited evidence that disagrees on repository ID, repository slug, or bank ID within one result, including duplicate records for a cited decision.
- Review Workspace now requires cited evidence's shared repository ID to match the repository selected by the current route. Internally consistent off-route evidence fails closed.
- Review Workspace now validates the fetched pull request's ID and authoritative repository ID against the route before displaying its diff or starting any saved/active/latest review recovery read.
- Review Workspace now waits for the selected repository catalog entry and requires cited evidence's shared repository slug to match that API-provided slug across initial, active, and manual recovery.
- Repository catalog ingestion now rejects non-object/malformed rows, unsafe or blank identity fields, and duplicate repository IDs or slugs before they can establish workspace context.
- Full PR ingestion now rejects unsafe identities, non-positive/fractional numbers, blank or oversized titles, non-string/oversized descriptions, diffs above 100,000 UTF-8 bytes, and malformed optional creation timestamps before display or recovery.
- Full PR ingestion now also rejects empty, binary, addition-free, unsafe-path, over-30-file, missing-header/hunk, malformed-header, and hunk-count-inconsistent unified diffs before the display splitter.
- Repository PR catalogs now reject malformed rows, unsafe IDs, invalid numbers/titles/timestamps, and duplicate IDs or PR numbers as a whole; Memory Lab clears stale selection before loading and performs no recovery on invalid catalogs.
- Repository decision catalogs now require route-matching repository identity, safe unique decision IDs, bounded policy text, lifecycle/authority enums, source PR provenance, object scope, and valid non-self supersession before Team DNA selection or detail reads.
- Review evidence details now require exact run correlation, route-bound decision/source provenance, unique IDs, and exact equality with the review's validated citation set before the evidence panel can render source links.
- Standalone decision detail and lineage now require requested ID/repository correlation, strict memory metadata, unique ordered predecessor links, nondecreasing effective time, and at most one active policy before evolution content renders.
- Repository summaries now require route identity, bounded repository fields, non-negative integer counts, a valid decision subtotal/Hindsight state, and exact correlation with validated PR/decision catalogs before Overview aggregate rendering; Team DNA derives safe lifecycle counts when summary validation fails.
- Evaluation fixtures now fail closed as one catalog unless every row has safe distinct source/candidate identity, active decision provenance, an optional internally consistent six-guardrail result, and collection-unique candidate/job identity; malformed refreshes cannot replace last-known-good rows.
- Repository active-work summaries now fail closed as one catalog unless every row matches the requested repository, has valid bounded PR/job/stage/timestamp state, and preserves unique job, PR-kind claim, and PR-number identity.
- Application-health responses now fail closed unless healthy app status, memory configuration, Hindsight state, and a safe interrupted-job count form one complete consistent contract; invalid reads preserve only prior trusted observation and close the memory gate.
- Same-PR active-job discovery now requires exact requested PR/kind correlation and either a fully explicit empty state or a valid queued/running locator with safe stage and chronological timestamps before browser persistence or polling.
- Review/comparison creation responses now repeat backend-owned PR/kind identity and are accepted only with a valid job ID, Boolean reuse flag, active status, safe stage, and chronological timestamps. Rejected responses reconcile through exact-PR/kind GETs and cannot seed session storage, wrong-ID polling, or a replacement POST.
- Individual review/comparison status responses now repeat job/PR/kind identity and are rejected before progress or results unless identity, status, stage, timestamps, and failure-code state form one valid envelope. Rejected terminal envelopes clear the saved locator and cannot render nested content, read latest-result fallback, or create work.
- Successive status polls now preserve one job's creation timestamp, reject decreasing update time or status rank, and require a strictly newer update timestamp when status or stage changes. Regressed observations are rejected before callbacks and cannot replay work.
- Creation and active-discovery timestamps now become the first status poll's trusted floor; a first observation cannot change creation time or report an older update. Same-job manual retry carries its last accepted timing into the new poll loop.
- Per-tab active-job recovery now stores a versioned JSON locator containing the validated opaque ID and trusted timing. Same-tab refresh restores that floor directly, accepted polls advance it, malformed records fail closed, and valid legacy ID-only state remains recoverable.

## In Progress

- No implementation slice is currently in progress. The latest cross-tab review-mode recovery checkpoint is complete.

## Blocked

- No implementation blocker. After the previous listeners were absent, the local API was intentionally restarted with `CODEDNA_HINDSIGHT_AUTOSTART=0`; saved reviews/comparisons and citation inspection remain usable, while new memory calls require a deliberate provider-enabled restart.

## Known Limitations

- Docker is not installed; G1 uses officially supported native Windows Hindsight with embedded pg0.
- The schema currently uses controlled `create_all` initialization for the isolated spike; migrations are deferred until G2.
- Gemini availability is externally rate-limited: startup probes intermittently returned `503 UNAVAILABLE` during otherwise successful runs.
- Gemini free tier reported a zero cached-content storage-token limit. Hindsight logged the failure and completed via uncached fallback; this adds noise and may increase latency.
- The standalone Gemini-backed Hindsight process did not bind its HTTP listener on this Windows host. G1 therefore uses the official in-process server, which was verified.
- First execution downloads and loads local embedding/reranker assets and is materially slower than later runs.
- Review and comparison jobs are asynchronous and observable. The pull-request page restores its latest completed memory review after refresh. An API crash interrupts active work; the next startup marks that job failed rather than automatically replaying potentially duplicated provider work.
- The baseline model reported a generic missing-`where` concern on the intentionally abbreviated synthetic Prisma fixture. It was persisted honestly and did not receive team-policy authority.
- The authorization model is a narrow demo boundary (`demo-maintainer`), not production authentication or role-based access control.
- The feedback UI exposes accept and dismiss. The evolution page shows the supersession timeline. A free-text correction flow is still limited.
- The backend-owned evaluation registry now defines eight synthetic held-out cases. The original Acme and Analytics cases have historical live 6/6 guardrail results; the six later cases have offline fixture checks, and live provider verification remains pending. These small, case-specific results are not generalized accuracy claims.
- A same-tab refresh prioritizes its session-stored locator. Closing the tab discards that local copy, but the next tab can rediscover the newest same-PR active job from SQLite; completed results still restore normally.
- A polished recorded video and hackathon portal submission are external presentation actions and are not created or submitted automatically.

## Next Action

Keep the demo services stopped between sessions; start them with the documented local commands when interactive verification is needed. Durable workers remain deferred until deployment/runtime requirements are chosen.

## Session Log

### 2026-12-21 — Correct demo reset bank count

- Goal: Reconcile the G5 roadmap and observed-state summary with the eight-bank reset registry.
- Implemented: Updated the two remaining current-state references that still described only two evaluation banks.
- Checks: Confirmed `DEMO_BANKS` contains eight entries and `EVALUATION_CASE_SPECS` contains eight cases; `git diff --check` passed. No backend/frontend code changed, and no provider calls were made.
- Next: Verify additional fixture comparisons only when providers are deliberately enabled.

### 2026-12-21 — Reconcile evaluation breadth and verification status

- Goal: Align current evaluation summaries with the backend registry and later fixture additions.
- Implemented: Updated the current state, architecture, README summary, and Memory Lab feature documentation to distinguish eight isolated synthetic cases from the two cases with recorded live provider results. The six later cases remain explicitly pending live verification.
- Checks: `backend: ..\\.venv\\Scripts\\python.exe -m pytest -q` passed; `frontend: npm test` passed (361 tests across 5 files); `frontend: npm run build` passed. The local API was not responding during this check, so no live catalog/provider claim was made.
- Next: Run authorized live comparisons for additional fixtures when local providers are deliberately enabled.

### 2026-11-13 — No new implementation slice selected

- Goal: Inspect for the next safe reliability improvement after review-job mode recovery.
- Observed: Git tree was clean; local API and frontend listeners were stopped. Startup recovery already marks interrupted jobs failed without replay.
- Decision: Durable worker implementation remains deferred because it requires a deployment/runtime choice. No code changes or provider calls were made.
- Next: Reassess after an actionable runtime requirement or a newly identified bounded reliability gap.

### 2026-11-13 — Close review-mode tracking follow-up

- Goal: Align progress and roadmap summaries with the already pushed same-tab and cross-tab review-mode implementation.
- Implemented: corrected the top-level state and next action; all implementation changes were previously committed as `dd3b253` and verified with 325 frontend tests, frontend build, and 34 backend tests.
- This session: documentation-only review; repository clean before edit, local API/UI stopped, no code tests rerun.
- Next: select a separately scoped reliability slice when one is identified.

### 2026-11-13 — Reconcile review-mode tracking

- Goal: Bring the living progress and roadmap summaries in line with the pushed cross-tab mode-validation implementation and test results.
- Files: `PROGRESS.md`, `ROADMAP.md`.
- Implemented: replaced obsolete failed/intermediate run notes in the top-level state with the final verified counts and advanced the next action to durable-worker restart review.
- Checks: documentation-only change; `git diff --check` passed; tracked secret scan found no credential-shaped values. Application health endpoints were unavailable when inspected.
- Next: review durable-worker recovery and restart behavior before expanding observability.

### 2026-11-12 — Timing-preserving refresh locators

- Goal: Keep the trusted job-timing floor across a same-tab refresh instead of resuming from an opaque ID with no temporal context.
- Files: `frontend/src/activeJobs.ts`, `frontend/src/pages/ReviewPage.tsx`, `frontend/src/pages/MemoryLabPage.tsx`, `frontend/src/ui.test.tsx`, and living documentation.
- Implemented: session storage now uses a versioned JSON locator with a bounded job ID and either a complete chronological timestamp pair or no timing. Creation/discovery persists trusted timing, each accepted status callback advances it, refresh passes it back into the first-poll validator, and terminal cleanup removes both current and legacy keys. Malformed records are removed; valid legacy ID-only values still resume without fabricated timing.
- Focused check: `npm --prefix frontend test -- --run -t "timing-preserving refresh locator|persists validated active-discovery timing"` → **2 passed, 321 skipped**. The cases prove discovery timing is stored before completion and a refreshed ID/timing locator rejects an older first status without discovery, fallback, POST, or rendered result.
- Regression checks: `.venv\Scripts\python.exe -m pytest backend\tests -q` → **34 passed**; `npm --prefix frontend test -- --run --pool=vmThreads --maxWorkers=1 --isolate=false` → **323 passed across 5 files**; `npm --prefix frontend run build` → **PASS**, 40 modules, 349.88 kB JavaScript and 16.43 kB CSS before gzip. No provider call was made.

### 2026-11-13 — Persist review mode in refresh locator

- Goal: Ensure a refreshed review continues validating against the mode selected when the background job was created.
- Files: `frontend/src/activeJobs.ts`, `frontend/src/pages/ReviewPage.tsx`, `frontend/src/ui.test.tsx`, `ARCHITECTURE.md`, `README.md`, `ROADMAP.md`, and `docs/features/background-review-jobs.md`.
- Implemented: validated per-tab review locators now carry `memory` or `baseline`; initial refresh polling and manual same-job retry use that saved mode. Comparison locators reject review-only metadata. A regression verifies a baseline locator rejects a memory result and makes no fallback or POST.
- Checks: focused test → **1 passed, 303 skipped**; frontend build → **PASS**, 40 modules; backend pytest → **34 passed**. Full deterministic frontend suite → **322 passed, 2 failed** on existing fixture-catalog focus assertions. API and UI were not running when checked. No Hindsight/provider calls were made.
- Next: Carry the authoritative review mode in active-job discovery, then fix or isolate the flaky focus assertions.
- Live check: the already running autostart-disabled API returned `ok`, configured memory truthfully `unavailable`, and zero interrupted jobs; Vite hot reload served the UI with HTTP 200.
- Next: include expected review mode in the versioned locator and enforce it on recovered completion.

### 2026-11-12 — First-poll locator timing floor

- Goal: Prevent a stale first status response from predating the creation or active-discovery response that supplied the accepted job locator.
- Files: `frontend/src/api.ts`, `frontend/src/pages/ReviewPage.tsx`, `frontend/src/pages/MemoryLabPage.tsx`, `frontend/src/ui.test.tsx`, and living documentation.
- Implemented: review and comparison polling accept initial trusted timing. The first status read must preserve a supplied creation timestamp and meet or exceed its supplied update timestamp before any callback or result handling. Creation, active discovery, and manual same-job retry all provide that floor; saved ID-only refresh remains explicitly outside this slice.
- Focused check: `npm --prefix frontend test -- --run -t "predates its (discovered locator|creation response)|monotonic queued"` → **3 passed, 318 skipped**. Cases cover accepted monotonic progress, an older first review observation after discovery, and an older first comparison observation after creation.
- Regression checks: `.venv\Scripts\python.exe -m pytest backend\tests -q` → **34 passed**; `npm --prefix frontend run build` → **PASS**, 40 modules, 348.74 kB JavaScript and 16.43 kB CSS before gzip. Two default-pool full frontend runs each reached **320 passed, 1 failed** on the pre-existing fixture-catalog retry focus timing assertion; its focused rerun passed. The deterministic serial command `npm --prefix frontend test -- --run --pool=vmThreads --maxWorkers=1 --isolate=false` → **321 passed across 5 files**.
- Live check: both listeners were absent at inspection. The API and Vite UI were restarted from the pinned project commands; health returned `ok`, configured memory truthfully `unavailable`, zero interrupted jobs, PR #87 review discovery empty, and the UI HTTP 200. No provider request was started.
- Next: persist the validated timing floor with the per-tab locator so direct refresh recovery does not lose it.

### 2026-11-12 — Monotonic background-job polling

- Goal: Prevent a stale or out-of-order response for the same job from moving visible progress backward or accepting a result after contradictory persisted timing.
- Files: `frontend/src/api.ts`, `frontend/src/ui.test.tsx`, and living documentation.
- Implemented: polling retains the last accepted status, stage, creation time, and update time. Later observations must preserve creation time, keep update time and queued/running/terminal rank monotonic, and use a strictly later update time for any status or stage change. A violation raises the existing terminal status-integrity error before stage/timing/result callbacks, clears the locator, and performs no fallback or POST.
- Focused check: `npm --prefix frontend test -- --run -t "monotonic queued|status regression|update-time regression"` → **3 passed, 316 skipped**. Cases cover queued → running → complete acceptance, running → queued rejection, and changed-stage/decreasing-time rejection for both review and comparison paths.
- Full checks: `.venv\Scripts\python.exe -m pytest backend\tests -q` → **34 passed**; `npm --prefix frontend test -- --run` → **319 passed across 5 files**; `npm --prefix frontend run build` → **PASS**, 40 modules, 348.34 kB JavaScript and 16.43 kB CSS before gzip. No provider call was made.
- Live check: the existing autostart-disabled API returned `ok`, configured memory truthfully `unavailable`, and zero interrupted jobs; the Vite UI returned HTTP 200. No process restart or provider request was needed.
- Next: compare the first status read against the already accepted creation/discovery timestamp floor.

### 2026-11-12 — Correlated background-job status envelopes

- Goal: Prevent a wrong-job, wrong-PR, wrong-kind, or contradictory status response from changing progress, clearing diagnostics, or rendering a nested result.
- Files: `backend/src/codedna_memory/api.py`, `backend/tests/test_judge_demo.py`, `frontend/src/api.ts`, `frontend/src/ui.test.tsx`, and living documentation.
- Implemented: the status endpoint now repeats the stored PR ID alongside job ID and kind. Polling validates exact requested identity, one of four persisted statuses, a safe bounded stage, parseable chronological timestamps, null errors for nonfailed state, `complete`/`failed` stage consistency, and a bounded safe failure code before invoking stage/timing callbacks or accepting terminal content. An invalid envelope raises a terminal integrity error, clears its locator, and performs no latest-result fallback or replacement POST.
- Focused checks: backend route contract **11 passed**; frontend status/reattachment cases **12 passed**. Cases cover cross-job, cross-PR, cross-kind, unknown status, unsafe/contradictory stage, reversed timestamps, contradictory success error, valid sanitized failure, and both valid review/comparison reattachment paths.
- Full checks: `.venv\Scripts\python.exe -m pytest backend\tests -q` → **34 passed**; `npm --prefix frontend test -- --run` → **316 passed across 5 files**; `npm --prefix frontend run build` → **PASS**, 40 modules, 347.89 kB JavaScript and 16.43 kB CSS before gzip. No provider call was made.
- Live check: after confirming both PR #87 job kinds were inactive, the first restart attempt with system Python exited with `ModuleNotFoundError: codedna_memory`. The API was immediately restored with the pinned `.venv` interpreter and `CODEDNA_HINDSIGHT_AUTOSTART=0`; health returned configured/unavailable with zero interrupted jobs, exact-PR review discovery returned the complete empty contract, and Review Workspace returned HTTP 200. A read-only lookup of stored comparison `job-227bd332a40b4152` returned exact PR #87/comparison identity, complete/complete state, null error, and chronological UTC timestamps. No job or provider request was started.
- Next: enforce monotonic status and update-time progression across repeated polls of one job.

### 2026-11-12 — Correlated job-creation responses

- Goal: Prevent a malformed or cross-request creation response from becoming a persisted browser locator or wrong-job poll.
- Files: `backend/src/codedna_memory/api.py`, `backend/tests/test_judge_demo.py`, `frontend/src/api.ts`, `frontend/src/ui.test.tsx`, and living documentation.
- Implemented: both queue endpoints now repeat backend-owned `pr_id` and `kind`. The client requires exact PR/kind correlation plus a bounded job ID, Boolean `reused`, queued/running status, safe bounded stage, and parseable chronological timestamps. Any invalid response is treated as an ambiguous accepted request: the client performs only bounded exact-PR/kind active-claim GETs, reattaches a valid claim, and otherwise keeps creation uncertain without polling the untrusted ID or sending another POST.
- Focused checks: backend queue contract **11 passed**; frontend creation/correlation and affected catalog cases **10 passed**. The initial focused run exposed missing poll gates in two new announcement tests; deterministic gates and a valid comparison fixture corrected the tests. The first full frontend run then exposed hard-coded PR identity in the mock creation contract for held-out PR #120; deriving mock identity from the request path corrected that regression.
- Full checks: `.venv\Scripts\python.exe -m pytest backend\tests -q` → **34 passed**; `npm --prefix frontend test -- --run` → **306 passed across 5 files**; `npm --prefix frontend run build` → **PASS**, 40 modules, 347.07 kB JavaScript and 16.43 kB CSS before gzip. No provider call was made.
- Live check: the existing local API returned healthy/configured with Hindsight intentionally unavailable and zero interrupted jobs; Review Workspace returned HTTP 200. Creation was not invoked against the live provider-disabled process.
- Next: correlate individual status envelopes to job, PR, and kind before accepting progress or terminal results.

### 2026-11-12 — Correlated same-PR active discovery

- Goal: Prevent malformed or cross-request discovery data from becoming a persisted active-job locator after tab/session loss or creation reconciliation.
- Implemented: active discovery now requires an object whose PR ID and kind exactly match the request. A present job requires a valid bounded opaque ID, queued/running status, safe bounded stage, and parseable chronological creation/update timestamps. An absent job requires explicit null job/status/stage/timestamps. Rejected responses fail saved recovery before session storage, individual job polling, latest-result fallback, or any provider request.
- Focused check: `npm test -- --run src/ui.test.tsx -t "same-PR active review discovery|cross-kind active comparison discovery|discovers an active (review|comparison)"` → **16 passed, 263 skipped**. Cases cover response shape, PR/kind correlation, job ID, active status, stage grammar, timestamp completeness/order, contradictory empty state, plus valid review/comparison discovery.
- Regression checks: `.venv\Scripts\python.exe -m pytest backend\tests -q` → **34 passed**; `npm test -- --run` → **299 passed across 5 files**; `npm run build` → **PASS**, 40 modules, 346.62 kB JavaScript and 16.43 kB CSS before gzip.
- Live check: both review and comparison discovery endpoints returned the complete accepted empty contract for PR #87, and Review Workspace returned HTTP 200. The autostart-disabled app remained runnable without provider work.
- Provider safety: discovery and tests are GET-only/injected; invalid data produces zero individual status/latest-result/creation requests and no Hindsight/Gemini call.
- Next: validate review/comparison creation responses before persisting their returned locators.

### 2026-11-12 — Fail-closed health contract

- Goal: Prevent a structurally successful but malformed dependency response from opening the memory gate or producing an untrusted interrupted-job notice.
- Implemented: health normalization now requires an object with exact `status: ok`, explicit configured/unconfigured memory state, starting/ready/unavailable Hindsight state, and a finite non-negative safe-integer interrupted-job count. Unconfigured memory may only report Hindsight unavailable. Any partial, contradictory, unknown, fractional, negative, or unsafe value rejects the full response through the existing `Memory status unknown` path, closes the effective memory gate, and preserves only the last trusted payload/time.
- Focused check: `npm test -- --run src/ui.test.tsx src/workspace.test.tsx -t "health|interrupted jobs|unconfigured and unavailable"` → **22 passed, 248 skipped**. Cases cover valid configured/unavailable and unconfigured/unavailable state, response shape, app/memory/dependency enums, cross-field contradiction, interrupted-count completeness/integer/range, retry/backoff, timeout, visibility, focus, and restart notice behavior.
- Regression checks: `.venv\Scripts\python.exe -m pytest backend\tests -q` → **34 passed**; `npm test -- --run` → **285 passed across 5 files**; `npm run build` → **PASS**, 40 modules, 346.03 kB JavaScript and 16.43 kB CSS before gzip.
- Live check: `/api/health` returned the complete accepted contract (`ok`, `configured`, `unavailable`, 0 interrupted jobs) and the Vite UI returned HTTP 200. The existing autostart-disabled process remained runnable without a provider request.
- Provider safety: health observation remains a local GET and the tests use injected responses; no Hindsight/Gemini request or paid usage started.
- Next: validate same-PR active-job discovery identity before storing its locator.

### 2026-11-12 — Fail-closed active-work catalog

- Goal: Prevent one malformed, duplicate, or cross-repository background-job row from being silently dropped while Overview presents the remaining work as authoritative.
- Implemented: the repository endpoint now repeats each job's PR-derived repository ID. The frontend requires a direct/wrapped object array; exact route correlation; bounded job, PR, title, and stage identity; positive integer PR numbers; queued/running kind and status; chronological parseable timestamps; unique job IDs and PR-kind claims; and consistent one-to-one PR ID/number/title identity. One violation rejects the full response and uses the existing read-only recovery UI without polling an individual job.
- Focused frontend check: `npm test -- --run src/ui.test.tsx -t "active-work summary|repository active work|wrapped active-work catalog"` → **20 passed, 232 skipped**. Cases cover collection/row shape, direct/wrapped success, repository isolation, job/PR identity, kind/status/stage grammar and bounds, required timestamp chronology, duplicate jobs/claims, and conflicting PR identity.
- Focused backend check: the first command used a nonexistent test selector and **FAILED before collection**; after correcting the selector, `.venv\Scripts\python.exe -m pytest backend\tests\test_judge_demo.py::test_comparison_job_completes_with_injected_clients backend\tests\test_review_jobs.py::test_repository_active_jobs_are_scoped_and_exclude_terminal_work -q` → **2 passed**.
- Regression checks: `.venv\Scripts\python.exe -m pytest backend\tests -q` → **34 passed**; `npm test -- --run` → **272 passed across 5 files**; `npm run build` → **PASS**, 40 modules, 345.70 kB JavaScript and 16.43 kB CSS before gzip.
- Live check: restarted the API with `CODEDNA_HINDSIGHT_AUTOSTART=0`; `/api/health` returned `status: ok`, the read-only Acme active-work endpoint returned 0 rows, and the Vite UI returned HTTP 200. Hindsight remained truthfully `unavailable` and no provider request started.
- Provider safety: the change and checks are local/read-only; no Hindsight/Gemini request or paid usage started.
- Next: validate the application-health contract as one trustworthy dependency-gate response.

### 2026-11-11 — Fail-closed evaluation fixture catalog

- Goal: Prevent a malformed or ambiguous held-out case from being silently dropped while the remaining catalog appears authoritative.
- Implemented: evaluation-case responses now require a direct/wrapped object array. Every row validates bounded repository/source/candidate/decision identity, distinct positive source/candidate PRs, active decision status, and either null stored result or a complete six-guardrail result with integer counts, consistent outcome, valid job ID, and UTC timestamp. Candidate IDs, repository-scoped candidate numbers, and stored job IDs are unique across the full response; one violation rejects the whole refresh while existing last-known-good recovery remains intact.
- Focused check: `npm test -- --run src/ui.test.tsx -t "evaluation fixture catalog|held-out evaluation fixtures"` → **19 passed, 214 skipped**. Cases cover collection/row shape, identity and PR provenance, decision state, stored-result shape/count/outcome/time, and duplicate candidate/job identity, plus the valid two-case catalog.
- Regression checks: `.venv\Scripts\python.exe -m pytest backend\tests -q` → **34 passed**; `npm test -- --run` → **253 passed across 5 files**; `npm run build` → **PASS**, 40 modules, 344.79 kB JavaScript and 16.43 kB CSS before gzip.
- Live check: `/api/health` returned `status: ok`, the catalog returned both distinct synthetic repositories with distinct candidate/job identities and persisted **6/6** results, and `/memory-lab` returned HTTP 200. Hindsight remained truthfully `unavailable`; no provider startup was attempted.
- Provider safety: catalog validation is local and the fetch remains GET-only; no comparison, Hindsight/Gemini call, or paid usage starts.
- Next: make repository active-job summaries fail closed on malformed or ambiguous rows.

### 2026-11-11 — Correlated repository summary

- Goal: Prevent malformed or internally inconsistent repository aggregates from becoming Overview or Team DNA claims.
- Implemented: summary responses now require the requested repository ID, bounded slug/display name, six finite non-negative integer counts, lifecycle subtotal within the decision total, and a known Hindsight state. Overview clears old route state and renders counts only when validated PR/decision catalogs exactly match summary totals. Team DNA uses summary lifecycle totals only when they match its validated decision catalog, otherwise deriving trusted counts locally.
- Focused check: `npm test -- --run src/ui.test.tsx -t "repository summary|overview counts|Team DNA counts"` → **12 passed, 203 skipped**. Cases cover payload/identity/text shape, negative/fractional counts, invalid subtotal/state, PR/decision catalog mismatches, valid rendering, and Team DNA's safe fallback.
- Full checks: `.\.venv\Scripts\python.exe -m pytest backend\tests -q` → **34 passed**; `npm test -- --run` → **235 passed across 5 files**; `npm run build` → **PASS**, 40 modules, 343.87 kB JavaScript and 16.43 kB CSS before gzip.
- Live app: health returned `status=ok` with Hindsight unavailable. Acme's live summary PR/decision/active counts exactly matched its separately fetched catalogs, and Overview returned HTTP 200.
- Provider safety: summary and catalog correlation uses existing read-only local API data and starts no Hindsight/Gemini call or paid usage.
- Next: make the evaluation-case catalog fail closed on malformed or ambiguous fixture identity.

### 2026-11-11 — Correlated policy evolution

- Goal: Prevent standalone decision detail or a malformed lineage chain from replacing route-bound policy history.
- Implemented: decision detail now must match the requested ID/repository, strict policy/source shape, successor grammar, and paired memory document/status contract. Lineage must match the requested ID, contain a nonempty unique route-bound chain with valid decision/source fields, resolve adjacent predecessor links, preserve nondecreasing effective time, and contain at most one terminal active policy. Detail policy/source/successor fields must then equal its lineage item. Evolution clears old state before route reads and renders no history on any failure or contradiction.
- Focused checks: `npm test -- --run src/ui.test.tsx -t "decision detail|decision lineage|decision evolution|wrapped decisions"` → **20 passed, 184 skipped**; `.\.venv\Scripts\python.exe -m pytest backend\tests\test_judge_demo.py -q` → **11 passed**. Invalid cases cover response shape, ID/repository mismatch, memory status/pairing, self-successor, invalid/contradictory detail paired with otherwise valid lineage, empty/non-object/duplicate/missing lineage members, broken predecessor, descending time, and multiple/nonterminal active policies.
- Full checks: `.\.venv\Scripts\python.exe -m pytest backend\tests -q` → **34 passed**; `npm test -- --run` → **224 passed across 5 files**; `npm run build` → **PASS**, 40 modules, 342.84 kB JavaScript and 16.43 kB CSS before gzip.
- Live app: both absent listeners were restarted with Hindsight autostart disabled. The first health probe raced API binding and was refused; the immediate repeat returned `status=ok`, `hindsight=unavailable`, and `interrupted_jobs=0`. `DEC-0103` detail matched its requested ID/repository, its two-item lineage was repository-bound, and the evolution route returned HTTP 200.
- Provider safety: decision detail and lineage remain read-only SQLite/API requests and start no Hindsight/Gemini call or paid usage.
- Next: validate repository-summary identity/count payloads before aggregate claims render.

### 2026-11-11 — Correlated evidence detail

- Goal: Prevent a malformed or cross-context run-evidence response from rendering partial/fabricated source links.
- Implemented: the backend evidence contract now returns the full authoritative decision/source shape. The client binds the response to the displayed persisted run, selected repository, strict decision fields, unique decision IDs, and exact equality with all validated citations in that review. Any missing, extra, duplicate, malformed, off-repository, or wrong-run data rejects the whole response; the evidence panel renders only the integrity alert.
- Focused checks: `npm test -- --run src/ui.test.tsx -t "evidence detail|active and superseded evidence"` → **11 passed, 174 skipped**; `.\.venv\Scripts\python.exe -m pytest backend\tests\test_judge_demo.py -q` → **11 passed**. Cases cover payload/collection shape, run mismatch, repository mismatch, missing/extra/duplicate citations, malformed source provenance, unconfirmed authority, and the valid active/superseded panel.
- Full checks: `.\.venv\Scripts\python.exe -m pytest backend\tests -q` → **34 passed**; `npm test -- --run` → **205 passed across 5 files**; `npm run build` → **PASS**, 40 modules, 342.06 kB JavaScript and 16.43 kB CSS before gzip.
- Live app: the API was cleanly restarted with `CODEDNA_HINDSIGHT_AUTOSTART=0`; health returned `status=ok`, `hindsight=unavailable`, and `interrupted_jobs=0`. PR #87's latest persisted memory run returned one evidence decision with the exact run ID, Acme repository ID, and source PR number; Review Workspace returned HTTP 200.
- Provider safety: evidence inspection remains one read-only SQLite/API request and starts no Hindsight/Gemini call or paid usage.
- Next: validate standalone decision-detail and lineage correlation before evolution content renders.

### 2026-11-11 — Route-bound decision catalog

- Goal: Prevent malformed or off-repository policy rows from driving Team DNA selection and detail reads.
- Implemented: Team DNA clears prior repository selection/detail before loading. Decision-list responses then require a direct/wrapped object array; an authoritative backend `repository_id` matching the route; safe unique decision IDs; bounded non-blank title/rule/rationale; explicit status and authority enums; safe source PR identity with a positive integer number; object scope; and a valid non-self predecessor when present. One invalid row rejects the whole catalog, renders no policy, and starts no detail or provider request.
- Focused checks: `npm test -- --run src/ui.test.tsx -t "decision catalog"` → **13 passed, 162 skipped**; `.\.venv\Scripts\python.exe -m pytest backend\tests\test_judge_demo.py -q` → **10 passed**. Cases cover malformed shape, cross-repository identity, unsafe ID, blank policy text, invalid enums/source/scope, self/dangling supersession, and duplicate ID.
- Full checks: `.\.venv\Scripts\python.exe -m pytest backend\tests -q` → **33 passed**; `npm test -- --run` → **195 passed across 5 files**; `npm run build` → **PASS**, 40 modules, 341.49 kB JavaScript and 16.43 kB CSS before gzip.
- Live app: the API was cleanly restarted with `CODEDNA_HINDSIGHT_AUTOSTART=0`; health returned `status=ok`, `hindsight=unavailable`, and `interrupted_jobs=0`. The Acme decision catalog returned two rows all carrying the requested repository ID, and Team DNA returned HTTP 200.
- Provider safety: decision-catalog validation and repository identity serialization use local API/SQLite data only; they add no Hindsight/Gemini call or paid usage.
- Next: validate evidence-detail run correlation and decision provenance before finding source links render.

### 2026-11-11 — Fail-closed pull-request catalog

- Goal: Prevent malformed or ambiguous repository PR summaries from driving navigation or Memory Lab recovery.
- Implemented: PR-list normalization now requires a direct/wrapped array of object rows, safe bounded IDs, positive integer numbers, bounded non-blank titles, optional parseable timestamps normalized to UTC, and collection-wide unique IDs and PR numbers. Invalid catalogs reject wholly. Memory Lab clears its PRs, selection, recovered marker, and comparison before loading, so a failed catalog cannot preserve or recover stale work.
- Focused check: `npm test -- --run src/ui.test.tsx -t "pull-request catalog"` → **8 passed, 154 skipped**, covering malformed row, unsafe ID, invalid number/title/timestamp, duplicate ID/number, and preloaded Memory Lab comparison recovery. Invalid catalogs produce zero full-PR, job-status, active, latest, or creation requests.
- Full checks: `.\.venv\Scripts\python.exe -m pytest backend\tests -q` → **33 passed**; `npm test -- --run` → **182 passed across 5 files**; `npm run build` → **PASS**, 40 modules, 340.07 kB JavaScript and 16.43 kB CSS before gzip.
- Live app: the local autostart-disabled API and Vite listeners remained available after restart reconciliation; `GET /api/health` returned `status=ok`, `hindsight=unavailable`, and `interrupted_jobs=0`, while the Memory Lab route returned HTTP 200. No provider request was started.
- Provider safety: PR-catalog validation is local and blocks downstream work; it adds no Hindsight/Gemini call or paid usage.
- Next: validate decision collections and evidence-detail records before policy content renders.

### 2026-11-11 — Fail-closed display diff grammar

- Goal: Prevent malformed or unsafe diff text from entering the permissive visual splitter even when its payload type and byte size are valid.
- Implemented: a display-side unified-diff validator now enforces nonempty text changes, rejects binary markers, caps files at 30, validates old/new headers and both paths, requires hunks with valid headers, reconciles declared source/target counts, and requires at least one added line. Full PR normalization runs it before rendering or any review recovery.
- Focused check: `npm test -- --run src/diffFiles.test.ts src/ui.test.tsx -t "complete hunk counts|unsafe, binary|pull request with"` → **17 passed, 141 skipped across 2 files**. Product cases cover malformed hunk counts, unsafe paths, and binary diffs with preloaded saved state; parser cases also cover asymmetric unsafe paths and addition-free diffs.
- Fixture correction: the shared PR #87 UI hunk header was corrected from inconsistent `-16,3 +16,4` counts to the actual two-source/two-target lines; the cited added line remains line 17.
- Full checks: `.\.venv\Scripts\python.exe -m pytest backend\tests -q` → **33 passed**; `npm test -- --run` → **174 passed across 5 files**; `npm run build` → **PASS**, 40 modules, 339.39 kB JavaScript and 16.43 kB CSS before gzip.
- Live app: `GET /api/health` returned `status=ok`, `hindsight=unavailable`, and `interrupted_jobs=0`; the stored PR #87 payload returned a 584-character diff and its Review Workspace route returned HTTP 200. No review or provider request was started.
- Provider safety: diff validation is local and blocks downstream work; it adds no Hindsight/Gemini call or paid usage.
- Next: validate repository-scoped PR summary collections before their values drive navigation.

### 2026-11-11 — Validated pull-request payload

- Goal: Prevent malformed or oversized PR metadata/diff payloads from rendering or unlocking review recovery.
- Implemented: full PR normalization now requires object shape; bounded safe PR/repository IDs; a positive integer PR number; a bounded non-blank title; a string description capped at 20,000 characters; a string diff capped at the backend parser's 100,000 UTF-8-byte limit; and an optional parseable timestamp normalized to UTC. Failure renders no PR, keeps creation disabled, and blocks saved/status/active/latest reads.
- Focused check: `npm test -- --run src/ui.test.tsx -t "pull request with"` → **12 passed, 139 skipped**, covering non-object shape; unsafe IDs; non-positive/fractional numbers; blank/oversized title; non-string/oversized description; non-string/oversized diff; and invalid timestamp with preloaded saved state.
- Full checks: `.\.venv\Scripts\python.exe -m pytest backend\tests -q` → **33 passed**; `npm test -- --run` → **169 passed across 5 files**; `npm run build` → **PASS**, 40 modules, 338.02 kB JavaScript and 16.43 kB CSS before gzip.
- Live app: `GET /api/health` returned `status=ok`, `hindsight=unavailable`, and `interrupted_jobs=0`; Review Workspace returned HTTP 200 through the existing autostart-disabled processes.
- Provider safety: payload validation is local and blocks downstream work; it adds no Hindsight/Gemini call or paid usage.
- Next: validate unified-diff grammar before handing a PR diff to the display splitter.

### 2026-11-11 — Fail-closed repository catalog

- Goal: Prevent malformed or ambiguous repository catalog rows from selecting a Review Workspace trust context.
- Implemented: catalog normalization now requires an array (direct or wrapped), object-only rows, safe bounded repository IDs, lowercase hyphenated bounded slugs, bounded non-blank display names, and collection-wide unique IDs and slugs. Any violation rejects the entire catalog; Review Workspace renders no PR and performs no PR, saved-job, active, latest, or creation request.
- Focused check: `npm test -- --run src/ui.test.tsx -t "repository catalog with"` → **3 passed, 136 skipped**, covering malformed identity, duplicate ID, and duplicate slug with a preloaded saved locator/result.
- Full checks: `.\.venv\Scripts\python.exe -m pytest backend\tests -q` → **33 passed**; `npm test -- --run` → **157 passed across 5 files**; `npm run build` → **PASS**, 40 modules, 337.56 kB JavaScript and 16.43 kB CSS before gzip.
- Live app: `GET /api/health` returned `status=ok`, `hindsight=unavailable`, and `interrupted_jobs=0`; Review Workspace returned HTTP 200 through the existing autostart-disabled processes.
- Provider safety: catalog validation is local and blocks downstream work on invalid context; it adds no Hindsight/Gemini call or paid usage.
- Next: validate the remaining pull-request fields before rendering title, description, or diff content.

### 2026-11-11 — Catalog-bound evidence slug

- Goal: Prevent cited evidence with a stale or fabricated repository slug from grounding a finding even when its repository ID matches the route.
- Implemented: the selected repository's API-catalog slug now crosses every single-review normalization path. Review Workspace waits for catalog loading, fails closed when the route has no resolved catalog entry, and accepts cited evidence only when its shared slug equals the catalog slug. Off-catalog initial, active, and manual results render no findings and issue no replacement POST.
- Focused check: `npm test -- --run src/ui.test.tsx -t "off-catalog repository slug"` → **3 passed, 133 skipped**.
- Full checks: `.\.venv\Scripts\python.exe -m pytest backend\tests -q` → **33 passed**; `npm test -- --run` → **154 passed across 5 files**; `npm run build` → **PASS**, 40 modules, 336.96 kB JavaScript and 16.43 kB CSS before gzip.
- Live app: both prior listeners were absent. The first API restart command used a relative executable that `Start-Process` could not resolve; it started no API. The corrected absolute virtual-environment path started the API with Hindsight autostart disabled, while Vite started from the first command. Health then returned `status=ok`, `hindsight=unavailable`, and `interrupted_jobs=0`; Review Workspace returned HTTP 200.
- Provider safety: catalog correlation uses the existing repository GET and local validation; it adds no Hindsight/Gemini call or paid usage.
- Next: validate repository ID/slug/display-name shape at the repository-list API boundary.

### 2026-11-11 — Route-bound pull-request recovery

- Goal: Prevent a pull request from another repository from rendering or activating review recovery under the current repository route.
- Implemented: `api.pr` now requires both returned PR ID and authoritative repository ID to match the requested route context. Review Workspace sequences active/latest/saved-job recovery after that validation, so an off-route payload leaves the run control disabled and performs no job-status, active-discovery, latest-result, or creation request.
- Corrections: the first focused run caught an unbalanced conditional-expression parenthesis; the second caught an unsupported `toBeDisabled` matcher. Both test-only/development errors were corrected before the passing focused and full runs.
- Focused check: `npm test -- --run src/ui.test.tsx -t "off-route pull request"` → **1 passed, 132 skipped**. The test preloads a saved job and a stored review, then proves neither recovery path is read.
- Full checks: `.\.venv\Scripts\python.exe -m pytest backend\tests -q` → **33 passed**; `npm test -- --run` → **151 passed across 5 files**; `npm run build` → **PASS**, 40 modules, 336.70 kB JavaScript and 16.43 kB CSS before gzip.
- Live app: `GET /api/health` returned `status=ok`, `hindsight=unavailable`, and `interrupted_jobs=0`; Review Workspace returned HTTP 200. The autostart-disabled processes remained running and no provider work was started.
- Provider safety: route validation adds no request and blocks provider/recovery work on mismatched context; no Hindsight/Gemini call or paid usage is introduced.
- Next: compare cited evidence's repository slug with the selected repository catalog entry.

### 2026-11-10 — Route-bound cited evidence

- Goal: Prevent internally consistent evidence from another repository from grounding findings on the current Review Workspace route.
- Implemented: the route repository ID now crosses every single-review normalization path—initial latest-result recovery, active completion, missing-job fallback, manual reconciliation, and explicit runs. A cited evidence set is accepted only when its shared repository ID equals that route identity. Rejected results render no findings, clear terminal locators where applicable, and issue no replacement POST.
- Focused check: `npm test -- --run src/ui.test.tsx -t "another route repository|belongs to another route repository"` → **3 passed, 129 skipped**.
- Full checks: `.\.venv\Scripts\python.exe -m pytest backend\tests -q` → **33 passed**; `npm test -- --run` → **150 passed across 5 files**; `npm run build` → **PASS**, 40 modules, 336.54 kB JavaScript and 16.43 kB CSS before gzip.
- Live app: `GET /api/health` returned `status=ok`, `hindsight=unavailable`, and `interrupted_jobs=0`; Review Workspace returned HTTP 200. The autostart-disabled process remained running and no provider work was started.
- Provider safety: route correlation is local and adds no request, Hindsight/Gemini call, or paid usage.
- Next: correlate the loaded pull request's authoritative `repository_id` with the current route before review recovery can render state.

### 2026-11-10 — Same-repository cited evidence

- Goal: Prevent individually well-shaped evidence from combining policy citations across repository or bank boundaries.
- Implemented: single-review normalization now isolates evidence for cited decisions, rejects any malformed cited record, and requires every cited record to share repository ID, repository slug, and bank ID. Mixed bank, repository, or slug results use the existing initial, active, and manual integrity paths; rejected results render no findings and issue no replacement POST.
- Focused check: `npm test -- --run src/ui.test.tsx -t "spanning multiple banks|spanning multiple repositories|disagrees on repository slug"` → **3 passed, 126 skipped**.
- Full checks: `.\.venv\Scripts\python.exe -m pytest backend\tests -q` → **33 passed**; `npm test -- --run` → **147 passed across 5 files**; `npm run build` → **PASS**, 40 modules, 336.48 kB JavaScript and 16.43 kB CSS before gzip.
- Live app: `GET /api/health` returned `status=ok`, `hindsight=unavailable`, and `interrupted_jobs=0`; Review Workspace returned HTTP 200. The existing autostart-disabled process was left running and no provider work was started.
- Provider safety: provenance-identity validation is local and adds no request, Hindsight/Gemini call, or paid usage.
- Next: compare that shared evidence identity with the repository selected by the current route.

### 2026-11-10 — Complete cited-evidence provenance shape

- Goal: Prevent a decision ID alone from masquerading as fully resolved source provenance in Review Workspace.
- Implemented: cited validated-evidence records now require non-blank fact, document, decision, source PR, repository, repository slug, and bank identifiers plus a positive integer source PR number before they enter the same-result decision allowlist. Missing bank/source fields use the existing initial, active, and manual integrity paths; rejected results render no findings and issue no replacement POST. Nullable chunk IDs remain compatible with the backend provenance contract.
- Fixture correction: the shared valid review fixture now carries the full backend provenance shape for PR #103/`DEC-0103` and PR #42/`DEC-0042`.
- Focused check: `npm test -- --run src/ui.test.tsx -t "without bank provenance|invalid source PR provenance|lacks source PR provenance"` → **3 passed, 123 skipped**.
- Full serial checks: `.\.venv\Scripts\python.exe -m pytest backend\tests -q` → **33 passed**; `npm test -- --run` → **144 passed across 5 files**; `npm run build` → **PASS**, 40 modules, 336.26 kB JavaScript and 16.43 kB CSS before gzip.
- Live app: the prior listeners were absent, so API and Vite were restarted in hidden local processes with the evolved scene and Hindsight autostart intentionally disabled. Health returned `status=ok`, `hindsight=unavailable`, and `interrupted_jobs=0`; Review Workspace returned HTTP 200. No external provider request was started.
- Provider safety: provenance-shape validation adds no request, Hindsight/Gemini call, or paid usage.
- Next: require all cited evidence records to share repository and bank identity.

### 2026-11-09 — Same-result citation resolution

- Goal: Prevent a syntactically cited team-policy finding from rendering when its decision is absent from the review's validated retrieval evidence.
- Implemented: single-review acceptance now builds the allowlist from non-blank `decision_id` values in same-result `retrieval.validated_evidence` and requires every team citation to resolve through it. Missing, malformed, or unrelated evidence uses the existing initial, active, and manual integrity paths; rejected results render no findings and issue no replacement POST.
- Fixture correction: the shared valid review fixture now includes its two cited decisions in validated evidence, matching the real backend serialization contract.
- Focused check: `npm test -- --run src/ui.test.tsx -t "absent from validated evidence|malformed validated evidence|cannot resolve a team citation"` → **3 passed, 120 skipped**.
- Full serial checks: `.\.venv\Scripts\python.exe -m pytest backend\tests -q` → **33 passed**; `npm test -- --run` → **141 passed across 5 files**; `npm run build` → **PASS**, 40 modules, 335.98 kB JavaScript and 16.43 kB CSS before gzip.
- Live check: API health remained `status=ok`, `hindsight=ready`, and `interrupted_jobs=0`; Review Workspace returned HTTP 200 after Vite hot reload. No review or provider work was started.
- Provider safety: same-payload citation resolution adds no request, Hindsight/Gemini call, or paid usage.
- Next: validate the provenance shape of cited evidence, including source and bank identifiers.

### 2026-11-09 — Single-review category and citation integrity

- Goal: Prevent a general observation from presenting policy evidence or a team-policy claim from appearing without provenance.
- Implemented: finding validation now requires every `team_convention` finding to carry at least one evidence ID and every `general` finding to carry none, matching the backend review validator. Contradictions reuse the initial, active, and manual integrity paths; active rejection clears its locator and no path posts replacement work.
- Focused check: `npm test -- --run src/ui.test.tsx -t "general finding with policy evidence|team finding without policy evidence|uncited team finding"` → **3 passed, 117 skipped**.
- Full serial checks: `.\.venv\Scripts\python.exe -m pytest backend\tests -q` → **33 passed**; `npm test -- --run` → **138 passed across 5 files**; `npm run build` → **PASS**, 40 modules, 335.69 kB JavaScript and 16.43 kB CSS before gzip.
- Live check: API health remained `status=ok`, `hindsight=ready`, and `interrupted_jobs=0`; Review Workspace returned HTTP 200 after Vite hot reload. No review or provider work was started.
- Provider safety: citation/category validation adds no request, Hindsight/Gemini call, or paid usage.
- Next: require each team citation to resolve through validated evidence in the same review payload.

### 2026-11-09 — Validated single-review elapsed timing

- Goal: Prevent missing or malformed persisted timing from appearing as trustworthy Review Workspace telemetry.
- Implemented: completed single-review acceptance now requires `elapsed_ms` to be a finite non-negative integer. Missing, negative, fractional, and non-finite values enter the existing initial, active, or manual integrity path; active rejection remains terminal and no path posts replacement work.
- Focused check: `npm test -- --run src/ui.test.tsx -t "without elapsed timing|negative elapsed timing|fractional elapsed timing"` → **3 passed, 114 skipped**.
- Full serial checks: `.\.venv\Scripts\python.exe -m pytest backend\tests -q` → **33 passed**; `npm test -- --run` → **135 passed across 5 files**; `npm run build` → **PASS**, 40 modules, 335.61 kB JavaScript and 16.43 kB CSS before gzip.
- Live check: API health remained `status=ok`, `hindsight=ready`, and `interrupted_jobs=0`; Review Workspace returned HTTP 200 after Vite hot reload. No review or provider work was started.
- Provider safety: timing validation adds no request, Hindsight/Gemini call, or paid usage.
- Next: require team-policy findings to cite evidence and general findings to remain uncited.

### 2026-11-09 — Fail-closed single-review finding schema

- Goal: Prevent malformed finding objects from becoming plausible defaulted review content in the browser.
- Implemented: single-review acceptance now checks each finding against the backend contract before normalization: ID/path/title/explanation bounds, nullable-or-positive-integer line, category/severity/confidence enums, bounded nullable suggestion, and at most five non-blank evidence IDs. Invalid entries use the existing initial, active, and manual integrity paths; active rejection clears its locator and no path posts replacement work.
- Focused check: `npm test -- --run src/ui.test.tsx -t "invalid finding category|missing required finding text|invalid finding confidence"` → **3 passed, 111 skipped**.
- Full serial checks: `.\.venv\Scripts\python.exe -m pytest backend\tests -q` → **33 passed**; `npm test -- --run` → **132 passed across 5 files**; `npm run build` → **PASS**, 40 modules, 335.50 kB JavaScript and 16.43 kB CSS before gzip.
- Live check: API health remained `status=ok`, `hindsight=ready`, and `interrupted_jobs=0`; Review Workspace returned HTTP 200 after Vite hot reload. No review or provider work was started.
- Provider safety: response validation adds no request, Hindsight/Gemini call, or paid usage.
- Next: validate elapsed timing as a finite non-negative integer before rendering it.

### 2026-11-09 — Explicit single-review findings collection

- Goal: Distinguish a legitimate zero-finding review from a malformed result whose findings were absent or silently discarded.
- Implemented: the shared single-review boundary now requires `findings` to be an array and every entry to be an object before normalization. A genuine empty array remains valid. Missing/non-array collections and malformed entries reuse the existing initial, active, and manual fail-closed paths; rejected results render no findings and trigger no replacement POST.
- Focused check: `npm test -- --run src/ui.test.tsx -t "without a findings array|malformed findings array|invalid finding entry"` → **3 passed, 108 skipped**.
- Full serial checks: `.\.venv\Scripts\python.exe -m pytest backend\tests -q` → **33 passed**; `npm test -- --run` → **129 passed across 5 files**; `npm run build` → **PASS**, 40 modules, 334.56 kB JavaScript and 16.43 kB CSS before gzip.
- Live check: API health remained `status=ok`, `hindsight=ready`, and `interrupted_jobs=0`; Review Workspace returned HTTP 200 after Vite hot reload. No review or provider work was started.
- Provider safety: the slice validates existing response structure only; it adds no request, Hindsight/Gemini call, or paid usage.
- Next: validate required finding fields and enums before allowing finding normalization defaults.

### 2026-11-09 — Bounded single-review model identity

- Goal: Prevent untrusted persisted provider/model text from producing oversized Review Workspace summaries.
- Implemented: the shared single-review boundary now trims provider/model identity and rejects provider values over 80 characters or model values over 160 characters, matching the persisted `ReviewRun` schema. Accepted results render the trimmed identities. Initial latest recovery stays actionable and GET-only, active rejection stays terminal and clears its locator, and unresolved creation-status recovery stays fail-closed without another POST.
- Focused check: `npm test -- --run src/ui.test.tsx -t "overlong provider identity|overlong model identity|oversized provider identity"` → **3 passed, 105 skipped**.
- Full serial checks: `.\.venv\Scripts\python.exe -m pytest backend\tests -q` → **33 passed**; `npm test -- --run` → **126 passed across 5 files**; `npm run build` → **PASS**, 40 modules, 334.51 kB JavaScript and 16.43 kB CSS before gzip.
- Live check: the running API returned `status=ok`, `hindsight=ready`, and `interrupted_jobs=0`; Review Workspace returned HTTP 200. The initial sandboxed localhost attempt was denied by host socket policy; the approved read-only retry succeeded. No review or provider work was started.
- Provider safety: this validates existing response metadata only; it adds no request, Hindsight/Gemini call, or paid usage.
- Next: require an explicit findings array before accepting completed single-review results.

### 2026-11-09 — Required single-review provider and model identity

- Goal: Prevent findings from rendering without an inspectable model configuration identity.
- Implemented: the shared single-review trust boundary now requires provider and model fields containing non-whitespace text. Missing/blank identity enters the existing active/latest/manual integrity paths; active rejection remains terminal, stored recovery remains actionable and GET-only, and no rejected result renders findings.
- Focused checks: `npm test -- --run src/ui.test.tsx -t "without provider identity|without model identity|blank provider identity"` → **3 passed, 102 skipped**; `npm run build` → **PASS**, 40 modules, 334.42 kB JavaScript and 16.43 kB CSS before gzip.
- Full serial checks: `.\.venv\Scripts\python.exe -m pytest` → **33 passed**; `npm test -- --run` → **123 passed across 5 files**.
- Live check: the running API returned `status=ok`, `hindsight=ready`, and `interrupted_jobs=0`; Review Workspace returned HTTP 200. This read-only check started no review or provider work.
- Next: bound provider/model identity lengths before rendering them.

### 2026-11-09 — Required explicit single-review mode and completion

- Goal: Prevent normalized defaults or nonterminal nested state from appearing as a completed Review Workspace result.
- Implemented: the shared single-review boundary now requires raw `status: complete` plus explicit `memory`/`baseline` mode. Latest reads and newly started/retried jobs must match their requested mode; rediscovered active work without a stored client mode still must declare one valid mode. Rejections reuse the existing active/latest/manual fail-closed paths and never render or replay work.
- Focused checks: `npm test -- --run src/ui.test.tsx -t "wrong explicit mode|without terminal completion state|without an explicit mode"` → **3 passed, 99 skipped**; `npm run build` → **PASS**, 40 modules, 334.38 kB JavaScript and 16.43 kB CSS before gzip.
- Full serial checks: `.\.venv\Scripts\python.exe -m pytest` → **33 passed**; `npm test -- --run` → **120 passed across 5 files**.
- Live check: the running API returned `status=ok`, `hindsight=ready`, and `interrupted_jobs=0`; Review Workspace returned HTTP 200. This read-only check started no review or provider work.
- Next: require non-empty provider and model identity on single-review results.

### 2026-11-09 — Bound single reviews to the requested PR

- Goal: Prevent a valid-looking review for one PR from rendering in another PR's Review Workspace.
- Implemented: active-job and latest-result review normalization now require the result `pr_id` to equal the PR supplied by the current operation as well as a valid bounded run ID. Active mismatches are terminal and clear the locator; initial/manual latest mismatches remain actionable and GET-only. No rejected result renders findings or starts replacement work.
- Focused checks: `npm test -- --run src/ui.test.tsx -t "different pull request|another pull request"` → **3 passed, 96 skipped**; `npm run build` → **PASS**, 40 modules, 334.20 kB JavaScript and 16.43 kB CSS before gzip.
- Full checks: `.\.venv\Scripts\python.exe -m pytest` → **33 passed**; final serial `npm test -- --run` → **117 passed across 5 files**. The initial backend/frontend concurrent run produced two unrelated focus-timing failures in health and fixture-catalog tests; the unchanged suite passed on the immediate serial rerun, so no product behavior is claimed from those flaky assertions.
- Live check: the running API returned `status=ok`, `hindsight=ready`, and `interrupted_jobs=0`; Review Workspace returned HTTP 200. This was a health/readiness check only and did not start a review or provider request.
- Next: require explicit expected mode and terminal completion state on single-review results.

### 2026-11-09 — Bound Memory Lab results to the selected PR

- Goal: Prevent an internally consistent comparison for one candidate from rendering in another candidate's workspace.
- Implemented: comparison normalization now accepts the expected PR identity. Job polling and latest-result recovery pass the exact PR used by the current operation, and both nested branches must match it as well as each other. Active/latest/manual mismatches reuse the existing fail-closed integrity paths and never render or replay work.
- Focused checks: `npm test -- --run src/text.test.ts src/ui.test.tsx -t "comparison run correlation|different candidate PR"` → **4 passed, 102 skipped across 2 files**; `npm run build` → **PASS**, 40 modules, 334.12 kB JavaScript and 16.43 kB CSS before gzip.
- Full checks: `.\.venv\Scripts\python.exe -m pytest` → **33 passed**; final serial `npm test -- --run` → **114 passed across 5 files**. The first full frontend run correctly exposed two pre-existing PR #120 fixtures that still relied on the old default PR #87 identity; both fixtures were corrected. One unrelated catalog-focus assertion also flaked only during the initial concurrent run and passed on the serial rerun.
- Live check: the prior local processes had stopped, so the documented API and frontend commands were restarted as hidden processes. The API returned `status=ok`, `hindsight=starting`, and `interrupted_jobs=0`; Memory Lab returned HTTP 200. No provider result is claimed while Hindsight warms up.
- Next: apply the same request-context identity validation to single-review results.

### 2026-11-09 — Reconciled Memory Lab content guardrails

- Goal: Prevent comparison guardrail Booleans from contradicting the nested evidence and findings they summarize.
- Implemented: `normalizeComparison` independently recomputes validated-source retrieval, grounded team finding, baseline citation absence, and baseline team-policy absence. Memory citations must all resolve to normalized validated decision IDs, and rejected active/latest/manual payloads use the existing fail-closed integrity paths without rendering or replaying work.
- Focused checks: `npm test -- --run src/text.test.ts src/ui.test.tsx -t "comparison run correlation|retrieved-source guardrail|baseline citation guardrail|ungrounded finding guardrail"` → **4 passed, 99 skipped across 2 files**. Product cases distribute content contradictions across active completion plus initial and manual latest-result recovery.
- Full checks: `.\.venv\Scripts\python.exe -m pytest` → **33 passed**; `npm test -- --run` → **111 passed across 5 files**; `npm run build` → **PASS**, 40 modules, 334.08 kB JavaScript and 16.43 kB CSS before gzip.
- Live check: the running API returned `status=ok`, `hindsight=unavailable`, and `interrupted_jobs=0`; the Memory Lab route returned HTTP 200. The first localhost read was denied by the command sandbox and the same read-only check succeeded with the approved localhost permission.
- Next: bind comparison normalization to the selected/requested PR ID.

### 2026-11-09 — Reconciled Memory Lab evaluation counts

- Goal: Prevent numeric comparison details from contradicting the nested evidence and findings they summarize.
- Implemented: `normalizeComparison` now requires all seven backend-defined counts as finite non-negative integers, recomputes them from normalized validated evidence, findings, team findings, and unique citations, and rejects any mismatch. The public comparison type now reflects mandatory counts. Missing, partial, invalid, or inconsistent counts enter the existing correlation-integrity path. Active completion stays terminal and clears its locator; initial and manual latest-result recovery remain actionable and GET-only. Rejected payloads render no guardrails, counts, or correlation handles.
- Focused checks: `npm test -- --run src/text.test.ts src/ui.test.tsx -t "comparison run correlation|without evaluation counts|invalid evaluation count|inconsistent counts"` → **4 passed, 96 skipped across 2 files**; `npm run build` → **PASS**, 40 modules, 333.50 kB JavaScript and 16.43 kB CSS before gzip. Unit cases cover missing, negative, and inconsistent counts; product coverage distributes missing, invalid, and mismatched counts across active completion plus initial and manual latest-result recovery.
- Full regression: `CODEDNA_HINDSIGHT_AUTOSTART=0 .\.venv\Scripts\python.exe -m pytest backend\tests -q` → **33 passed**; `npm test -- --run` → **108 passed across 5 files**; `npm run build` → **PASS**, 40 modules, 333.50 kB JavaScript and 16.43 kB CSS before gzip.
- Final normalization refactor check: `npm test -- --run src/text.test.ts -t "comparison run correlation"` → **1 passed, 9 skipped**; `npm run build` → **PASS**, 40 modules, 333.48 kB JavaScript and 16.43 kB CSS before gzip.
- Live app: API health returned `ok`, Hindsight truthfully remained `unavailable`, and Memory Lab returned HTTP 200 after Vite hot reload.
- Provider safety: this is deterministic validation of existing response metadata and adds no request, Hindsight/Gemini call, or paid usage.
- Next: independently recompute the four evidence/content guardrails from normalized nested results.

### 2026-11-09 — Mandatory Memory Lab evaluation correlation

- Goal: Make the evaluation-to-persisted-run binding explicit rather than accepting an omitted correlation block.
- Implemented: `normalizeComparison` now requires `evaluation.run_ids` plus valid memory and baseline entries that exactly equal the nested normalized run IDs. The public comparison type now reflects both mandatory entries. Missing, malformed, invalid, or mismatched evaluation IDs enter the existing correlation-integrity path. Active completion stays terminal and clears its locator; initial and manual latest-result recovery remain actionable and GET-only. Rejected payloads render no guardrails or correlation handles.
- Focused checks: `npm test -- --run src/text.test.ts src/ui.test.tsx -t "comparison run correlation|without evaluation run IDs|missing evaluation run ID|mismatched run IDs"` → **4 passed, 93 skipped across 2 files**; `npm run build` → **PASS**, 40 modules, 332.74 kB JavaScript and 16.43 kB CSS before gzip. Unit cases cover missing blocks/entries, malformed containers, invalid IDs, and mismatches; product coverage distributes missing block, missing entry, and mismatch across active completion plus initial and manual latest-result recovery.
- Full regression: `CODEDNA_HINDSIGHT_AUTOSTART=0 .\.venv\Scripts\python.exe -m pytest backend\tests -q` → **33 passed**; `npm test -- --run` → **105 passed across 5 files**; `npm run build` → **PASS**, 40 modules, 332.74 kB JavaScript and 16.43 kB CSS before gzip.
- Live app: API health returned `ok`, Hindsight truthfully remained `unavailable`, and Memory Lab returned HTTP 200 after Vite hot reload.
- Provider safety: this is deterministic validation of existing response metadata and adds no request, Hindsight/Gemini call, or paid usage.
- Next: validate evaluation counts as complete, bounded integers consistent with the nested result details.

### 2026-11-09 — Independently matched Memory Lab inputs

- Goal: Prove the compared branches actually use the same candidate and model configuration instead of trusting evaluation Booleans alone.
- Implemented: `normalizeComparison` now requires both nested reviews to carry equal non-empty `pr_id`, `provider`, and `model` values before normalization, exposes the normalized provider on the review contract, and requires `same_candidate` plus `same_model` to be true. Missing/mismatched identity or contradictory identity checks enter the existing correlation-integrity path. Active completion stays terminal and clears its locator; initial and manual latest-result recovery remain actionable and GET-only. Rejected payloads render no guardrails or correlation handles.
- Focused checks: `npm test -- --run src/text.test.ts src/ui.test.tsx -t "comparison run correlation|candidate identities differ|provider identities differ|mismatched models"` → **4 passed, 90 skipped across 2 files**; `npm run build` → **PASS**, 40 modules, 332.86 kB JavaScript and 16.43 kB CSS before gzip. Unit cases cover missing/mismatched PR/provider/model and false identity guardrails; product coverage distributes the three mismatch types across active completion plus initial and manual latest-result recovery.
- Full regression: `CODEDNA_HINDSIGHT_AUTOSTART=0 .\.venv\Scripts\python.exe -m pytest backend\tests -q` → **33 passed**; first `npm test -- --run` → **101 passed, 1 failed** when the unrelated fixture-catalog retry focus assertion timed out; its focused rerun → **1 passed**; a complete rerun → **102 passed across 5 files**. `npm run build` → **PASS**, 40 modules, 332.90 kB JavaScript and 16.43 kB CSS before gzip.
- Live app: API health returned `ok`, Hindsight truthfully remained `unavailable`, and Memory Lab returned HTTP 200 after Vite hot reload.
- Provider safety: this is deterministic validation of existing response metadata and adds no request, Hindsight/Gemini call, or paid usage.
- Next: require the evaluation run-ID block and both entries instead of accepting it as optional.

### 2026-11-09 — Explicit Memory Lab overall outcome

- Goal: Prevent a complete-looking guardrail set from rendering without an explicit overall pass/fail result.
- Implemented: `normalizeComparison` now requires `evaluation.passed` to be Boolean and continues to verify it equals the conjunction of the full guardrail set. The public frontend comparison type now reflects that mandatory contract. Missing outcomes enter the existing correlation-integrity path. Active completion stays terminal and clears its locator, while initial and manual latest-result recovery remain actionable and GET-only. Rejected payloads render no guardrails or correlation handles.
- Focused checks: `npm test -- --run src/text.test.ts src/ui.test.tsx -t "comparison run correlation|explicit overall outcome|no overall outcome"` → **4 passed, 87 skipped across 2 files**; `npm run build` → **PASS**, 40 modules, 332.70 kB JavaScript and 16.43 kB CSS before gzip. Unit and product cases omit `passed`; product coverage includes active completion plus initial and manual latest-result recovery.
- Full regression: `CODEDNA_HINDSIGHT_AUTOSTART=0 .\.venv\Scripts\python.exe -m pytest backend\tests -q` → **33 passed**; `npm test -- --run` → **99 passed across 5 files**; `npm run build` → **PASS**, 40 modules, 332.70 kB JavaScript and 16.43 kB CSS before gzip.
- Live app: API health returned `ok`, Hindsight truthfully remained `unavailable`, and Memory Lab returned HTTP 200 after Vite hot reload.
- Provider safety: this is deterministic validation of existing response metadata and adds no request, Hindsight/Gemini call, or paid usage.
- Next: independently compare nested candidate/provider/model identities before accepting an ablation.

### 2026-11-09 — Complete Memory Lab guardrail set

- Goal: Prevent a partial evaluator payload from appearing to be a complete six-guardrail ablation.
- Implemented: `normalizeComparison` now requires Boolean values for all six guardrails produced by the backend evaluator before accepting a comparison. Missing or non-Boolean required checks enter the existing correlation-integrity path; extra Boolean detail remains displayable. Active completion stays terminal and clears its locator, while initial and manual latest-result recovery remain actionable and GET-only. Rejected payloads render no partial guardrails or correlation handles.
- Focused checks: `npm test -- --run src/text.test.ts src/ui.test.tsx -t "comparison run correlation|partial guardrail|partial guardrails"` → **4 passed, 84 skipped across 2 files**; `npm run build` → **PASS**, 40 modules, 332.70 kB JavaScript and 16.43 kB CSS before gzip. Unit and product cases remove `same_model`; product coverage includes active completion plus initial and manual latest-result recovery.
- Full regression: `CODEDNA_HINDSIGHT_AUTOSTART=0 .\.venv\Scripts\python.exe -m pytest backend\tests -q` → **33 passed**; `npm test -- --run` → **96 passed across 5 files**; `npm run build` → **PASS**, 40 modules, 332.70 kB JavaScript and 16.43 kB CSS before gzip.
- Live app: API health returned `ok`, Hindsight truthfully remained `unavailable`, and Memory Lab returned HTTP 200 after Vite hot reload.
- Provider safety: this is deterministic validation of existing response metadata and adds no request, Hindsight/Gemini call, or paid usage.
- Next: require an explicit Boolean `evaluation.passed` on every completed comparison.

### 2026-11-09 — Consistent Memory Lab evaluation outcome

- Goal: Prevent the Memory Lab pass/fail headline from contradicting the guardrail details displayed beneath it.
- Implemented: `normalizeComparison` now derives the conjunction of normalized Boolean guardrail checks and rejects a present `evaluation.passed` value that disagrees. Both contradiction directions fail closed; a consistent failed evaluation remains inspectable. Active completion stays terminal and clears its locator, while initial and manual latest-result recovery remain actionable and GET-only. Rejected payloads render no guardrails or correlation handles.
- Focused checks: `npm test -- --run src/text.test.ts src/ui.test.tsx -t "comparison run correlation|pass headline contradicts|contradictory guardrails"` → **4 passed, 81 skipped across 2 files**. Unit cases cover both contradiction directions and a consistent failure; product cases cover active completion plus initial and manual latest-result recovery.
- Full regression: `CODEDNA_HINDSIGHT_AUTOSTART=0 .\.venv\Scripts\python.exe -m pytest backend\tests -q` → **33 passed**; `npm test -- --run` → **93 passed across 5 files**; `npm run build` → **PASS**, 40 modules, 332.48 kB JavaScript and 16.43 kB CSS before gzip.
- Live app: API health returned `ok`, Hindsight truthfully remained `unavailable`, and Memory Lab returned HTTP 200 after Vite hot reload.
- Provider safety: this is deterministic validation of existing response metadata and adds no request, Hindsight/Gemini call, or paid usage.
- Next: require the full expected guardrail key set before a completed comparison can render.

### 2026-11-08 — Complete Memory Lab branch status

- Goal: Prevent a partial or failed nested run from being presented as a finished memory-versus-baseline ablation.
- Implemented: `normalizeComparison` now requires raw `memory.status` and `baseline.status` to equal `complete` before review normalization. Partial, failed, and missing statuses enter the existing correlation-integrity path. Active completion remains terminal and clears its locator; initial and manual latest-result recovery remain actionable and GET-only. Rejected payloads render no guardrails or correlation handles.
- Focused checks: `npm test -- --run src/text.test.ts src/ui.test.tsx -t "comparison run correlation|incomplete nested branch|invalid stored comparison"` → **4 passed, 78 skipped across 2 files**. Unit cases cover running, failed, and missing statuses; product cases cover active completion plus initial and manual latest-result recovery.
- Full regression: `CODEDNA_HINDSIGHT_AUTOSTART=0 .\.venv\Scripts\python.exe -m pytest backend\tests -q` → **33 passed**; `npm test -- --run` → **90 passed across 5 files**; `npm run build` → **PASS**, 40 modules, 332.41 kB JavaScript and 16.43 kB CSS before gzip.
- Live app: API health returned `ok`, Hindsight truthfully remained `unavailable`, and Memory Lab returned HTTP 200 after Vite hot reload.
- Provider safety: this is deterministic validation of existing response metadata and adds no request, Hindsight/Gemini call, or paid usage.
- Next: fail closed when an evaluation headline contradicts its detailed guardrail checks.

### 2026-11-08 — Exact Memory Lab branch roles

- Goal: Prevent swapped or unlabeled paired runs from being presented as a valid memory-versus-baseline ablation.
- Implemented: `normalizeComparison` now validates raw role identity before the general review normalizer can default it: `memory.mode` must equal `memory` and `baseline.mode` must equal `baseline`. Swapped and missing modes enter the existing correlation-integrity failure path. Active completion remains terminal and clears its locator; initial and manual latest-result recovery remain actionable and GET-only. No rejected payload renders guardrails or run IDs.
- Focused checks: `npm test -- --run src/text.test.ts src/ui.test.tsx -t "comparison run correlation|memory and baseline roles are swapped|invalid stored comparison"` → **4 passed, 77 skipped across 2 files**. Unit cases reject swapped and missing roles; product cases cover active completion plus initial and manual latest-result recovery.
- Full regression: `CODEDNA_HINDSIGHT_AUTOSTART=0 .\.venv\Scripts\python.exe -m pytest backend\tests -q` → **33 passed**; `npm test -- --run` → **89 passed across 5 files**; `npm run build` → **PASS**, 40 modules, 332.36 kB JavaScript and 16.43 kB CSS before gzip.
- Live app: API health returned `ok`, Hindsight truthfully remained `unavailable`, and Memory Lab returned HTTP 200 after Vite hot reload.
- Provider safety: this is deterministic validation of existing response metadata and adds no request, Hindsight/Gemini call, or paid usage.
- Next: require both nested comparison branches to report terminal `complete` status before rendering guardrails.

### 2026-11-08 — Precise completed-comparison integrity errors

- Goal: Keep a missing completed comparison payload distinguishable from a present payload rejected by correlation validation.
- Implemented: completed comparison extraction now returns both presence and normalization state. Polling reports `The comparison finished without a result` only when neither a nested comparison payload nor inline comparison fields exist. A present payload rejected by normalization reports `The comparison finished with invalid correlation metadata`. Both remain terminal, clear the active locator, render no guardrails, and start no replacement request.
- Focused checks: `npm test -- --run src/ui.test.tsx -t "evaluation run IDs contradict|nested runs lack valid|structurally missing completed comparison"` → **3 passed, 67 skipped**. Two invalid-correlation cases assert the specific error; the missing-payload case asserts the original error remains distinct. All verify terminal cleanup and exactly one original creation POST.
- Full regression: `CODEDNA_HINDSIGHT_AUTOSTART=0 .\.venv\Scripts\python.exe -m pytest backend\tests -q` → **33 passed**; `npm test -- --run` → **88 passed across 5 files**; `npm run build` → **PASS**, 40 modules, 332.32 kB JavaScript and 16.43 kB CSS before gzip.
- Live app: API health returned `ok`, Hindsight truthfully remained `unavailable`, and Memory Lab returned HTTP 200 after Vite hot reload.
- Provider safety: the change classifies an existing completed-job response and adds no request, Hindsight/Gemini call, or paid usage.
- Next: enforce exact memory/baseline mode identity on every paired comparison.

### 2026-11-08 — Mandatory paired comparison correlation

- Goal: Prevent Memory Lab from rendering guardrails for a comparison whose nested memory or baseline review cannot be correlated to a persisted run.
- Implemented: `normalizeComparison` now requires both normalized nested reviews to carry valid bounded run IDs before optional evaluation-level correlation is considered. Evaluation metadata may remain absent, but cannot substitute for missing nested identity. Initial/manual latest-result recovery enters the existing actionable integrity path; active completion remains terminal, clears its locator, and renders no guardrails. Existing recovery fixtures now exercise invalid nested identity without evaluation metadata.
- Focused checks: `npm test -- --run src/text.test.ts src/ui.test.tsx -t "comparison run correlation|nested runs lack valid|invalid stored comparison"` → **4 passed, 75 skipped across 2 files**. Unit coverage rejects invalid memory and missing baseline IDs; product coverage covers active completion plus initial and manual latest-result recovery.
- Full regression: `CODEDNA_HINDSIGHT_AUTOSTART=0 .\.venv\Scripts\python.exe -m pytest backend\tests -q` → **33 passed**; `npm test -- --run` → **87 passed across 5 files**; `npm run build` → **PASS**, 40 modules, 332.07 kB JavaScript and 16.43 kB CSS before gzip.
- Live app: prior listeners were absent, so the API and Vite were restarted as hidden local processes with Hindsight autostart disabled. API health returned `ok`, Hindsight truthfully reported `unavailable`, and Memory Lab returned HTTP 200.
- Provider safety: all validation is deterministic client-side handling of existing application payloads. No Hindsight/Gemini request or paid usage was enabled.
- Next: give invalid completed comparison jobs a specific terminal integrity error distinct from a structurally missing result.

### 2026-11-08 — Active-review correlation integrity

- Goal: Prevent a completed background review job from rendering findings that cannot be correlated to a valid persisted review run.
- Implemented: `api.reviewJob` now normalizes a completed review and requires its `run_id` to pass the bounded correlation grammar. Failure raises `TerminalJobError`, so Review Workspace renders the explicit integrity error, clears the active session locator and diagnostics, and never falls back to the latest-result endpoint or creates replacement work. The HTTP fixture now supports an independently malformed completed review payload.
- Focused check: `npm test -- --run src/ui.test.tsx -t "active job result without a valid review correlation"` → **1 passed, 67 skipped**. The regression verifies one active-job GET, zero latest-result GETs, zero POSTs, no findings, and locator cleanup.
- Full regression: `CODEDNA_HINDSIGHT_AUTOSTART=0 .\.venv\Scripts\python.exe -m pytest backend\tests -q` → **33 passed**; `npm test -- --run` → **86 passed across 5 files**; `npm run build` → **PASS**, 40 modules, 332.03 kB JavaScript and 16.43 kB CSS before gzip.
- Live app: API health returned `ok`, Hindsight truthfully remained `unavailable`, and Review Workspace returned HTTP 200 after Vite hot reload.
- Provider safety: this is a deterministic client trust-boundary check on an existing job response. It adds no request and starts no Hindsight/Gemini or paid usage.
- Next: require valid nested memory and baseline run IDs for every comparison payload, even when optional evaluation correlation metadata is absent.

### 2026-11-08 — Truthful invalid-review recovery

- Goal: Prevent a malformed persisted latest review from appearing as usable findings without an inspectable run correlation ID.
- Implemented: `api.latestReview` now returns `null` only for an explicit null review. A non-null value must be an object whose normalized `run_id` passes the bounded grammar; otherwise `InvalidReviewResultError` enters the existing task-specific recovery alert. Initial recovery offers the GET-only saved-recovery retry. Manual creation-status reconciliation remains uncertain, keeps creation disabled, and refocuses `Check creation status`. Neither path renders findings.
- Focused checks: `npm test -- --run src/ui.test.tsx -t "invalid stored review"` → **2 passed, 65 skipped**. The cases assert one latest-result GET and zero POSTs on initial recovery, plus exactly one original creation POST and two latest-result GETs during manual reconciliation.
- Full regression: `CODEDNA_HINDSIGHT_AUTOSTART=0 .\.venv\Scripts\python.exe -m pytest backend\tests -q` → **33 passed**; `npm test -- --run` → **85 passed across 5 files**; `npm run build` → **PASS**, 40 modules, 331.94 kB JavaScript and 16.43 kB CSS before gzip.
- Live app: API health returned `ok`, Hindsight truthfully remained `unavailable`, and Review Workspace returned HTTP 200 after Vite hot reload.
- Provider safety: the slice validates an existing application response in the browser, adds no request, and starts no Hindsight/Gemini or paid usage.
- Next: reject malformed review correlation IDs at the completed active-job boundary too.

### 2026-11-08 — Truthful invalid-comparison recovery

- Goal: Keep a corrupt persisted comparison distinguishable from a legitimate no-result response across every latest-result recovery boundary.
- Implemented: `api.latestComparison` now returns `null` only for an explicit null comparison. A non-null payload rejected by structural/run-correlation normalization throws `InvalidComparisonResultError`. Initial recovery renders the existing actionable saved-recovery alert; manual creation-status reconciliation remains uncertain, keeps creation disabled, and refocuses `Check creation status`. Neither path renders guardrails or starts replacement work.
- Focused checks: the first command used the repository-relative path from inside `frontend` and failed with `No test files found`; corrected command `npm test -- --run src/ui.test.tsx -t "invalid stored comparison"` → **2 passed, 63 skipped**. The cases assert one latest-result GET and zero POSTs on initial recovery, plus exactly one original creation POST and two latest-result GETs during manual reconciliation.
- Full regression: `CODEDNA_HINDSIGHT_AUTOSTART=0 .\.venv\Scripts\python.exe -m pytest backend\tests -q` → **33 passed**; `npm test -- --run` → **83 passed across 5 files**; `npm run build` → **PASS**, 40 modules, 331.73 kB JavaScript and 16.43 kB CSS before gzip.
- Live app: the previous listeners were absent, so the API and Vite were restarted as hidden local processes with Hindsight autostart disabled. API health returned `ok`, Hindsight truthfully reported `unavailable`, and Memory Lab returned HTTP 200.
- Provider safety: the implementation validates an existing application response in the browser. Tests and live startup used no Hindsight/Gemini request and enabled no paid service.
- Next: apply the same absent-versus-invalid integrity boundary to persisted latest reviews.

### 2026-11-07 — Comparison run-ID correlation integrity

- Goal: Prevent Memory Lab from presenting evaluation correlation metadata that contradicts the two persisted runs it summarizes.
- Implemented: comparison normalization now treats optional `evaluation.run_ids` as a consistency check. Every present memory/baseline ID must pass the bounded run-ID grammar and exactly match the corresponding normalized nested review. Absent metadata remains valid; malformed containers, invalid IDs, and mismatches reject the comparison. A completed job with rejected metadata follows the existing terminal missing-result path and renders no guardrails or contradictory ID.
- Focused checks: `npm test -- --run src/text.test.ts src/ui.test.tsx -t "comparison run correlation|evaluation run IDs contradict"` → **2 passed, 71 skipped across 2 files**. Unit cases cover valid, absent, malformed, invalid, and mismatched metadata; the product case verifies a terminal alert and no misleading result rendering.
- Full regression: `CODEDNA_HINDSIGHT_AUTOSTART=0 .\.venv\Scripts\python.exe -m pytest backend\tests -q` → **33 passed**; `npm test -- --run` → **81 passed across 5 files**; `npm run build` → **PASS**, 40 modules, 331.58 kB JavaScript and 16.43 kB CSS before gzip.
- Live app: API health remained `ok`, Hindsight truthfully remained `unavailable`, and Memory Lab returned HTTP 200 after Vite hot reload.
- Provider safety: validation occurs entirely in the browser against an existing response and adds no request, provider call, or paid usage.
- Next: make invalid persisted latest-comparison payloads visibly distinct from a legitimate no-result response.

### 2026-11-07 — Inspectable bounded review run IDs

- Goal: Let judges correlate visible Review Workspace and Memory Lab results with persisted API runs without rendering unbounded server strings.
- Implemented: added a shared run-ID normalizer accepting only bounded `review-...` or `run-...` identifiers. Review payloads and optional comparison evaluation metadata use it. Review Workspace renders the accepted ID in its run summary; each Memory Lab column renders its own accepted ID. Invalid IDs are omitted, code text wraps safely, and the values remain outside live regions.
- Focused checks: `npm test -- --run src/text.test.ts src/ui.test.tsx -t "bounded review run identifiers|design mismatch and a general|memory-lab trace"` → **3 passed, 68 skipped across 2 files**. Coverage includes valid, markup-like, and overlong normalization plus both product surfaces.
- Full regression: `CODEDNA_HINDSIGHT_AUTOSTART=0 .\.venv\Scripts\python.exe -m pytest backend\tests -q` → **33 passed**; `npm test -- --run` → **79 passed across 5 files**; `npm run build` → **PASS**, 40 modules, 331.39 kB JavaScript and 16.43 kB CSS before gzip.
- Live app: API health remained `ok`, Hindsight truthfully remained `unavailable`, and Review Workspace plus Memory Lab each returned HTTP 200 after Vite hot reload.
- Provider safety: this slice only validates and renders identifiers already present in application responses. It adds no HTTP request, Hindsight/Gemini call, or paid usage.
- Next: fail closed when optional evaluation-level run-ID correlation disagrees with the two nested comparison runs.

### 2026-11-07 — Truthful restored-review stage

- Goal: Stop presenting a persisted Review Workspace result as though a new review had just completed.
- Implemented: added the controlled frontend stage `review_restored` with label `Latest saved review restored`. Initial latest-result load, manual creation-status latest-result recovery, and missing-active-job fallback now use it. Results that complete through active job polling still use `Review complete`. The persistent polite live region remains the single matching status announcement.
- Focused checks: `npm test -- --run src/text.test.ts src/ui.test.tsx -t "restored|restores the latest memory|clears a missing active review"` → **3 passed, 67 skipped** across one executed and one filter-skipped file. Assertions cover initial recovery, manual creation-status recovery, missing-job fallback, visible text, and one exact live-region announcement.
- Full regression: `CODEDNA_HINDSIGHT_AUTOSTART=0 .\.venv\Scripts\python.exe -m pytest backend\tests -q` → **33 passed**; `npm test -- --run` → **78 passed across 5 files**; `npm run build` → **PASS**, 40 modules, 331.08 kB JavaScript and 16.36 kB CSS before gzip.
- Live app: API health remained `ok`, Hindsight truthfully remained `unavailable`, and Review Workspace returned HTTP 200 after Vite hot reload.
- Provider safety: this is display-only state derived from existing persisted-result GETs; it sends no additional request and starts no provider work.
- Next: expose sanitized persisted run IDs in both product result summaries, matching the Memory Lab feature contract.

### 2026-11-07 — Creation-status completed-result restoration coverage

- Goal: Verify that manual reconciliation restores backend work that completed after the creation response was lost but before an active claim could be observed.
- Implemented: the frontend HTTP fixture can delay latest review/comparison visibility until the second latest-result read. Two regressions drive one ambiguous creation POST, confirm five exact-kind active reads remain empty, then restore the completed result through the manual latest-result fallback. Review findings and comparison guardrails receive focus; neither path polls a job endpoint or sends a replacement POST.
- Focused checks: `npm test -- --run src/ui.test.tsx -t "completed review found during manual|completed comparison found during manual"` → **2 passed, 60 skipped**.
- Full regression: `CODEDNA_HINDSIGHT_AUTOSTART=0 .\.venv\Scripts\python.exe -m pytest backend\tests -q` → **33 passed**; `npm test -- --run` → **78 passed across 5 files**; `npm run build` → **PASS**, 40 modules, 331.01 kB JavaScript and 16.36 kB CSS before gzip.
- Live app: API health remained `ok`, Hindsight truthfully remained `unavailable`, and Review Workspace plus Memory Lab each returned HTTP 200 after frontend hot reload.
- Provider safety: both cases are deterministic frontend fixtures and exercise application GET contracts only after the single simulated creation request. No Hindsight/Gemini runtime or paid usage is involved.
- Next: distinguish restored Review Workspace results from newly completed reviews in visible and live-region wording.

### 2026-11-07 — Creation-status late-claim and outage coverage

- Goal: Prove the manual creation-status boundary remains safe when backend state changes late or the status read itself fails.
- Implemented: deterministic Review Workspace and Memory Lab fixtures can expose an active claim only on the explicit fifth active read or fail that exact read. Four component regressions cover both tasks. Late claims reattach and complete after one creation POST without consulting latest-result fallback; status-read failures keep creation disabled, recreate/focus `Check creation status`, and do not issue a latest-result read.
- Focused checks: `npm test -- --run src/ui.test.tsx -t "manual creation-status|creation status read fails"` → **4 passed, 56 skipped**.
- Full regression: `CODEDNA_HINDSIGHT_AUTOSTART=0 .\.venv\Scripts\python.exe -m pytest backend\tests -q` → **33 passed**; `npm test -- --run` → **76 passed across 5 files**; `npm run build` → **PASS**, 40 modules, 331.01 kB JavaScript and 16.36 kB CSS before gzip.
- Live app: API health remained `ok`, Hindsight truthfully remained `unavailable`, and Review Workspace plus Memory Lab each returned HTTP 200 after frontend hot reload.
- Provider safety: all new cases use frontend HTTP fixtures and assert one creation POST total. They do not start Hindsight, Gemini, or the local provider runtime.
- Next: cover completed-result restoration discovered by the same manual GET-only boundary.

### 2026-11-07 — Explicit creation-status reconciliation

- Goal: Resolve a lost creation response without requiring a page reload or risking another provider request.
- Implemented: Review Workspace and Memory Lab now expose `Check creation status` only for an unresolved creation outcome. The action reruns the existing bounded same-PR/kind active lookup and latest-result fallback through GET only. It reattaches visible work, restores completed work, or truthfully reports an empty boundary and reenables the explicit run control; read failure keeps the control disabled. Manual resolution focuses the restored result, named workspace, or recreated check action.
- Focused checks: `npm test -- --run src/ui.test.tsx -t "lost review creation|lost comparison creation"` → **2 passed, 54 skipped**. Both cases prove one timed-out creation POST, three automatic claim reads, one explicit active/latest reconciliation, no replacement POST, reenabled creation after a successful empty boundary, and focus on the named workspace.
- Build: `npm run build` → **PASS**, 40 modules, 330.95 kB JavaScript and 16.36 kB CSS before gzip.
- Full regression: `CODEDNA_HINDSIGHT_AUTOSTART=0 .\.venv\Scripts\python.exe -m pytest backend\tests -q` → **33 passed**; `npm test -- --run` → **72 passed across 5 files**; `npm run build` → **PASS**, 40 modules, 331.01 kB JavaScript and 16.36 kB CSS before gzip.
- Live app: the prior local listeners were no longer running, so the API and Vite were restarted with provider autostart disabled. API health returned `ok`, Hindsight truthfully remained `unavailable`, and Review Workspace plus Memory Lab each returned HTTP 200.
- Provider safety: the manual action calls only application-owned status/result GETs. It cannot start Hindsight, Gemini, a review, or either comparison branch.
- Next: cover a failed manual status read and a claim that appears during that manual boundary in both workspaces.

### 2026-11-07 — Ambiguity-safe creation response recovery

- Goal: Bound a lost or hung creation response without risking a duplicate review/comparison POST or provider call.
- Implemented: review and comparison creation responses abort after 10 seconds, then perform three short GET-only same-PR/same-kind active-claim checks. A visible claim is returned as reattached work and normal same-ID polling continues. If no claim is visible, a dedicated uncertainty error clears the page's exact-PR readiness marker, disables creation, and instructs the user to reload for reconciliation; the client never automatically replays the POST.
- Focused checks: `npm test -- --run src/ui.test.tsx -t "lost review-creation|lost creation response"` → **2 passed, 53 skipped**. Tests prove a lost response with a committed claim completes after exactly one POST and one reconciliation read beyond initial recovery; the no-claim case performs exactly one POST plus three reconciliation reads, displays the truthful uncertainty, and leaves creation disabled.
- Build: `npm run build` → **PASS**, 40 modules, 330.05 kB JavaScript and 16.36 kB CSS before gzip.
- Full regression: `CODEDNA_HINDSIGHT_AUTOSTART=0 .\.venv\Scripts\python.exe -m pytest backend\tests -q` → **33 passed**; `npm test -- --run` → **71 passed across 5 files**; `npm run build` → **PASS**, 40 modules, 330.05 kB JavaScript and 16.36 kB CSS before gzip.
- Live app: after Vite hot reload, the existing API returned `ok`, Hindsight truthfully remained `unavailable`, and Review Workspace returned HTTP 200.
- Provider safety: reconciliation reads application-owned SQLite job state only. No timeout path issues a second creation request, starts a second provider branch, or treats absence during an outage as proof that no backend work exists.
- Next: replace the reload requirement with an explicit GET-only creation-status reconciliation action.

### 2026-11-07 — Bounded background-job read lifetime

- Goal: Prevent a hung job-status or saved-recovery GET from stranding observable work while preserving the atomic creation boundary.
- Implemented: job status, same-PR active discovery, latest completed review/comparison recovery, and repository active-work summary now use a shared 10-second abortable read boundary. Status timeout is classified as transient and reconnects to the unchanged job ID with existing 1/2/4-second recovery; initial saved recovery surfaces its existing GET-only actionable error. Job-creation POSTs are intentionally unchanged and never automatically replayed.
- Focused checks: `npm test -- --run src/ui.test.tsx -t "timed-out active review|hung saved-review|reattaches to an active review"` → **3 passed, 50 skipped**. The new cases prove one hung status GET aborts then completes through exactly one same-ID retry, and one hung active-discovery GET becomes an actionable saved-recovery error; both issue zero POSTs.
- Full regression: `CODEDNA_HINDSIGHT_AUTOSTART=0 .\.venv\Scripts\python.exe -m pytest backend\tests -q` → **33 passed**; `npm test -- --run` → **69 passed across 5 files**; `npm run build` → **PASS**, 40 modules, 329.27 kB JavaScript and 16.36 kB CSS before gzip.
- Live app: after Vite hot reload, the existing API returned `ok`, Hindsight truthfully remained `unavailable`, and the overview returned HTTP 200.
- Provider safety: abort/retry applies only to application read contracts. It neither cancels backend provider work nor creates a replacement review/comparison.
- Next: reconcile an ambiguous creation response through active-job discovery before allowing any new POST.

### 2026-11-07 — Bounded application-health request lifetime

- Goal: Prevent an application-health fetch that never settles from permanently holding the global observer's single-flight guard and manual recovery control.
- Implemented: each health GET receives its own abort signal and a 10-second browser timeout. Abort follows the existing application-health failure path, retains last-known-good state, releases `healthChecking`, schedules normal backoff, and permits `Check health again`; provider cleanup aborts any outstanding request on unmount.
- Focused checks: `npm test -- --run src/workspace.test.tsx` → **5 passed**. The new deterministic fake-timer case proves no early timeout at 9,999 ms, abort/fail-closed transition at 10,000 ms, guard release, and successful manual recovery through a second GET.
- Regression correction: the first final frontend run **FAILED 1/67** because an existing overview assertion synchronously queried the independently loaded empty active-work region. Changing that assertion to await the region's documented asynchronous read boundary fixed the test without altering product behavior; the exact rerun passed.
- Full regression: `CODEDNA_HINDSIGHT_AUTOSTART=0 .\.venv\Scripts\python.exe -m pytest backend\tests -q` → **33 passed**; final `npm test -- --run` → **67 passed across 5 files**; final `npm run build` → **PASS**, 40 modules, 329.03 kB JavaScript and 16.36 kB CSS before gzip.
- Live app: after Vite hot reload, the existing API returned `ok`, Hindsight truthfully remained `unavailable`, and the overview returned HTTP 200.
- Provider safety: aborting a browser request neither starts nor retries Hindsight/Gemini work. The health endpoint remains a read-only application-state contract.
- Next: bound hung read-only background-job status/recovery GETs without automatically replaying job creation.

### 2026-11-07 — Manual application-health reconciliation

- Goal: Let a judge or keyboard user reconcile an unknown memory state immediately instead of waiting through automatic backoff.
- Implemented: the workspace exposes its existing health observer through a single-flight manual action. The shell renders `Check health again` only after an application-health read failure, disables and relabels it while pending, cancels the scheduled backoff read, and focuses the persistent memory status after success or failure.
- Focused checks: `npm test -- --run src/workspace.test.tsx src/ui.test.tsx -t "health|Hindsight first becomes ready|pauses health"` → **8 passed, 47 skipped**; dedicated manual recovery coverage verifies two total health GETs, disabled duplicate activation, successful recovery, and deterministic focus restoration.
- Full regression: `CODEDNA_HINDSIGHT_AUTOSTART=0 .\.venv\Scripts\python.exe -m pytest backend\tests -q` → **33 passed**; `npm test -- --run` → **66 passed across 5 files**; `npm run build` → **PASS**, 40 modules, 328.87 kB JavaScript and 16.36 kB CSS before gzip.
- Live app: after Vite hot reload, the existing API returned `ok`, Hindsight truthfully remained `unavailable`, and the overview returned HTTP 200.
- Provider safety: manual reconciliation calls only the existing application `GET /api/health` contract. It does not start or probe Hindsight directly, call Gemini, submit jobs, or enable paid usage.
- Next: bound a health fetch that never settles so the single-flight observer always becomes recoverable.

### 2026-11-07 — Bounded application-health failure recovery

- Goal: Avoid indefinite two-second traffic while the application health endpoint is unreachable without weakening conservative memory gating or visibility recovery.
- Implemented: consecutive request failures now retry after 2/4/8/16/30 seconds and remain capped at 30 seconds. Any successful health response resets the failure count; a visibility return still cancels the pending timer and performs one immediate read-only reconciliation.
- Focused checks: `npm test -- --run src/workspace.test.tsx` → **4 passed**. Tests verify increasing delays, the 30-second cap, reset after a successful unavailable response, preservation of the fail-closed state, and existing hidden/visible behavior.
- Full regression: `CODEDNA_HINDSIGHT_AUTOSTART=0 .\.venv\Scripts\python.exe -m pytest backend\tests -q` → **33 passed**; `npm test -- --run` → **66 passed across 5 files**; `npm run build` → **PASS**, 40 modules, 328.34 kB JavaScript and 16.10 kB CSS before gzip.
- Live app: after Vite hot reload, the existing API returned `ok`, Hindsight truthfully remained `unavailable`, and the overview returned HTTP 200.
- Provider safety: the schedule applies only to `GET /api/health`; it does not start Hindsight, call Gemini, create jobs, or enable paid usage.
- Next: expose a keyboard-accessible read-only retry action when the application-health read is failing.

### 2026-11-07 — Distinct application-health failure state

- Goal: Distinguish inability to read application health from a successful health response that confirms Hindsight is unavailable, without allowing stale readiness to enable memory work.
- Implemented: the workspace keeps the last successful health payload and observation time, records request failure independently, and derives an unavailable effective memory state whenever that read fails. The shell announces `Memory status unknown` plus the failed-current-check detail for application/API failures; a successful response with unavailable Hindsight remains `Memory unavailable`.
- Focused checks: `npm test -- --run src/workspace.test.tsx src/ui.test.tsx` → **53 passed across 2 files**. Coverage proves a ready cached payload cannot keep memory enabled after a failed read, the successful timestamp is preserved, successful unavailable responses remain distinct, and successful reconciliation clears read failure.
- Full regression: `CODEDNA_HINDSIGHT_AUTOSTART=0 .\.venv\Scripts\python.exe -m pytest backend\tests -q` → **33 passed**; `npm test -- --run` → **64 passed across 5 files**; `npm run build` → **PASS**, 40 modules, 328.29 kB JavaScript and 16.10 kB CSS before gzip.
- Live app: after Vite hot reload, the existing API returned `ok`, Hindsight truthfully remained `unavailable`, and the overview returned HTTP 200.
- Provider safety: this changes only interpretation of the existing read-only application-health request. It starts no Hindsight process, Gemini call, review job, or paid usage.
- Next: add bounded backoff for consecutive application-health transport failures while preserving visibility-return reconciliation.

### 2026-11-06 — Inspectable dependency health freshness

- Goal: Let judges distinguish current Hindsight state from an older successful browser observation without adding a provider probe or noisy accessibility announcements.
- Implemented: every successful `/api/health` response records an ISO browser observation time; the shell renders it as localized semantic `time` next to the Hindsight indicator. Failed reads retain the previous successful timestamp. The status role now wraps only the controlled dependency label, leaving the frequently changing timestamp outside the polite live region.
- Focused checks: `npm test -- --run src/workspace.test.tsx src/ui.test.tsx -t "health|Hindsight first becomes ready|pauses health"` → **4 passed, 47 skipped**. Tests prove a failed read preserves the timestamp, a later successful visible reconciliation advances it, and the rendered semantic time is not inside the live status element.
- Build correction: the first `npm run build` **FAILED** because the component assertion's optional `querySelector` result was not narrowed before `contains`. An explicit fail-fast guard corrected only the test typing; the final build passed.
- Full regression: `CODEDNA_HINDSIGHT_AUTOSTART=0 .\.venv\Scripts\python.exe -m pytest backend\tests -q` → **33 passed**; `npm test -- --run` → **62 passed across 5 files**; `npm run build` → **PASS**, 40 modules, 328.13 kB JavaScript and 16.10 kB CSS before gzip.
- Live app: the existing API and Vite listeners remained healthy after hot reload; API returned `ok`, the overview returned HTTP 200, and Hindsight truthfully remained `unavailable` without provider autostart.
- Provider safety: this slice only annotates already scheduled application-health responses; it adds no request, provider startup, Gemini call, job creation, or paid usage.
- Next: distinguish health transport failure from a successful unavailable dependency report while keeping both fail-closed.

### 2026-11-06 — Continuous visible-tab Hindsight health

- Goal: Prevent a browser that once observed `ready` from displaying stale connected state after the local dependency later becomes unavailable.
- Implemented: the workspace health observer now continues read-only checks every 30 seconds after readiness, keeps the existing two-second cadence for starting/unavailable/error states, allows only one in-flight request, cancels timers while hidden, reconciles immediately on visibility return, and removes timer/listener state on unmount.
- Focused checks: the first `npm test -- --run src/workspace.test.tsx` **FAILED 2/2** because fake timers also paused Testing Library's polling helper. Replacing those waits with explicit React microtask flushing produced **2 passed** and verified ready-to-unavailable transition, zero hidden checks, and one immediate visible reconciliation.
- Regression correction: the first full frontend run **FAILED 1/61** when comparison recovery rendered its result before the passive focus effect reliably committed focus. The focused rerun reproduced it. Moving the existing saved-recovery focus lifecycle to a layout effect made the render/focus boundary deterministic; its focused rerun passed and the final full suite passed.
- Full regression: `CODEDNA_HINDSIGHT_AUTOSTART=0 .\.venv\Scripts\python.exe -m pytest backend\tests -q` → **33 passed**; `npm test -- --run` → **61 passed across 5 files**; `npm run build` → **PASS**, 40 modules, 327.85 kB JavaScript and 16.10 kB CSS before gzip.
- Live app: the existing API and Vite listeners remained healthy after hot reload; API returned `ok`, the browser route returned HTTP 200, and Hindsight truthfully remained `unavailable` without provider autostart.
- Provider safety: the browser calls only the existing application health endpoint. The endpoint reports API-owned state; these checks do not start Hindsight, call Gemini, create jobs, or enable paid usage.
- Next: expose the latest successful health observation time beside the dependency indicator.

### 2026-11-06 — Explicit empty saved-recovery outcome

- Goal: Make a successful manual recovery with no active or persisted work understandable without turning a normal empty state into an error.
- Implemented: Review Workspace and Memory Lab now use their existing polite/atomic live region to announce an exact task-specific empty outcome after manual saved-recovery success. Each message confirms that no provider work started; active-job reattachment and persisted-result restoration do not emit it. The message clears before new work and on PR/selection recovery changes, while keyboard focus remains on the named workspace.
- Initial focused check: `npm test -- --run src/ui.test.tsx -t "announces an empty saved"` **FAILED 2/2** because the assertions assumed the page's live region was the only status element, but the shell intentionally also exposes memory health as status. The assertions were narrowed to the status element with the exact completion text; the rerun **passed 2/2**.
- Full regression: `CODEDNA_HINDSIGHT_AUTOSTART=0 .\.venv\Scripts\python.exe -m pytest backend\tests -q` → **33 passed**; `npm test -- --run` → **59 passed across 4 files**; `npm run build` → **PASS**, 40 modules, 327.61 kB JavaScript and 16.10 kB CSS before gzip.
- Live app: the existing local API and Vite listeners remained healthy; API returned `ok`, Hindsight truthfully remained `unavailable`, and both updated routes returned HTTP 200.
- Provider safety: this slice adds only local state, one existing live-region message, and deterministic mocked regressions. It issues zero creation POSTs and no Hindsight, Gemini, or paid request.
- Next: keep a once-ready Hindsight health indicator current through low-frequency visible-tab checks.

### 2026-11-06 — Saved-recovery retry focus

- Goal: Keep keyboard users anchored when a task-specific saved-recovery retry removes its initiating control.
- Implemented: Review Workspace now focuses `Review findings` after a restored result, and Memory Lab focuses `Guardrails`; repeated failures focus the recreated task-specific retry button. A successful empty read focuses the named workspace, and route/selection changes cancel pending focus intent.
- Initial focused check: the first `npm test -- --run src/ui.test.tsx -t "actionable.*recovery fails|retries saved.*recovery"` run **FAILED 1/4** because deferred animation-frame focus remained on the document body after review restoration. Applying focus directly once the recovery boundary settled corrected the behavior; the rerun **passed 4/4**.
- Full regression: `CODEDNA_HINDSIGHT_AUTOSTART=0 .\.venv\Scripts\python.exe -m pytest backend\tests -q` → **33 passed**; `npm test -- --run` → **57 passed across 4 files**; `npm run build` → **PASS**, 40 modules, 327.26 kB JavaScript and 16.10 kB CSS before gzip.
- Live app: the prior listeners were absent, so API and Vite were restarted in hidden local processes with `CODEDNA_DEMO_SCENE=evolved` and `CODEDNA_HINDSIGHT_AUTOSTART=0`. Health returned `ok`, Hindsight truthfully remained `unavailable`, and both updated routes returned HTTP 200.
- Provider safety: focus restoration changes only client state and DOM focus; it adds no API, Hindsight, Gemini, or paid request.
- Next: announce a successful manual recovery that finds no persisted result so the workspace fallback has an explicit outcome.

### 2026-11-06 — GET-only saved-recovery retry

- Goal: Let users recheck persisted review/comparison work after a transient initial recovery failure before choosing a creation POST.
- Implemented: task-specific `Retry saved review recovery` and `Retry saved comparison recovery` actions rerun the existing exact-PR active/latest recovery effects; Review Workspace also reloads its PR record, while Memory Lab preserves its independently loaded repository PR list. The failure state clears during the retry; success removes the alert/action and restores the saved result. Starting new work also clears stale recovery-failure UI.
- Focused checks: `npm test -- --run src/ui.test.tsx -t "retries saved.*recovery"` → **2 passed, 44 skipped**; `npm run build` → **PASS**, 40 modules, 326.57 kB JavaScript and 16.10 kB CSS before gzip. Each test injects one active-job GET failure, retries successfully, restores the latest result, verifies two active reads plus one latest read, and proves zero POSTs.
- Full regression: `CODEDNA_HINDSIGHT_AUTOSTART=0 .\.venv\Scripts\python.exe -m pytest backend\tests -q` → **33 passed**; `npm test -- --run` → **57 passed across 4 files**; `npm run build` → **PASS**, 40 modules, 326.57 kB JavaScript and 16.10 kB CSS before gzip.
- Live app: API health returned `ok`, Hindsight remained truthfully `unavailable`, and both retry-enabled workspaces returned HTTP 200 after Vite hot reload.
- Provider safety: the retry invokes only existing PR/active/latest GET contracts and cannot start Hindsight/Gemini or paid usage.
- Next: restore keyboard focus deterministically after retry success or repeated failure.

### 2026-11-06 — Actionable initial recovery failures

- Goal: Ensure a cleared busy state never leaves an ambiguous generic error after saved review/comparison recovery fails.
- Implemented: Review Workspace and Memory Lab now name the failed recovery operation, include the sanitized server detail, explicitly state that recovery started no review/comparison provider work, and point to the run control's dependency precondition. Each exact-PR busy state clears and the normal creation control becomes usable when its existing Hindsight rule allows.
- Focused checks: `npm test -- --run src/ui.test.tsx -t "actionable.*recovery fails"` → **2 passed, 42 skipped**; `npm run build` → **PASS**, 40 modules, 326.14 kB JavaScript and 16.10 kB CSS before gzip. Tests inject active-job GET failures and verify task-specific alerts, cleared busy state, enabled controls, and zero POSTs.
- Full regression: `CODEDNA_HINDSIGHT_AUTOSTART=0 .\.venv\Scripts\python.exe -m pytest backend\tests -q` → **33 passed**; `npm test -- --run` → **55 passed across 4 files**; `npm run build` → **PASS**, 40 modules, 326.14 kB JavaScript and 16.10 kB CSS before gzip.
- Live app: API health returned `ok`, Hindsight remained truthfully `unavailable`, and both Review Workspace and Memory Lab returned HTTP 200 after Vite hot reload.
- Provider safety: failures and assertions are deterministic frontend mocks; no external request, paid usage, or fabricated Hindsight result was introduced.
- Next: provide GET-only recovery retry actions so a user can recheck persisted work before choosing creation.

### 2026-11-06 — Memory Lab comparison busy-region semantics

- Goal: Expose Memory Lab's comparison-control readiness without conflating it with the independently loaded fixture catalog.
- Implemented: a named `Comparison workspace` region now carries `aria-busy=true` during pull-request loading or persisted comparison recovery and clears when that exact-PR boundary settles. The fixture catalog keeps its own separate `aria-busy`; visible loading/restoration notes and the single polite/atomic live status remain unchanged.
- Focused checks: `npm test -- --run src/ui.test.tsx -t "comparison creation disabled"` → **1 passed, 41 skipped**; `npm run build` → **PASS**, 40 modules, 325.83 kB JavaScript and 16.10 kB CSS before gzip. The test holds latest-result recovery open and verifies comparison-region busy state, one matching status announcement, disabled creation, zero POSTs, and final readiness.
- Full regression: `CODEDNA_HINDSIGHT_AUTOSTART=0 .\.venv\Scripts\python.exe -m pytest backend\tests -q` → **33 passed**; `npm test -- --run` → **53 passed across 4 files**; `npm run build` → **PASS**, 40 modules, 325.83 kB JavaScript and 16.10 kB CSS before gzip.
- Live app: the prior listeners were absent, so the API and Vite were restarted in hidden local processes with `CODEDNA_DEMO_SCENE=evolved` and `CODEDNA_HINDSIGHT_AUTOSTART=0`. Health returned `ok`, Hindsight truthfully remained `unavailable`, the catalog returned two cases, and Memory Lab returned HTTP 200.
- Provider safety: this is semantic presentation over existing GET-only recovery; it adds no request, model call, or paid usage.
- Next: audit recovery failures after busy state clears so each workspace leaves a clear task-specific next action.

### 2026-11-06 — Review Workspace busy-region semantics

- Goal: Make Review Workspace's control-readiness boundary explicit to visual and assistive-technology users without adding duplicate announcements.
- Implemented: the named `Review workspace` region now exposes `aria-busy=true` throughout the combined pull-request load and active/latest persisted recovery, then clears only when that boundary settles. The existing visible loading note and single polite/atomic live status remain unchanged.
- Focused check: `npm test -- --run src/ui.test.tsx -t "review creation disabled"` → **1 passed, 41 skipped**. The test holds recovery open, verifies the busy region, disabled creation, visible loading state, exactly one matching status announcement, zero POSTs, and the final ready state.
- Full regression: `CODEDNA_HINDSIGHT_AUTOSTART=0 .\.venv\Scripts\python.exe -m pytest backend\tests -q` → **33 passed**; `npm test -- --run` → **53 passed across 4 files**; `npm run build` → **PASS**, 40 modules, 325.74 kB JavaScript and 16.10 kB CSS before gzip.
- Live app: API health returned `ok`, Hindsight remained truthfully `unavailable`, and Review Workspace returned HTTP 200 after Vite hot reload.
- Provider safety: the change is semantic presentation over the existing GET-only recovery boundary; it adds no request and no Hindsight/Gemini work.
- Next: give Memory Lab's comparison controls an equivalent busy region while keeping fixture-catalog activity separate.

### 2026-11-06 — Review recovery start barrier

- Goal: Close the Review Workspace control-readiness gap with the same exact-PR recovery invariant already verified in Memory Lab.
- Implemented: Review Workspace clears its recovered-PR marker on route change and enables `Run CodeDNA Review` only after pull-request loading plus active/latest persisted recovery complete for that exact PR. Recovery remains GET-only and cannot start Hindsight/Gemini work.
- Test hardening: the reused-review announcement now uses a controlled status-poll gate instead of a 100 ms timer, and a new latest-review gate proves the run control remains disabled with zero POSTs until recovery finishes.
- Focused checks: `npm test -- --run src/ui.test.tsx -t "starting a review reuses|review creation disabled"` → **2 passed, 40 skipped**; `npm run build` → **PASS**, 40 modules, 325.68 kB JavaScript and 16.10 kB CSS before gzip.
- Regression finding: the first full frontend run **FAILED 1/53** because an older Memory Lab trace test clicked while its newly enforced recovery barrier still disabled the control. Waiting for the enabled state corrected the test without changing production behavior.
- Full regression: `CODEDNA_HINDSIGHT_AUTOSTART=0 .\.venv\Scripts\python.exe -m pytest backend\tests -q` → **33 passed**; two consecutive `npm test -- --run` executions → **53 passed across 4 files** each; final `npm run build` → **PASS**, 40 modules, 325.68 kB JavaScript and 16.10 kB CSS before gzip.
- Live app: API health returned `ok`, Hindsight remained truthfully `unavailable`, the evaluation catalog returned two cases, and Review Workspace returned HTTP 200 after Vite hot reload.
- Provider safety: all new tests use mocked GET recovery and issue no external provider request; no paid service was enabled and no Hindsight result was fabricated.
- Next: make the combined Review Workspace load/recovery state explicit as one nonduplicative busy region.

### 2026-11-06 — Comparison recovery start barrier

- Goal: Make reused-comparison announcements deterministic while preserving the guarantee that recovery cannot race a new comparison start.
- Initial finding: replacing the test's 500 ms delay with a controlled polling gate first **FAILED** because the run control could briefly enable before selected-PR recovery began; a fast click was then followed by recovery resetting the active stage. This exposed a production race rather than only a flaky test.
- Implemented: Memory Lab now tracks the PR whose persisted active/latest recovery has completed and keeps `Run comparison` disabled until it matches the selected PR. Reattachment and latest-result recovery remain GET-only and start no Hindsight/Gemini work.
- Test hardening: the reused-work regression now controls completion with an explicit promise gate, and a new regression holds latest-result recovery open to prove the run control stays disabled and issues zero POSTs.
- Focused checks: `npm test -- --run src/ui.test.tsx -t "reuses existing provider work|persisted recovery completes"` → **3 passed, 38 skipped**; `npm run build` → **PASS**, 40 modules, 325.64 kB JavaScript and 16.10 kB CSS before gzip.
- Full regression: `CODEDNA_HINDSIGHT_AUTOSTART=0 .\.venv\Scripts\python.exe -m pytest backend\tests -q` → **33 passed**; two consecutive `npm test -- --run` executions → **52 passed across 4 files** each; final `npm run build` → **PASS**, 40 modules, 325.64 kB JavaScript and 16.10 kB CSS before gzip.
- Live app: API health returned `ok`, Hindsight remained truthfully `unavailable`, the evaluation catalog returned two cases, and Memory Lab returned HTTP 200 after Vite hot reload.
- Provider safety: all new coverage uses mocked GET recovery and issues no external provider request; paid usage remains disabled and Hindsight results were not fabricated.
- Next: audit Review Workspace for the analogous ordering risk before changing its control contract.

### 2026-11-06 — Specific selected-fixture semantics

- Goal: Expose the selected fixture link as the current page rather than as an unspecified current item.
- Implemented: the active case link now sets `aria-current="page"`; inactive fixture links omit the attribute, and the repository/held-out-PR-specific accessible name remains unchanged.
- Focused check: `npm test -- --run src/ui.test.tsx -t "opens a recorded fixture"` → **1 passed, 39 skipped**.
- Backend regression: `CODEDNA_HINDSIGHT_AUTOSTART=0 .\.venv\Scripts\python.exe -m pytest backend\tests -q` → **33 passed**.
- Frontend regression: the first full run again had the unrelated existing-comparison reattachment announcement complete before its assertion; its immediate focused rerun passed (**1 passed, 39 skipped**) and `npm test -- --run` then passed **51 tests across 4 files**.
- Frontend build: `npm run build` → **PASS**, 40 modules, 325.57 kB JavaScript and 16.10 kB CSS before gzip.
- Live app: API health returned `ok`, Hindsight remained truthfully `unavailable`, the catalog returned two cases, and Memory Lab returned HTTP 200 after Vite hot reload.
- Provider safety: this semantic attribute change adds no API, Hindsight, or Gemini request.
- Next: stabilize the repeatedly observed reattachment-announcement timing regression.

### 2026-11-06 — Unambiguous fixture navigation links

- Goal: Make repeated fixture navigation controls distinguishable to assistive technology without lengthening their visible labels.
- Implemented: each link now exposes an accessible name containing its action/state, repository name, and held-out PR number; visible `Open case` / `Case selected` text and backend-owned routes are unchanged.
- Focused check: `npm test -- --run src/ui.test.tsx -t "recorded held-out|opens a recorded fixture"` → **2 passed, 38 skipped**.
- Backend regression: `CODEDNA_HINDSIGHT_AUTOSTART=0 .\.venv\Scripts\python.exe -m pytest backend\tests -q` → **33 passed**.
- Frontend regression: the first full run had one unrelated reattachment-announcement timing miss; its immediate focused rerun passed (**1 passed, 39 skipped**) and `npm test -- --run` then passed **51 tests across 4 files**.
- Frontend build: `npm run build` → **PASS**, 40 modules, 325.57 kB JavaScript and 16.10 kB CSS before gzip.
- Live app: API health returned `ok`, Hindsight remained truthfully `unavailable`, the catalog returned two cases, and Memory Lab returned HTTP 200 after Vite hot reload.
- Provider safety: accessible naming changes only rendered link metadata and adds no API, Hindsight, or Gemini request.
- Next: use the specific `page` value for the selected link's `aria-current` state.

### 2026-11-06 — Explicit outcomes in catalog announcements

- Goal: Make a changed stored result's pass/fail state unambiguous in the existing polite live region.
- Implemented: automatic catalog-refresh announcements now say `Passed` or `Needs attention` from the validated result Boolean before the exact passed/total guardrail count. Unchanged responses still preserve the single comparison-complete announcement.
- Focused check: `npm test -- --run src/ui.test.tsx -t "refreshes the fixture catalog after|does not announce an unchanged"` → **2 passed, 38 skipped**.
- Full regression: `CODEDNA_HINDSIGHT_AUTOSTART=0 .\.venv\Scripts\python.exe -m pytest backend\tests -q` → **33 passed**; `npm test -- --run` → **51 passed across 4 files**.
- Frontend build: `npm run build` → **PASS**, 40 modules, 325.46 kB JavaScript and 16.10 kB CSS before gzip.
- Live app: the prior local listeners were no longer present, so the API and Vite were restarted in hidden local processes with `CODEDNA_DEMO_SCENE=evolved` and `CODEDNA_HINDSIGHT_AUTOSTART=0`. Health returned `ok`, Hindsight truthfully returned `unavailable`, the catalog returned two cases, and Memory Lab returned HTTP 200.
- Provider safety: the announcement is derived from the existing sanitized catalog response and adds no request or Hindsight/Gemini work.
- Next: make repeated fixture navigation links uniquely named for assistive technology.

### 2026-11-05 — Explicit stored comparison outcomes

- Goal: Make a stored evaluation's outcome understandable without color or guardrail-ratio arithmetic.
- Implemented: each completed fixture now renders a strong textual `Passed` or `Needs attention` label from the API client's validated `passed` Boolean, immediately before its existing passed/total count. Missing results retain the honest no-comparison state.
- Focused check: `npm test -- --run src/ui.test.tsx -t "recorded held-out|refreshes a healthy fixture catalog"` → **2 passed, 38 skipped**. The cases verify two passing labels and replacement with `Needs attention` after a GET-only catalog refresh.
- Full regression: `CODEDNA_HINDSIGHT_AUTOSTART=0 .\.venv\Scripts\python.exe -m pytest backend\tests -q` → **33 passed**; `npm test -- --run` → **51 passed across 4 files**.
- Frontend build: `npm run build` → **PASS**, 40 modules, 325.37 kB JavaScript and 16.10 kB CSS before gzip.
- Live app: the prior listeners were absent, so the API and Vite were restarted in hidden local processes with `CODEDNA_DEMO_SCENE=evolved` and `CODEDNA_HINDSIGHT_AUTOSTART=0`. Health returned `ok`, Hindsight truthfully returned `unavailable`, the catalog returned two cases, and Memory Lab returned HTTP 200.
- Provider safety: the label is derived from already validated catalog data and adds no API, Hindsight, or Gemini request.
- Next: add the explicit result outcome to the existing automatic catalog-update announcement.

### 2026-11-05 — Semantic stored-comparison times

- Goal: Make each fixture result's persisted update time machine-readable without changing its localized judge-facing text.
- Implemented: stored comparison `updated_at` values now render inside HTML `time` elements using the API client's canonical validated ISO UTC value. Missing or malformed values remain omitted by existing normalization.
- Initial focused check: **FAILED** because the expected test selectors used source timestamps without the normalizer's `.000Z`; assertions were corrected to the actual canonical contract without changing production behavior.
- Focused rerun: `npm test -- --run src/ui.test.tsx -t "recorded held-out|refreshes a healthy fixture catalog"` → **2 passed, 38 skipped**.
- Full regression: `CODEDNA_HINDSIGHT_AUTOSTART=0 .\.venv\Scripts\python.exe -m pytest backend\tests -q` → **33 passed**; `npm test -- --run` → **51 passed across 4 files**.
- Frontend build: `npm run build` → **PASS**, 40 modules, 325.30 kB JavaScript and 16.10 kB CSS before gzip.
- Live app: API health returned `ok`, Hindsight remained truthfully `unavailable`, the catalog returned two cases, and Memory Lab returned HTTP 200.
- Provider safety: this is semantic markup over already validated catalog metadata and adds no network or provider work.
- Next: state each stored evaluation's pass/fail outcome explicitly beside its guardrail count.

### 2026-11-05 — Fixture-to-job correlation

- Goal: Let judges correlate each catalog guardrail result with the persisted comparison job that produced it.
- Implemented: Memory Lab renders the existing frontend-validated opaque `job_id` beside each latest stored result in code styling. Refresh replaces the ID when SQLite returns a newer result; fixtures without a completed comparison show no job ID.
- Focused check: `npm test -- --run src/ui.test.tsx -t "recorded held-out|refreshes a healthy fixture catalog"` → **2 passed, 38 skipped**; the run completed after a long host pause and verified both initial IDs plus replacement by `job-acme-new-proof`.
- Regression: backend `CODEDNA_HINDSIGHT_AUTOSTART=0 .\.venv\Scripts\python.exe -m pytest backend\tests -q` → **33 passed**. The first combined frontend run was disrupted by another multi-minute host pause and produced unrelated timer/worker failures; immediate `npm test -- --run` rerun → **51 passed across 4 files**.
- Frontend build: `npm run build` → **PASS**, 40 modules, 325.17 kB JavaScript and 16.10 kB CSS before gzip.
- Live app: API health returned `ok`, Hindsight remained truthfully `unavailable`, the catalog returned two cases, and Memory Lab returned HTTP 200.
- Provider safety: job IDs already arrive in the read-only catalog, pass the existing bounded validator, and add no job-status or provider request.
- Next: make each stored comparison update time machine-readable with semantic `time` markup.

### 2026-11-05 — Explicit last-known-good fixture state

- Goal: Prevent retained fixture rows from being mistaken for a successful latest read after catalog refresh recovery is exhausted.
- Implemented: a failed refresh with prior data now displays `Showing last-known-good fixture data`, repeats the preserved check time as a machine-readable `time`, and states that the failed refresh did not replace the rows. Initial-load failure does not show the fallback label because no trusted catalog exists.
- Focused check: `npm test -- --run src/ui.test.tsx -t "preserves the last fixture catalog|retries an exhausted fixture catalog"` → **2 passed, 38 skipped**.
- Regression: backend `CODEDNA_HINDSIGHT_AUTOSTART=0 .\.venv\Scripts\python.exe -m pytest backend\tests -q` → **33 passed**. The first full frontend run had one unrelated overview empty-state timing miss; immediate `npm test -- --run` rerun → **51 passed across 4 files**.
- Frontend build: `npm run build` → **PASS**, 40 modules, 325.06 kB JavaScript and 16.03 kB CSS before gzip.
- Live app: API health returned `ok`, Hindsight remained truthfully `unavailable`, the catalog returned two cases, and Memory Lab returned HTTP 200.
- Provider safety: the stale label is derived entirely from retained successful browser state and adds no request or provider work.
- Next: display each fixture's sanitized latest comparison job ID for correlation with persisted background work.

### 2026-11-05 — Accessible fixture-catalog busy state

- Goal: Expose catalog loading/refresh activity without hiding previously verified fixture data or implying a new successful read.
- Implemented: the evaluation-fixture region now sets `aria-busy` for initial and refresh cycles. Initial activity says `Loading fixture catalog`; later cycles say `Refreshing fixture catalog` while existing rows and `Last checked` remain present. Busy resets on success or exhausted failure.
- Focused check: `npm test -- --run src/ui.test.tsx -t "refreshes a healthy fixture catalog"` → **1 passed, 39 skipped**. The case verifies initial/refresh busy transitions, retained rows/time during refresh, updated result, focus restoration, two GETs, and zero POSTs.
- Full regression: `CODEDNA_HINDSIGHT_AUTOSTART=0 .\.venv\Scripts\python.exe -m pytest backend\tests -q` → **33 passed**; `npm test -- --run` → **51 passed across 4 files**.
- Frontend build: `npm run build` → **PASS**, 40 modules, 324.84 kB JavaScript and 15.97 kB CSS before gzip.
- Live app: API health returned `ok`, Hindsight remained truthfully `unavailable`, the catalog returned two cases, and Memory Lab returned HTTP 200.
- Provider safety: `aria-busy` and activity wording are presentation state over the existing bounded catalog GET cycle and add no request or provider work.
- Next: explicitly label retained rows as last-known-good after refresh recovery is exhausted.

### 2026-11-05 — Inspectable fixture-catalog freshness

- Goal: Let judges distinguish a freshly read SQLite catalog from an older page view without implying that Hindsight or Gemini was contacted.
- Implemented: every successful catalog GET records an ISO observation time and renders a localized `Last checked` HTML `time`. Failed bounded refreshes preserve the previous time alongside last-known-good fixture rows.
- Focused check: `npm test -- --run src/ui.test.tsx -t "recorded held-out|preserves the last fixture catalog"` → **2 passed, 38 skipped**. Coverage verifies a parseable timestamp after success and exact timestamp preservation after four failed refresh attempts.
- Full regression: `CODEDNA_HINDSIGHT_AUTOSTART=0 .\.venv\Scripts\python.exe -m pytest backend\tests -q` → **33 passed**; `npm test -- --run` → **51 passed across 4 files**.
- Frontend build: `npm run build` → **PASS**, 40 modules, 324.79 kB JavaScript and 15.97 kB CSS before gzip.
- Live app: API health returned `ok`, Hindsight remained truthfully `unavailable`, the catalog returned two cases, and Memory Lab returned HTTP 200.
- Provider safety: the timestamp is browser-side observation metadata for the existing catalog GET and does not imply provider availability or add a request.
- Next: expose catalog load/refresh activity through `aria-busy` while keeping trusted rows and their prior timestamp present.

### 2026-11-05 — Material catalog-result announcement

- Goal: Make an automatic fixture-result update perceivable to assistive technology without repeating completion status or announcing unchanged data.
- Implemented: the existing persistent polite/atomic Memory Lab region now compares the selected fixture's stored job ID, pass state, counts, and update time. A material change announces the repository and exact passed/total guardrail count; an unchanged refresh leaves `Comparison complete` intact. Manual refresh and failure focus/error behavior remain unchanged.
- Focused checks: `npm test -- --run src/ui.test.tsx -t "fixture result|after its comparison"` → **2 passed, 38 skipped**; `npm test -- --run src/ui.test.tsx` → **40 passed**.
- Full regression: `CODEDNA_HINDSIGHT_AUTOSTART=0 .\.venv\Scripts\python.exe -m pytest backend\tests -q` → **33 passed**; `npm test -- --run` → **51 passed across 4 files**.
- Frontend build: `npm run build` → **PASS**, 40 modules, 324.60 kB JavaScript and 15.92 kB CSS before gzip.
- Initial check: the first focused run exposed ambiguous test selection between the global memory status and page live region; the assertion was narrowed to the announcement text. One unrelated catalog-focus timing case also missed its window in that run and passed on the immediate full-file rerun.
- Live app: API health returned `ok`, Hindsight remained truthfully `unavailable`, the catalog returned two cases, and Memory Lab returned HTTP 200.
- Provider safety: announcement logic compares already fetched sanitized records in the browser and adds no request of any kind.
- Next: show a visible catalog `Last checked` time sourced only from successful GET completion.

### 2026-11-05 — Automatic post-comparison catalog synchronization

- Goal: Reflect a newly completed local comparison in the fixture catalog without requiring a second user action.
- Implemented: every successful new, reattached, or manually rechecked comparison completion starts one refresh through the existing bounded `GET /api/evaluation-cases` recovery boundary. Automatic refresh does not move focus; failures preserve last-known-good rows and the existing retry path.
- Focused checks: the new regression passed alone (**1 passed, 38 skipped**), then `npm test -- --run src/ui.test.tsx` → **39 passed**. It proves a completed comparison updates the catalog from 6/6 to the newer stored 5/6 result with exactly one comparison POST and two catalog GETs.
- Full regression: `CODEDNA_HINDSIGHT_AUTOSTART=0 .\.venv\Scripts\python.exe -m pytest backend\tests -q` → **33 passed**; `npm test -- --run` → **50 passed across 4 files**.
- Frontend build: `npm run build` → **PASS**, 40 modules, 323.75 kB JavaScript and 15.92 kB CSS before gzip.
- Test environment note: an initial combined run was interrupted by a multi-hour host pause and reported unrelated timer failures; immediate isolated, focused, and full reruns passed.
- Live app: API health returned `ok`, Hindsight remained truthfully `unavailable`, the catalog returned two cases, and Memory Lab returned HTTP 200.
- Provider safety: the explicit comparison action still creates one comparison; its automatic follow-up is only `GET /api/evaluation-cases` and cannot start Hindsight/Gemini work.
- Next: announce a material automatic result change conservatively without duplicating the existing comparison-complete announcement.

### 2026-11-05 — Read-only fixture catalog refresh

- Goal: Let a judge observe stored comparison changes from another tab without reloading Memory Lab or starting provider work.
- Implemented: `Refresh fixture catalog` reuses the bounded GET-only loader, updates latest stored guardrail results, returns focus to the catalog heading, and preserves last-known-good rows when all refresh attempts fail.
- Focused frontend check before the final preservation case: `npm test -- --run src/ui.test.tsx` → **37 passed**.
- Full regression after all cases: `CODEDNA_HINDSIGHT_AUTOSTART=0 .\.venv\Scripts\python.exe -m pytest backend\tests -q` → **33 passed**; `npm test -- --run` → **49 passed across 4 files**. Refresh tests prove a second GET updates 6/6 to a newer stored 5/6 result, exhaustion retains the prior case, focus returns correctly, and zero POSTs are issued.
- Frontend build: `npm run build` → **PASS**, 40 modules, 323.71 kB JavaScript and 15.92 kB CSS before gzip.
- Live app: API health returned `ok`, the catalog returned two cases, Memory Lab returned HTTP 200, and Hindsight remained truthfully `unavailable`.
- Provider safety: healthy refresh and its failure recovery call only `GET /api/evaluation-cases`.
- Next: trigger the same read-only refresh automatically after a comparison completes locally.

### 2026-11-05 — Recoverable evaluation-catalog reads

- Goal: Keep Memory Lab fixture navigation usable through temporary API outages without creating provider work.
- Implemented: transient-only 1/2/4-second catalog retries, terminal error state, explicit `Retry fixture catalog`, fresh bounded retry cycles, cleanup-safe state updates, and focus restoration to the fixture heading after manual recovery or the recreated retry button after repeated failure.
- Focused check: `npm test -- --run src/ui.test.tsx` → **36 passed**. New cases prove one transient failure recovers on the second GET, four failures expose a retry whose fifth GET succeeds, and repeated exhaustion returns focus to the recreated retry control; all paths issue zero POSTs. One rerun exposed an existing reattachment announcement that could complete inside its 100 ms mock window; increasing only that test's mocked status delay to 500 ms made its intermediate-state assertion deterministic.
- Full regression: `CODEDNA_HINDSIGHT_AUTOSTART=0 .\.venv\Scripts\python.exe -m pytest backend\tests -q` → **33 passed**; `npm test -- --run` → **47 passed across 4 files**.
- Frontend build: `npm run build` → **PASS**, 40 modules, 323.56 kB JavaScript and 15.89 kB CSS before gzip.
- Live app: API health returned `ok`, the catalog returned two cases, Memory Lab returned HTTP 200, and Hindsight remained truthfully `unavailable`.
- Provider safety: automatic and manual recovery call only `GET /api/evaluation-cases`; tests assert zero comparison POSTs.
- Next: let users refresh a healthy catalog to observe stored comparisons completed in another tab.

### 2026-11-04 — GitHub synchronization recovery

- Goal: Recover the two preserved local commits without rewriting history.
- Verification: `git ls-remote git@github.com:avyakt06jain/codeDNA.git HEAD` succeeded and confirmed the remote still ended at `66880d2` before synchronization.
- Result: unchanged commits `6b1d99a` and `57ece21` pushed successfully with `git push origin main`; no amend or force-push was used.
- Live app: API health remained `ok`, the SQLite-backed evaluation catalog returned two cases, Memory Lab returned HTTP 200, and Hindsight remained truthfully `unavailable`.
- Tests: **NOT RUN — this recovery changed no implementation code; the preserved commits retain their recorded 33-backend/44-frontend verification.**
- Next: make temporary evaluation-catalog read failures explicitly retryable through the GET-only boundary.

### 2026-11-04 — Backend-owned evaluation fixture catalog

- Goal: Remove duplicated fixture truth from the frontend and make each displayed result correspond to authoritative stored records.
- Implemented: `GET /api/evaluation-cases` fail-closed resolution of candidate, active decision, source PR, and repository; newest complete paired comparison evaluation; typed frontend normalization; truthful no-result state; and candidate selection constrained by the repository PR response.
- Focused checks: `.\.venv\Scripts\python.exe -m pytest backend\tests\test_evaluation.py backend\tests\test_judge_demo.py -q` → **13 passed**; `npm test -- --run src/ui.test.tsx src/text.test.ts` → **41 passed across 2 files**.
- Full regression: `CODEDNA_HINDSIGHT_AUTOSTART=0 .\.venv\Scripts\python.exe -m pytest backend\tests -q` → **33 passed**; `.\.venv\Scripts\python.exe -m compileall -q backend\src backend\tests` → **PASS**; `npm test -- --run` → **44 passed across 4 files**.
- Frontend build: `npm run build` → **PASS**, 40 modules, 322.83 kB JavaScript and 15.81 kB CSS before gzip.
- Live correction: the first restart from the repository root **FAILED** with `ModuleNotFoundError: codedna_memory`; the exact prior listener was already stopped, so the API was relaunched from `backend` with the verified `.venv` and no Hindsight autostart.
- Live verification: API health returned `ok`, Hindsight remained truthfully `unavailable`, Memory Lab returned HTTP 200, and the SQLite-backed catalog returned exactly PR #120/`DEC-0103` and PR #29/`DEC-0211`, each with a recomputed 6/6 latest stored result.
- Provider safety: catalog fetch/navigation is read-only and neither starts a comparison nor contacts Hindsight/Gemini.
- Version control: local commit `6b1d99a` was created successfully. Two unchanged `git push origin main` attempts **FAILED** with `git@github.com: Permission denied (publickey). fatal: Could not read from remote repository.`; `ssh-add -l` also returned `Error connecting to agent: Permission denied`, and no Windows `ssh-agent` service is installed. The commit remains intact and local `main` is one commit ahead of `origin/main`.
- Next: make temporary catalog-read failures explicitly retryable through the same GET-only boundary.

### 2026-11-04 — Inspectable Memory Lab fixture catalog

- Goal: Make both verified held-out cases understandable and directly selectable without requiring project-document context.
- Implemented: a two-case Memory Lab manifest names each synthetic repository, source PR, held-out candidate, active decision, and recorded 6/6 result; repository-scoped links select only a candidate present in the fetched PR list and trigger no creation POST.
- Focused frontend check: `npm test -- --run src/ui.test.tsx src/text.test.ts` → **42 passed across 2 files**. One intermediate run **FAILED 1 test** because this suite does not install the `toHaveAttribute` matcher; the assertion was corrected to inspect the DOM attribute directly.
- Full regression: `CODEDNA_HINDSIGHT_AUTOSTART=0 .\.venv\Scripts\python.exe -m pytest backend\tests -q` → **33 passed**; `npm test -- --run` → **45 passed across 4 files**.
- Frontend build: `npm run build` → **PASS**, 40 modules, 321.51 kB JavaScript and 15.81 kB CSS before gzip.
- Provider safety: fixture navigation performs only repository PR, active-job, and latest-comparison reads; no Hindsight/Gemini call or comparison POST was made.
- Live app: the candidate-specific Memory Lab route returned HTTP 200 and API health remained `ok`; Hindsight stayed truthfully `unavailable`.
- Limitation: the two-case presentation manifest currently duplicates fixture identifiers in the frontend; actual candidate selection still fails closed against the repository's API-provided PR list.
- Next: return the manifest from a read-only backend endpoint derived from SQLite fixture records.

### 2026-11-04 — Visibility-aware summary polling

- Goal: Avoid read-only background traffic while the overview is not visible, then promptly reconcile when the user returns.
- Implemented: hidden documents cancel pending summary timers; initial/scheduled reads wait for visibility; one immediate summary check runs on return before normal empty/active rules resume; listeners are removed on cleanup.
- Focused frontend check: the first test attempted to hide after a 10 ms test poll was already due and failed its call-count assumption; it was revised to start hidden. Final `npm test -- --run src/ui.test.tsx` → **31 passed**, proving zero hidden summary GETs, one visible-resume GET, and no POST.
- Full regression: `CODEDNA_HINDSIGHT_AUTOSTART=0 .\.venv\Scripts\python.exe -m pytest backend\tests -q` → **33 passed**; `npm test -- --run` → **42 passed across 4 files**.
- Frontend build: `npm run build` → **PASS**, 40 modules, 319.18 kB JavaScript and 14.77 kB CSS before gzip.
- Provider safety: visibility handling only suppresses/resumes the SQLite-backed summary GET; no Hindsight/Gemini request was made.
- Live app: loopback returned API `ok` and UI HTTP 200 after hot reload; Hindsight remained truthfully `unavailable` and no provider startup was attempted.
- Next: make the two verified held-out Memory Lab cases visible in-product.

### 2026-11-04 — Empty-summary work discovery

- Goal: Discover review/comparison work started in another tab after the overview previously observed no active rows.
- Implemented: `Check for active work` reuses the summary-only bounded cycle, restores focus to newly visible Active work, and resumes ordinary five-second summary monitoring.
- Focused frontend check: the first call-count assertion expected exactly two reads, but restored active work correctly began subsequent monitoring; the assertion was narrowed to require the explicit discovery reads. Final `npm test -- --run src/ui.test.tsx` → **30 passed**, with no job-result GET or POST.
- Full regression: `CODEDNA_HINDSIGHT_AUTOSTART=0 .\.venv\Scripts\python.exe -m pytest backend\tests -q` → **33 passed**; `npm test -- --run` → **41 passed across 4 files**.
- Frontend build: `npm run build` → **PASS**, 40 modules, 318.88 kB JavaScript and 14.77 kB CSS before gzip.
- Provider safety: the action calls only the SQLite-backed repository active-summary endpoint; no Hindsight/Gemini request was made.
- Live app: loopback returned API `ok` and UI HTTP 200 after hot reload; Hindsight remained truthfully `unavailable` and no provider startup was attempted.
- Next: suspend read-only polling while the overview tab is hidden.

### 2026-11-04 — Observed empty active-work state

- Goal: Make a successful empty repository job check visible instead of making absence indistinguishable from an unobserved state.
- Implemented: a compact `No active work` card names queued/running review and comparison scope and shows the successful machine-readable/localized check time.
- Focused frontend check: the first run exposed an unrelated focus-effect timing assertion; it was corrected to wait for focus. Final `npm test -- --run src/ui.test.tsx` → **29 passed**, including observed-empty content/timestamp and active/empty mutual exclusion.
- Full regression: `CODEDNA_HINDSIGHT_AUTOSTART=0 .\.venv\Scripts\python.exe -m pytest backend\tests -q` → **33 passed**; `npm test -- --run` → **40 passed across 4 files**.
- Frontend build: `npm run build` → **PASS**, 40 modules, 318.77 kB JavaScript and 14.73 kB CSS before gzip.
- Provider safety: the state reuses the existing repository-summary response and adds no API or provider calls.
- Live app: loopback returned API `ok` and UI HTTP 200 after hot reload; Hindsight remained truthfully `unavailable` and no provider startup was attempted.
- Next: let the user refresh this empty summary explicitly without reloading the page.

### 2026-11-04 — Active-summary freshness

- Goal: Let judges distinguish a recently observed job summary from a visually static panel.
- Implemented: `Last checked` uses a parseable `<time>` and localized display value set only after successful repository-summary reads; failed transient attempts retain the previous successful instant.
- Focused frontend check: `npm test -- --run src/ui.test.tsx` → **29 passed**, including a parseable timestamp assertion on visible Active work.
- Full regression: `CODEDNA_HINDSIGHT_AUTOSTART=0 .\.venv\Scripts\python.exe -m pytest backend\tests -q` → **33 passed**; `npm test -- --run` → **40 passed across 4 files**.
- Frontend build: `npm run build` → **PASS**, 40 modules, 318.32 kB JavaScript and 14.61 kB CSS before gzip.
- Provider safety: timestamping is client-side and adds no API or provider calls.
- Live app: loopback returned API `ok` and UI HTTP 200 after hot reload; Hindsight remained truthfully `unavailable` and no provider startup was attempted.
- Next: make the successfully observed empty state visible with the same freshness context.

### 2026-11-04 — Manual summary-retry focus recovery

- Goal: Prevent keyboard focus from falling back to the document body when a manual summary retry removes and replaces UI.
- Implemented: focus targets for restored Active work, empty successful recovery, and repeated failure; repository navigation cancels pending focus intent.
- Focused frontend check: the first success assertion ran before the focus effect and failed; it was corrected to wait for focus. Final `npm test -- --run src/ui.test.tsx` → **29 passed**, covering active, empty, and repeated-failure outcomes with no POST.
- Full regression: `CODEDNA_HINDSIGHT_AUTOSTART=0 .\.venv\Scripts\python.exe -m pytest backend\tests -q` → **33 passed**; `npm test -- --run` → **40 passed across 4 files**.
- Frontend build: `npm run build` → **PASS**, 40 modules, 318.12 kB JavaScript and 14.55 kB CSS before gzip.
- Provider safety: focus recovery is UI-only and does not start Hindsight/Gemini or job-result work.
- Live app: loopback returned API `ok` and UI HTTP 200 after hot reload; Hindsight remained truthfully `unavailable` and no provider startup was attempted.
- Next: display the last successful active-summary check time.

### 2026-11-04 — Explicit overview-summary retry

- Goal: Let a judge recover repository-level job visibility after bounded automatic retries stop, without starting review/provider work.
- Implemented: `Check active work again` restarts only the repository summary cycle with fresh bounded retry state and clears on a successful response.
- Focused frontend check: `npm test -- --run src/ui.test.tsx` → **27 passed**. The new regression observes four failed summary GETs, one explicit successful summary GET, no job-result GET, and no POST.
- Full regression: `CODEDNA_HINDSIGHT_AUTOSTART=0 .\.venv\Scripts\python.exe -m pytest backend\tests -q` → **33 passed**; `npm test -- --run` → **38 passed across 4 files**.
- Frontend build: `npm run build` → **PASS**, 40 modules, 317.66 kB JavaScript and 14.55 kB CSS before gzip.
- Provider safety: the action calls only the SQLite-backed repository active-summary endpoint; no Hindsight/Gemini call was made.
- Live app: loopback returned API `ok` and UI HTTP 200 after hot reload; Hindsight remained truthfully `unavailable` and no provider startup was attempted.
- Next: move focus predictably when successful retry removes its button.

### 2026-11-04 — Bounded overview-summary recovery

- Goal: Keep repository-level job observability resilient to short API/network interruptions without broadening the provider-call boundary.
- Implemented: shared transient-error classification, bounded 1/2/4-second overview retries, visible reconnecting state, success reset, and preservation of already rendered active rows during recovery.
- Focused frontend check: `npm test -- --run src/ui.test.tsx` → **26 passed**. The new regression observes one transient `503`, one successful summary retry, no job-result GET, and no POST.
- Full regression: `CODEDNA_HINDSIGHT_AUTOSTART=0 .\.venv\Scripts\python.exe -m pytest backend\tests -q` → **33 passed**; `npm test -- --run` → **37 passed across 4 files**.
- Frontend build: `npm run build` → **PASS**, 40 modules, 317.45 kB JavaScript and 14.55 kB CSS before gzip.
- Provider safety: recovery calls only the repository active-summary GET; no Hindsight/Gemini call was made.
- Live app: loopback returned API `ok`, UI HTTP 200, 0 active jobs, and Hindsight truthfully `unavailable`; Vite hot reload kept the app runnable without provider startup.
- Next: provide an explicit same-summary retry after bounded recovery is exhausted.

### 2026-11-03 — Accessible active-work completion announcement

- Goal: Make overview job disappearance understandable to screen-reader users without claiming whether work succeeded or failed.
- Implemented: one persistent polite/atomic live region that announces only a nonempty-to-empty transition and directs the user to inspect the PR's saved result or failure. Initial empty state and repository changes reset silently.
- Focused frontend check: the first assertion incorrectly assumed the global memory-health status was absent and failed; the assertion was narrowed to the completion message. Unchanged rerun `npm test -- --run src/ui.test.tsx` → **25 passed**.
- Full regression: `CODEDNA_HINDSIGHT_AUTOSTART=0 .\.venv\Scripts\python.exe -m pytest backend\tests -q` → **33 passed**; `npm test -- --run` → **36 passed across 4 files**.
- Frontend build: `npm run build` → **PASS**, 40 modules, 317.22 kB JavaScript and 14.55 kB CSS before gzip.
- Provider safety: the change is UI-only and starts no Hindsight/Gemini or job-result request.
- Live app: loopback returned API `ok` and UI HTTP 200 after Vite hot reload; Hindsight remained truthfully `unavailable` and no provider startup was attempted.
- Next: retry bounded transient overview-summary failures without creating work.

### 2026-11-03 — Bounded repository active-work refresh

- Goal: Let the overview reflect completion without a manual reload while preserving the read-only, no-provider boundary.
- Implemented: a five-second active-summary refresh that runs only while rows exist and cancels on empty response, error, repository change, or unmount.
- Focused frontend check: `npm test -- --run src/ui.test.tsx` → **25 passed**. The new regression observes exactly two summary GETs (active then empty), no job-result GET, and no POST.
- Full regression: `CODEDNA_HINDSIGHT_AUTOSTART=0 .\.venv\Scripts\python.exe -m pytest backend\tests -q` → **33 passed**; `npm test -- --run` → **36 passed across 4 files**.
- Frontend build: `npm run build` → **PASS**, 40 modules, 316.91 kB JavaScript and 14.55 kB CSS before gzip.
- Provider safety: no Hindsight/Gemini request was made; this slice reads SQLite-backed API state only.
- Live app: loopback verification returned API `ok`, UI HTTP 200, Hindsight truthfully `unavailable`, and 0 active jobs; the app remained running without provider startup.
- Next: announce active-to-empty completion once through a polite live region.

### 2026-11-03 — Repository-level active-work visibility

- Goal: Make ongoing review/comparison jobs visible before a judge opens an individual PR, without causing provider work.
- Implemented: repository-scoped active-job query, sanitized PR/job summary contract, overview Active work panel with PR links, timestamps, and the existing conservative stale warning.
- Backend check: `CODEDNA_HINDSIGHT_AUTOSTART=0 .\.venv\Scripts\python.exe -m pytest backend\tests\test_review_jobs.py -q` → **6 passed**.
- Frontend focused check: first Vitest attempt failed before collecting tests because its forks worker timed out; unchanged rerun `npm test -- --run src/ui.test.tsx` → **24 passed**.
- Full regression: `CODEDNA_HINDSIGHT_AUTOSTART=0 .\.venv\Scripts\python.exe -m pytest backend\tests -q` → **33 passed**; `npm test -- --run` → **35 passed across 4 files**.
- Frontend build: `npm run build` → **PASS**, 40 modules, 316.72 kB JavaScript and 14.55 kB CSS before gzip.
- Safety: the overview performs one repository read and neither polls individual job results nor issues a creation POST.
- Live app: restarted the API with Hindsight autostart disabled and the Vite UI; loopback checks returned API `ok`, Hindsight `unavailable`, 4 Acme PRs, 16 saved review runs, 0 active jobs, and HTTP 200 for the UI. No provider call was made.
- Next: conservatively refresh the active-work snapshot only while active rows remain.

### 2026-10-30 — Conservative no-progress warning

- Goal: Make a potentially stalled job obvious without claiming failure or automatically replaying external work.
- Implemented: a three-minute `updated_at` boundary, visible status warning outside the collapsed details, conservative same-job wording, and Review Workspace/Memory Lab coverage that preserves the existing locator and issues no POST.
- Focused checks: `npm test -- --run src/ui.test.tsx src/text.test.ts --pool=vmThreads --maxWorkers=1 --isolate=false` → **31 passed across 2 files**; `npm run build` → **PASS**, 40 modules, 315.08 kB JavaScript and 14.10 kB CSS before gzip.
- Regression: `CODEDNA_HINDSIGHT_AUTOSTART=0 .\.venv\Scripts\python.exe -m pytest -q` → **32 passed**; `npm test -- --run --pool=vmThreads --maxWorkers=1 --isolate=false` → **34 passed across 4 files**.
- Provider scope: **NOT RUN** — stale state is derived from already persisted timestamps; the tests assert the existing job remains and no replacement POST is made.
- Known behavior: a legitimate blocking provider call can cross three minutes because `updated_at` advances at stage boundaries, not inside the provider SDK. The warning therefore says only that progress is unreported.
- Live app check: the existing app refreshed and rendered the persisted Acme overview (4 PRs, 2 decisions, 16 review runs) while Hindsight remained truthfully `Memory unavailable`; no background job or provider call was started.
- Next: add a read-only active-work summary to the repository overview.

### 2026-10-30 — Sanitized active-job age

- Goal: Make queued/running work diagnosable by age without exposing provider payloads, review content, or credentials.
- Implemented: unambiguous UTC `created_at`/`updated_at` on queue, discovery, and status responses; client-side parse/normalization; polling updates; and collapsed started/updated age fields with exact localized times in Review Workspace and Memory Lab.
- Focused checks: `python -m pytest ...::test_queue_endpoints_reuse_active_jobs_and_schedule_once` → **1 passed**; `npm test -- --run src/ui.test.tsx src/text.test.ts --pool=vmThreads --maxWorkers=1 --isolate=false` → **30 passed across 2 files**.
- Corrections: the first `npm run build` **FAILED** on the saved/discovered locator union; explicit optional timing fields fixed the type. The first focused UI run then **FAILED 2 tests** because saved session locators correctly have no timestamp before a successful status response; the cases now use backend active-job discovery and verify both timestamps. The first full backend run **FAILED 1 existing exact-payload assertion** after the intentional response expansion; the assertion now verifies the original fields plus UTC timestamps. A later focused UI run exposed one existing reconnect announcement that lasted only the test environment's 1 ms backoff; a 50 ms mocked response delay now makes both reconnect tests deterministic without changing production timing.
- Regression: `CODEDNA_HINDSIGHT_AUTOSTART=0 .\.venv\Scripts\python.exe -m pytest -q` → **32 passed**; `npm test -- --run --pool=vmThreads --maxWorkers=1 --isolate=false` → **33 passed across 4 files**; `npm run build` → **PASS**, 40 modules, 314.69 kB JavaScript and 13.94 kB CSS before gzip.
- Provider scope: **NOT RUN** — this slice reads persisted job metadata only and does not invoke Hindsight or Gemini.
- Live app check: the existing app loaded its persisted Acme overview (4 PRs, 2 decisions, 16 review runs); Hindsight remained truthfully `Memory unavailable`, and no review/comparison was started.
- Next: add a truthful stale-job warning derived from `updated_at` without replaying work.

### 2026-10-30 — Visible active-work reuse

- Goal: Tell a user when their review or comparison click reattached to already-running work instead of scheduling another provider request.
- Implemented: typed `StartedJob` creation results, preserved backend `reused` flags, immediate Review Workspace and Memory Lab reattachment stages, task-specific accessible wording, and component regressions that hold polling briefly to observe the transient state.
- Focused checks: `npm test -- --run src/ui.test.tsx src/text.test.ts --pool=vmThreads --maxWorkers=1 --isolate=false` → **29 passed across 2 files**. The first `npm run build` **FAILED** because `startReview` still typed its response as `ReviewJob`; narrowing that response to `ReviewJob & { reused?: boolean }` fixed the contract. The controlled rerun → **PASS**, 40 modules, 313.31 kB JavaScript and 13.83 kB CSS before gzip.
- Regression: the first full frontend run exposed a timing race in the new Memory Lab test because it clicked while initial restoration still disabled the control; awaiting the enabled state fixed the test without changing production behavior. `npm test -- --run --pool=vmThreads --maxWorkers=1 --isolate=false` → **32 passed across 4 files**. `CODEDNA_HINDSIGHT_AUTOSTART=0 .\.venv\Scripts\python.exe -m pytest -q` → **32 passed**.
- Provider scope: **NOT RUN** — the slice consumes an existing queue response and polls mocked persisted jobs; it does not execute Hindsight/Gemini work.
- Live app check: the existing Vite/API app refreshed successfully and rendered the persisted Acme overview (4 PRs, 2 decisions, 16 review runs). Hindsight remained truthfully `Memory unavailable`; no provider request was triggered.
- Next: expose sanitized job creation/update timestamps for stalled-work diagnosis.

### 2026-10-30 — Atomic active-job reuse

- Goal: Prevent simultaneous tabs from scheduling duplicate provider work after both observe no active locator.
- Implemented: a transactional job claim that uses SQLite `BEGIN IMMEDIATE` (or a stored-PR row lock on other SQL dialects), returns the active same-PR/same-kind job when present, and exposes `reused`; queue endpoints add a background task only for the creating claim.
- Focused check: `..\.venv\Scripts\python.exe -m pytest -q tests/test_review_jobs.py tests/test_judge_demo.py` → **15 passed**. Two concurrent SQLite claims produced one row/job ID and one creator; repeated review and comparison route calls returned `reused: true` and left the second `BackgroundTasks` collection empty.
- Regression: `CODEDNA_HINDSIGHT_AUTOSTART=0 ..\.venv\Scripts\python.exe -m pytest -q` → **32 passed**; `npm test -- --run --pool=vmThreads --maxWorkers=1 --isolate=false` → **30 passed across 4 files**; `npm run build` → **PASS**, 40 modules, 312.94 kB JavaScript and 13.83 kB CSS before gzip.
- Provider scope: **NOT RUN** — tests inspect persisted claims and scheduled task counts without executing Hindsight/Gemini work.
- Next: surface reuse explicitly in Review Workspace and Memory Lab status text.

### 2026-10-29 — Same-PR active-job discovery

- Goal: Recover observability after a tab closes or loses session storage without tempting a duplicate review/comparison submission.
- Implemented: backend-owned newest-active lookup scoped to stored PR and job kind; a sanitized read-only endpoint; frontend job-ID validation; discovery before latest-result fallback; and session-locator restoration for both pages.
- Focused checks: `..\.venv\Scripts\python.exe -m pytest -q tests/test_review_jobs.py tests/test_judge_demo.py` → **13 passed**; `npm test -- --run src/ui.test.tsx --pool=vmThreads --maxWorkers=1 --isolate=false` → **21 passed**. New UI cases prove discovery, one status GET, zero creation POSTs, no latest-result read, and terminal locator cleanup for review and comparison.
- Build correction: the first `npm run build` **FAILED** because strict TypeScript correctly identified `asString` could return `undefined` inside the new validator. Normalizing that value to an empty string before the regex fixed the error.
- Regression: `CODEDNA_HINDSIGHT_AUTOSTART=0 ..\.venv\Scripts\python.exe -m pytest -q` → **30 passed**; `npm test -- --run --pool=vmThreads --maxWorkers=1 --isolate=false` → **30 passed across 4 files**; `npm run build` → **PASS**, 40 modules, 312.94 kB JavaScript and 13.83 kB CSS before gzip.
- Provider scope: **NOT RUN** — active discovery and polling are read-only; tests assert zero POSTs and no Hindsight/Gemini result is claimed.
- Live app check: the first hot-reloaded page truthfully showed `Not Found` against the old API process. After restarting only that API on the updated source, PR #87 restored its saved `DEC-0103` finding with no new review; Vite remained running.
- Next: atomically reuse an existing active job at creation time to close the remaining simultaneous-tab race.

### 2026-10-29 — Sanitized active-job details

- Goal: Make long-running and temporarily unreachable work diagnosable without exposing provider requests, credentials, or private review content.
- Implemented: a reusable collapsed `Active job details` disclosure on Review Workspace and Memory Lab; validated opaque locator tracking across start/reattach/retry; human-readable stage display; and terminal cleanup.
- Focused check: `npm test -- --run src/ui.test.tsx src/text.test.ts` → **25 passed across 2 files**. Review and comparison cases verify the disclosure contains only the expected job ID/status after four transient failures and disappears after the same job completes.
- First full frontend run: **FAILED before collecting tests** with four `vitest-pool` worker startup timeouts because it overlapped orphaned workers from an interrupted earlier command. No assertion failed; the processes exited before the controlled rerun.
- Regression: `npm test -- --run --pool=vmThreads --maxWorkers=1 --isolate=false` → **28 passed across 4 files**; `npm run build` → **PASS**, 40 modules, 312.32 kB JavaScript and 13.83 kB CSS before gzip; `CODEDNA_HINDSIGHT_AUTOSTART=0 ..\.venv\Scripts\python.exe -m pytest -q` → **29 passed**.
- Provider scope: **NOT RUN** — this UI observes existing sanitized job state and does not create Hindsight/Gemini traffic.
- Live app check: Vite and the API had stopped after the interrupted worker run; both verified README commands were restarted in hidden processes. The PR #87 workspace again rendered its saved `DEC-0103` finding while Hindsight warmed, without starting a new review.
- Next: add read-only active-job discovery across tab loss.

### 2026-10-28 — Same-job manual status retry

- Goal: Let a user resume observation after all bounded transient polling retries fail, without refreshing the page or creating duplicate provider work.
- Implemented: typed polling-exhaustion state; preserved active locators; accessible `Check review again` and `Check comparison again` actions; GET-only status rechecks; terminal cleanup; and the existing stale-job persisted-result fallback on a manual recheck.
- Focused check: `npm test -- --run src/ui.test.tsx` → **19 passed**. The two new cases each exhaust four `503` responses, preserve the original locator, activate the retry action, finish on the fifth status GET, assert zero POSTs, and verify terminal locator cleanup.
- Regression: `npm test -- --run` → **28 passed across 4 files**; `npm run build` → **PASS**, 39 modules, 311.35 kB JavaScript and 13.46 kB CSS before gzip; `CODEDNA_HINDSIGHT_AUTOSTART=0 ..\.venv\Scripts\python.exe -m pytest -q` → **29 passed**.
- Provider scope: **NOT RUN** — this recovery path only observes an already accepted job; deterministic component tests prove that no Hindsight/Gemini request is created.
- Live app check: the running PR #87 workspace still rendered its persisted `DEC-0103` finding and truthfully reported memory unavailable; no provider restart was required.
- Next: add compact, sanitized job details for diagnosing long-running work.

### 2026-10-28 — Stale active-job fallback

- Goal: Prevent a removed or unknown saved job ID from trapping every refresh in the same `404` error.
- Implemented: typed missing-job terminal errors; active-locator cleanup; read-only fallback to the latest completed same-PR memory review or paired comparison; explicit new-run guidance only when no saved result exists.
- Focused check: `npm test -- --run src/ui.test.tsx --pool=vmThreads --maxWorkers=1 --isolate=false` → **17 passed**. New review and comparison cases each prove one missing-job GET, one latest-result GET, zero POSTs, successful persisted-result rendering, and locator cleanup.
- Regression: `npm test -- --run --pool=vmThreads --maxWorkers=1 --isolate=false` → **26 passed across 4 files**; `npm run build` → **PASS**, 39 modules, 309.58 kB JavaScript and 13.46 kB CSS before gzip; `CODEDNA_HINDSIGHT_AUTOSTART=0 ..\.venv\Scripts\python.exe -m pytest -q` → **29 passed**.
- Provider scope: **NOT RUN** — recovery uses only persisted application state and no Hindsight/Gemini call.
- Live app check: the running Memory Lab restored PR #87's persisted paired comparison, displayed the `DEC-0103` memory finding, baseline without citations, and all six passing guardrails while memory remained truthfully unavailable.
- Next: expose a same-job `Check again` action after transient retries are exhausted.

### 2026-10-28 — Bounded background-job reconnect

- Goal: Keep an accepted review/comparison observable through a short API or network interruption without creating duplicate provider work.
- Implemented: status-aware transient classification, three consecutive GET retries with 1/2/4-second backoff and reset-on-success, task-specific reconnecting announcements, and preservation of the existing active-job locator.
- Test refinement: the first focused run **FAILED 2/21** because the 250 ms reconnect state was too brief for the component harness; production backoff was revised to 1/2/4 seconds. The second run **FAILED 2/21** because the reconnect message intentionally appears in both the live region and visual status. The third run **FAILED 1/21** at the default one-second completion timeout. Assertions now accept the duplicated visual/live text and allow the first one-second retry to complete.
- Final focused check: `npm test -- --run src/ui.test.tsx src/text.test.ts --pool=vmThreads --maxWorkers=1 --isolate=false` → **21 passed across 2 files**.
- Regression: `npm test -- --run --pool=vmThreads --maxWorkers=1 --isolate=false` → **24 passed across 4 files**; `npm run build` → **PASS**, 39 modules, 308.74 kB JavaScript and 13.46 kB CSS before gzip; `CODEDNA_HINDSIGHT_AUTOSTART=0 ..\.venv\Scripts\python.exe -m pytest -q` → **29 passed**.
- Provider scope: **NOT RUN** — deterministic component failures exercise only job-status GETs; they verify zero replacement POSTs and require no Hindsight/Gemini call.
- Live app check: the running PR #87 workspace continued to render its saved `DEC-0103` finding with memory truthfully unavailable; no process or provider restart was needed.
- Next: clear a confirmed stale/missing locator and restore the latest completed result without creating work.

### 2026-10-28 — Active-job refresh reattachment

- Goal: Let a refreshed Review Workspace or Memory Lab continue observing work already accepted by the API without another provider request.
- Implemented: validated per-tab job locators keyed by task kind and PR; split start/poll API methods; refresh-time GET-only reattachment; success/terminal-failure cleanup; preservation across cancellation, timeout, and transient polling errors.
- Focused check: `npm test -- --run src/ui.test.tsx --pool=vmThreads --maxWorkers=1 --isolate=false` → **15 passed**. The first run **FAILED 3/15** because the active comparison locator was declared in the repository-loading effect rather than the comparison effect; moving it into the correct scope resolved the error.
- Regression: `npm test -- --run --pool=vmThreads --maxWorkers=1 --isolate=false` → **24 passed across 4 files**; `npm run build` → **PASS**, 39 modules, 308.27 kB JavaScript and 13.46 kB CSS before gzip; `CODEDNA_HINDSIGHT_AUTOSTART=0 ..\.venv\Scripts\python.exe -m pytest -q` → **29 passed**.
- Provider scope: **NOT RUN** — the change resumes an existing backend job and component tests prove zero replacement POSTs; no paid traffic or new Hindsight/Gemini result was required.
- Live app check: the running PR #87 workspace rendered its persisted one-finding memory review, cited `DEC-0103`, and reported Hindsight truthfully unavailable; the local app remained runnable without restarting providers.
- Next: add bounded transient polling retry and an explicit reconnecting status without creating another job.

### 2026-10-28 — Finding-to-diff keyboard navigation

- Goal: Make a finding's location control land keyboard users on the cited code rather than only changing the selected file.
- Implemented: monotonic focus requests from finding locations, programmatic focus and visible outline on matching new-side lines, diff-region fallback for line-less findings, and stale-target clearing on manual file selection/new review.
- First focused check: **FAILED 1/15** because JavaScript `null === null` incorrectly marked non-code diff rows as fallback targets. The target predicate now requires a non-null line.
- Final focused check: `npm test -- --run src/ui.test.tsx src/diffFiles.test.ts --pool=vmThreads --maxWorkers=1 --isolate=false` → **15 passed across 2 files**.
- Regression: `npm test -- --run --pool=vmThreads --maxWorkers=1 --isolate=false` → **22 passed across 4 files**; `npm run build` → **PASS**, 38 modules, 306.69 kB JavaScript and 13.46 kB CSS before gzip; `CODEDNA_HINDSIGHT_AUTOSTART=0 ..\.venv\Scripts\python.exe -m pytest -q` → **29 passed**.
- Live proof: restarted the API without provider autostart and Vite, opened the restored PR #87 result, activated `src/orders/update.ts:14`, and verified browser accessibility focus moved to `Changed line 14` containing the cited `prisma.order.update` line. The app remains runnable with saved evidence while memory health is unavailable.
- Next: preserve active job identity across a browser refresh and resume polling without creating another provider request.

### 2026-10-28 — Consolidated review and comparison announcements

- Goal: Make long-running background stages understandable to screen readers without repeating the same status through multiple live regions.
- Implemented: reusable polite/atomic `LiveStatus`; opt-out semantics for duplicate visual loading notes; one announcement stream each for Review Workspace and Memory Lab; comparison-specific queued, memory, baseline, complete, and restored labels.
- Focused check: `npm test -- --run src/ui.test.tsx src/text.test.ts --pool=vmThreads --maxWorkers=1 --isolate=false` → **18 passed across 2 files** after correcting two existing feedback assertions to target the live status rather than duplicate visible text.
- Regression: `npm test -- --run --pool=vmThreads --maxWorkers=1 --isolate=false` → **21 passed across 4 files**; `npm run build` → **PASS**, 38 modules, 306.17 kB JavaScript and 13.38 kB CSS before gzip; `CODEDNA_HINDSIGHT_AUTOSTART=0 ..\.venv\Scripts\python.exe -m pytest -q` → **29 passed**.
- Live proof: the running PR #87 workspace exposed one accessible `Review complete` message, and Memory Lab exposed `Latest comparison restored` alongside the persisted paired result while Hindsight remained truthfully unavailable.
- Next: connect finding location activation to focus on its cited diff line.

### 2026-10-28 — Keyboard focus lifecycle for evidence and feedback

- Goal: Keep keyboard users anchored when opening and closing finding evidence or feedback.
- Implemented: evidence-panel entry and trigger-return focus; feedback-dialog entry/return focus, forward/reverse Tab containment, and Escape dismissal.
- Focused check: `npm test -- --run src/ui.test.tsx --pool=vmThreads --maxWorkers=1 --isolate=false` → **12 passed**. The first threads-pool attempt **FAILED before test collection** because the Windows worker did not respond within 60 seconds; rerunning with the VM threads pool completed normally.
- Regression: `npm test -- --run --pool=vmThreads --maxWorkers=1 --isolate=false` → **20 passed across 4 files**; `npm run build` → **PASS**, 38 modules, 305.28 kB JavaScript and 13.38 kB CSS before gzip; `CODEDNA_HINDSIGHT_AUTOSTART=0 ..\.venv\Scripts\python.exe -m pytest -q` → **29 passed**.
- Live proof: restarted the API without provider autostart and Vite, opened the restored PR #87 review, and verified focus moved to the evidence region then returned to `View evidence`; the feedback dialog received focus and Escape returned it to `Dismiss`. Saved evidence remained usable while memory health truthfully showed unavailable.
- Next: consolidate live-status announcements for review and Memory Lab background stages.

### 2026-10-27 — Refresh-safe Memory Lab comparison

- Goal: Keep completed ablation evidence visible after refresh without spending quota or rerunning external services.
- Implemented: `GET /api/prs/{pr_id}/comparisons/latest`, shared conservative comparison serialization, run-to-PR integrity checks, frontend restoration/loading state, and a no-POST UI regression.
- Backend check: `CODEDNA_HINDSIGHT_AUTOSTART=0 ..\.venv\Scripts\python.exe -m pytest -q` → **29 passed**.
- Frontend checks: initial default-pool full run **FAILED before collecting tests** because four Windows Vitest fork workers timed out during the resource-heavy Hindsight restart. The focused UI suite had passed 11/11. Rerun with one reused worker, `npm test -- --run --pool=threads --maxWorkers=1 --isolate=false`, → **19 passed across 4 files**. `npm run build` → **PASS**, 38 modules, 304.41 kB JavaScript and 13.38 kB CSS before gzip.
- Live proof: restarted the API on port 8000 with current code, refreshed Analytics Memory Lab, and restored job `job-e1afe7434b974c8c` with both persisted runs, timings, `DEC-0211` citations, and all six guardrails visible before memory startup completed. No new comparison job was posted.
- External state: the restarted Hindsight runtime later became unavailable after Gemini returned `503 UNAVAILABLE` during provider verification. CodeDNA exposed `Memory unavailable`; it did not select a fallback or fabricate readiness. Saved comparison inspection remains functional.
- Limitation: only completed comparisons restore; a browser refresh does not reconnect to an active in-process job.
- Next: audit keyboard focus and live-status announcements across review, evidence, and comparison flows.

### 2026-10-27 — Second uncontaminated evaluation case

- Goal: Broaden evaluation beyond the order-status example without leaking the expected answer or crossing repository banks.
- Implemented: analytics source PR #11, held-out candidate PR #29, deterministic timestamp-query concept extraction, repository-specific default candidate selection, and an end-to-end fixture contract test using the real review/provenance/evaluation services.
- Contamination checks: candidate title, description, diff, and generated query omit `UTC`, `toISOString`, `DEC-0211`, `decision-DEC-0211`, and source PR `pr-analytics-11`.
- Deterministic proof: memory mode resolved `DEC-0211`/PR #11 from `codedna-repo-analytics-service`; baseline received no evidence; all six comparison guardrails passed.
- Real live proof: queued job `job-e1afe7434b974c8c` completed against the already-running Hindsight/Gemini app with **6/6 guardrails**. Memory run `review-166ed59f23614459` validated one analytics source and produced two grounded team findings in 15,778 ms; baseline `review-a3d5f1e523ec4ae8` produced one general finding, zero citations, and zero team-policy findings in 2,000 ms.
- UI proof: Analytics Service displayed both PR #11 and held-out PR #29; the repository-specific selector was corrected to prefer PR #29 rather than the historical source.
- Final regression: `CODEDNA_HINDSIGHT_AUTOSTART=0 ..\.venv\Scripts\python.exe -m pytest -q` → **29 passed**; `npm test -- --run` → **18 passed across 4 files**; `npm run build` → **PASS**, 38 modules, 304.03 kB JavaScript and 13.38 kB CSS before gzip.
- Scope: two synthetic cases remain too small for an accuracy percentage.
- Next: restore the latest completed Memory Lab comparison after browser refresh without issuing another provider call.

### 2026-10-27 — Interrupted-job restart reconciliation

- Goal: Prevent persisted queued/running jobs from remaining indefinitely stuck after an API-process interruption.
- Implemented: atomic startup reconciliation to `failed`/`job_interrupted_by_restart`, idempotent terminal-state preservation, health count, and an accessible safe-retry notice in the workspace.
- Safety decision: startup does not automatically replay interrupted work because a crash can occur after external provider calls or partial review persistence; retry remains an explicit new job.
- Focused checks: backend recovery/judge tests → **12 passed**; frontend UI tests → **10 passed**.
- Live isolated process check: a queued job in `recovery-smoke.sqlite3` became failed after starting an API on port 8011; health reported `interrupted_jobs: 1`, and the job returned `job_interrupted_by_restart`. The main demo processes were not stopped.
- Final regression: `CODEDNA_HINDSIGHT_AUTOSTART=0 ..\.venv\Scripts\python.exe -m pytest -q` → **28 passed**; `npm test -- --run` → **17 passed across 4 files**; `npm run build` → **PASS**, 38 modules, 303.94 kB JavaScript and 13.38 kB CSS before gzip.
- Next: add a second separately labeled evaluation case and prove its no-memory baseline remains uncontaminated.

### 2026-10-27 — Refresh-safe evidence and project handoff

- Goal: Keep the judge-facing finding, evidence, and feedback controls available after a pull-request page refresh and make the repository entry point presentation-ready.
- Implemented: `GET /api/prs/{pr_id}/reviews/latest?mode=memory|baseline`, frontend restoration of the latest completed memory review, a focused UI regression, and a product-level README with the architecture diagram and verified judge commands.
- Checks: `.\.venv\Scripts\python.exe -m pytest backend\tests -q` → **27 passed**; `npm test -- --run` → **16 passed**; `npm run build` → **PASS**, 38 modules.
- Remaining risk: in-process jobs still require reconciliation after an API-process interruption.
- Next: add interrupted-job reconciliation, then broaden uncontaminated evaluation fixtures.

### 2026-10-27 — Judge demo verification

- Goal: Restart the API on port 8000 with the evolved scene, verify health, lineage, one memory review, one Memory Lab comparison, and the UI, then record only what happened.
- API: stopped the previous listener on `127.0.0.1:8000` and started `uvicorn codedna_memory.api:app` from `backend` with `CODEDNA_DEMO_SCENE=evolved` and `CODEDNA_HINDSIGHT_AUTOSTART=1`. Vite on `127.0.0.1:5173` was already serving the current frontend and was left running.
- Health: `{"status":"ok","memory":"configured","hindsight":"ready"}`. On the server that ran the successful review, health was still `starting` about 10 seconds after process start and first reported `ready` at 91 seconds. The first boot in this session also reached `ready`; its last demo retain writes were about 65 seconds after start, and a Gemini cached-content create logged `429 RESOURCE_EXHAUSTED` (free-tier cache limit 0) before the uncached fallback.
- Policy: `DEC-0103` active, `DEC-0042` superseded, lineage in both directions. `pr-analytics-11` and active `DEC-0211` are the UTC analytics rule, not the order rule. All three memory documents were `ingestion_status: ready`.
- Live review: the first attempt, `job-532a5d17e2964592`, failed in about 1.5 seconds with `review_service_unavailable`. Cause: the shared Hindsight client was first used on the startup thread, and a later request thread hit `RuntimeError: Timeout context manager should be used inside a task`. Fix: each request opens its own client for the shared server URL. Focused pytest: `tests/test_judge_demo.py::test_shared_client_is_opened_on_the_caller_thread`, `test_warm_runtime_is_not_started_under_pytest`, and `tests/test_review_jobs.py` → **4 passed**. After restart, `job-46388a2357ac42ef` completed in 16,242 ms and cited only `DEC-0103` as `team_convention` on `src/orders/update.ts` line 14. Run timings: recall 1,612 ms, generation 10,546 ms, validation 4 ms, query 0 ms; run elapsed 12,182 ms.
- Comparison: `job-227bd332a40b4152` completed in 82,825 ms with `evaluation.passed: true` and all six checks true. Memory run elapsed 76,238 ms (generation 75,887 ms, recall 331 ms). Baseline elapsed 2,386 ms, one general finding, no citations.
- UI: the IDE browser server did not stay available, so the clicks were made in headless Chrome. Clicked Overview, Pull Requests (PR #87), Team DNA, View evolution, Memory Lab, and Analytics Service. Evidence and Dismiss were not on the PR page because that page had not started a review. Evolution initially painted `DEC-0042`'s memory document inside the current-design card; the card now shows only the active decision when the opened id is historical. `npm test -- --run src/ui.test.tsx` → **8 passed**.
- Final regression: `CODEDNA_HINDSIGHT_AUTOSTART=0 ..\.venv\Scripts\python.exe -m pytest -q` → **27 passed**; `npm test -- --run` → **15 passed across 4 files**; `npm run build` → **PASS**, 38 modules, 303.64 kB JavaScript and 13.18 kB CSS before gzip. The in-app browser also rendered the running overview with Hindsight `Memory connected` after the managed shell's loopback probe was denied by its sandbox.
- Docs: `README.md`, `docs/DEMO.md`, `PROGRESS.md`, `ARCHITECTURE.md`.
- Next: optional reload of the latest completed review on the pull-request page.

### 2026-10-27 — Observable background review jobs

- Goal: Prevent long Hindsight/model review work from holding the initiating HTTP request open while preserving truthful progress and failure state.
- Implemented: persisted `ReviewJob`, `202` queue endpoint, job-status/result endpoint, background execution with independent DB sessions, sanitized failure codes, and frontend polling with human-readable stages.
- Backend checks: `..\.venv\Scripts\python.exe -m pytest -q` → **18 passed**.
- Frontend checks: `npm test -- --run` → **1 passed**; `npm run build` → **PASS**, 17 modules, 232.79 kB JavaScript and 7.68 kB CSS before gzip. Vitest completed in 63.57 s on this run.
- Live API check: queued `job-361fb644f39f4186` returned immediately, then completed as baseline run `review-06a7ee6cdd874e6d` in 3,359 ms with no evidence IDs and no persisted error.
- Failure test: unexpected model construction text is reduced to `review_service_unavailable`; credentials/provider payloads are not stored in job state.
- Remaining limitation: in-process FastAPI background tasks do not survive API process termination; durable external workers remain future production hardening.
- Next: apply the same observable job contract to Memory Lab comparisons.

### 2026-10-26 — Initial repository bootstrap

- Goal: Inspect supplied project context, establish truthful tracking, and prepare G1.
- Observed files: `AGENTS.md`, `PROJECT.md`, `ARCHITECTURE.md`.
- Toolchain observed: Python 3.12.0, Git 2.51.0, Node 24.14.0, npm 11.21.0.
- Missing at start: Git metadata, package/lock files, migrations, source, tests, `ROADMAP.md`, `PROGRESS.md`, Docker, and Hindsight packages.
- Checks: document and environment inspection only.
- Tests: **NOT RUN — no executable implementation exists**.
- Decision: target native Windows Hindsight/pg0 and Gemini free tier; never silently enable paid usage.
- Next: commit and push bootstrap, then add the minimal provenance-backed memory harness.

### 2026-10-27 — G1 smoke harness implementation

- Goal: Build the smallest source-validated retain/recall harness without starting the review engine or UI.
- Files: `.env.example`, `backend/pyproject.toml`, `backend/requirements.lock`, `backend/src/codedna_memory/`, `backend/tests/test_provenance.py`, `ARCHITECTURE.md`.
- Implemented: four-table provenance registry, synthetic PR #42/PR #87 data, active `DEC-0042`, stable `decision-DEC-0042`, backend-owned repository bank mapping, synchronous retain, chunk-enabled recall, fail-closed provenance resolution, document-count check, isolation operation, and sanitized JSON CLI output.
- Installed: `hindsight-api==1.1.0`, `hindsight-client==1.1.0`, `SQLAlchemy==2.0.55`, `pydantic==2.14.1`, `pytest==9.1.1` in ignored `.venv`.
- Checks: `.\\.venv\\Scripts\\python.exe -m pytest backend\\tests` → **6 passed in 0.89s** on the final pre-commit rerun.
- Checks: `.\\.venv\\Scripts\\python.exe -m compileall -q backend\\src backend\\tests` → **PASS**.
- Failure-path check: `codedna-memory-smoke recall-only` with no service → structured `service_error`, exit code 2, no fabricated success.
- Live integration: **NOT RUN — no Gemini API key is configured and no Hindsight service is running**.
- Risks: Gemini free-tier quota and actual Hindsight retain/recall relevance remain unverified.
- Next: configure the Gemini key locally and execute the complete G1 sequence.

### 2026-10-27 — Native Hindsight preflight

- Goal: Reduce runtime uncertainty without claiming a memory integration pass.
- First attempt: **FAILED** with `UnicodeEncodeError` while printing the Hindsight banner under Windows CP-1252.
- Correction: set process-local `PYTHONUTF8=1` and `PYTHONIOENCODING=utf-8`.
- Second attempt: embedded pg0 initialized; local `BAAI/bge-small-en-v1.5` embeddings and `cross-encoder/ms-marco-MiniLM-L-6-v2` reranker assets downloaded and loaded.
- Check: `Hindsight.get_version()` returned `api_version: 1.1.0`; advertised features included MCP, worker, bank config API, document export/import, LLM trace, and stored document text.
- Provider: explicitly `none`; Gemini connectivity and retain were **NOT RUN**.
- Shutdown: service launcher and child process stopped cleanly.
- Next: start the same runtime with a local Gemini key, then run the complete G1 acceptance sequence.

### 2026-10-27 — G1 real Hindsight acceptance

- Goal: Complete retain → recall → provenance validation → restart → recall → isolation → idempotent reingestion against real Hindsight.
- Runtime: official `hindsight-all==1.1.0` in-process `HindsightServer`, `hindsight-client==1.1.0`, embedded pg0, and Gemini `gemini-3.1-flash-lite`.
- Runtime decision: standalone Gemini-backed `hindsight-api` constructed the app but did not bind its HTTP listener on this Windows host; the official in-process server opened a real localhost API and became the verified G1 path.
- Check: `..\.venv\Scripts\codedna-memory-smoke.exe seed-and-recall --runtime in-process` from `backend` → **PASS**, `validated_source_resolved`, one source fact with a present chunk, source PR #42, active `DEC-0042`, exact document count 1.
- Check after process stop/restart: `..\.venv\Scripts\codedna-memory-smoke.exe recall-only --runtime in-process` → **PASS**, `persisted_source_resolved`, same fact/chunk IDs, exact document count 1, and no retain call.
- Check: `..\.venv\Scripts\codedna-memory-smoke.exe isolation-check --runtime in-process` → **PASS**, `bank_isolated`, no raw or validated results from `codedna-repo-analytics-service`.
- Check: reran `seed-and-recall` → **PASS**, exact document count remained 1 and duplicate result count remained 0.
- Check: `.\.venv\Scripts\python.exe -m pip install -e "backend[dev,service]"` → **PASS** with the pinned all-in-one runtime already satisfied.
- Check: `.\.venv\Scripts\python.exe -m pytest backend\tests` → **6 passed in 1.13s** after the final source-chunk acceptance hardening.
- Final hardened check: `recall-only --runtime in-process` → **PASS** in a fresh process with `chunk_present: true`, validated provenance, and exact document count 1.
- Provider observations: Gemini startup probe intermittently returned `503 UNAVAILABLE` for high demand. Cached-content creation returned `429 RESOURCE_EXHAUSTED` because the tested free tier has a zero cache-storage token limit; Hindsight fell back to uncached calls and all acceptance operations passed. No paid fallback was enabled.
- Security: the credential remained only in ignored `.env`; JSON evidence and tracked files contain no secret.
- Next: begin G2 with a structured, line-valid finding and independent memory-disabled baseline.

### 2026-10-27 — G2 review proof

- Goal: Turn the G1 memory into a real, line-valid structured review and compare it with an uncontaminated baseline.
- Implemented: bounded `unidiff` parser, deterministic memory query, Gemini structured-output adapter, evidence/line/category validator, persisted review tables, FastAPI contracts, and paired smoke CLI.
- Unit/contract checks: `.\.venv\Scripts\python.exe -m pytest backend\tests` → **12 passed in 2.45s**. The FastAPI contract case requires loopback access because the managed sandbox blocks Windows event-loop socketpair creation.
- Live check: `..\.venv\Scripts\codedna-review-smoke.exe` from `backend` → **PASS**.
- Memory result: one `team_convention` error on `src/orders/update.ts:18`, evidence `DEC-0042`, Hindsight fact `4d148327-566e-4f11-bfd5-207ec208d04b`, source PR #42, elapsed 6198 ms after server startup.
- Baseline result: one generic error on line 18 about the abbreviated Prisma call, no evidence IDs, no team-policy category, elapsed 2618 ms.
- Validation: no generated findings were dropped in this run; all accepted lines and evidence passed deterministic checks.
- Next: connect the G3 UI to these persisted live API results.

### 2026-10-27 — G3 live product UI

- Goal: Put the verified backend loop in a readable, judge-demonstrable product surface.
- Implemented: React 19.3.1 + TypeScript 7.0.2 + Vite 8.3.5 workspace, typed API client, responsive diff viewer, line markers, memory/baseline controls, finding cards, evidence drawer, Team DNA view, and honest loading/empty/error states.
- Frontend checks: `npm test` → **1 passed**; `npm run build` → **PASS**, 17 modules transformed, 228.53 kB JavaScript and 6.30 kB CSS before gzip.
- Live browser check: repository and PR #87 loaded from FastAPI; Team DNA showed active `DEC-0042`; memory review completed in 52.6 s; line 18 was flagged; evidence drawer showed the rule, rationale, active status, and source `pr-acme-42`.
- Dependency check: pinned versions installed with `npm audit` reporting **0 vulnerabilities**. `jsdom` was revised from 30.1.3 to 29.0.1 to match Node 24.14.0's supported engine range.
- Next: add G4 feedback and living-policy mutation without weakening authority boundaries.

### 2026-10-27 — G4 feedback and living-policy proof

- Goal: Store human review feedback without accidental policy promotion and prove an explicit new convention supersedes, rather than erases, old guidance.
- Implemented: `FeedbackEvent`, feedback API/UI actions, fail-closed policy promotion, demo-maintainer supersession service/API, PR #103 source, PR #120 candidate, stable `decision-DEC-0103` retention, and `codedna-policy-smoke`.
- Unit checks: `..\.venv\Scripts\python.exe -m pytest -q` from `backend` → **14 passed in 6.3s**. The API contract test now exercises route closures directly because repeated ASGI test transports stalled on this Windows host; live HTTP behavior remains covered by browser/API verification.
- Frontend checks before the live proof: `npm test` → **1 passed**; `npm run build` → **PASS**, 17 modules, 229.37 kB JavaScript and 6.64 kB CSS before gzip.
- First live proof: **FAILED honestly** because Gemini emitted a team-convention finding without `evidence_ids`; deterministic validation dropped it as `team_finding_missing_evidence`.
- Correction: strengthened the structured-output instruction to require exact allowlisted IDs and made partially completed retention retry-safe without relaxing the validator.
- Final live check: `..\.venv\Scripts\codedna-policy-smoke.exe` → **PASS**, exit 0. Recall returned `DEC-0103` and historical `DEC-0042`; SQLite rejected the old fact as `decision_not_authoritative`; the accepted line-31 finding cited only `DEC-0103` and source PR #103.
- Feedback observation: the recorded demo review action remained `binding: false`; direct feedback-to-policy promotion is rejected by service tests.
- Next: build and verify the controlled G5 Memory Lab and end-to-end demo path.

### 2026-10-27 — G5 controlled evaluation and runnable submission

- Goal: Prove what memory causally changes, from a resettable clean demo state, and expose the result in the product.
- Implemented: paired comparison API, deterministic evaluation module, `codedna-evaluation-smoke`, guarded `codedna-demo-reset`, Memory Lab UI, bounded Gemini `429`/`503` retry, and demo/evaluation documentation.
- Reset check: `..\.venv\Scripts\codedna-demo-reset.exe --confirm-demo-reset` → **PASS**, deleted only `codedna-repo-acme-commerce` and `codedna-repo-analytics-service`, recreated the designated SQLite schema, and reseeded both repositories.
- Reset implementation correction: the first attempt failed because the generated low-level bank-list method is async. The corrected implementation uses the installed client's synchronous `delete_bank` wrapper and catches only `NotFoundException` for idempotency.
- First clean evaluation: **FAILED honestly** when Gemini returned `503 UNAVAILABLE` on the baseline call after the memory call. The adapter now performs at most two bounded retries (2 and 4 seconds) for only `429`/`503`; no paid fallback exists.
- Clean CLI rerun: `..\.venv\Scripts\codedna-evaluation-smoke.exe` → **PASS**, 6/6 checks. Memory: one team finding, one validated source/citation (`DEC-0103`/PR #103), 78,626 ms. Baseline: one general finding, zero citations/team findings, 26,449 ms.
- Live browser check: Memory Lab on PR #120 → **PASS**, 6/6 guardrails; memory run `review-a9c2ce1f1fc74a39` showed `DEC-0103` in 4.9 s and baseline `review-215fbf1c9b5f4636` showed no memory citation in 2.3 s.
- Final regression checks: `..\.venv\Scripts\python.exe -m pytest -q` → **16 passed**; `npm test -- --run` → **1 passed**; `npm run build` → **PASS**, 17 modules, 232.28 kB JavaScript and 7.68 kB CSS before gzip.
- Scope: these are two successful executions of one synthetic policy case, not an accuracy percentage or production benchmark.
- Next: preserve the runnable demo and begin reliability-focused continuous improvements.

## Maintenance Checklist

- Review `git status` and `git diff` before every commit.
- Record exact executed commands and observed outcomes; never infer `PASS`.
- Update current state, blockers, limitations, and next action after meaningful work.
- Mark only verified roadmap items complete.
- Update `ARCHITECTURE.md` for changed components, schemas, services, or tradeoffs.
- Add `README.md` only when its setup and verification commands are tested.

### 2026-12-15 — Memory Lab identity guardrails
- Require nonblank matching PR, provider and model identifiers before identity checks pass.
- Checks: backend pytest 43 passed; frontend Vitest 325 passed; frontend build passed. No provider calls.
- Next: continue the roadmap's evaluation and reliability work.

### 2026-12-15 — Redact background job errors
- Restrict persisted job error codes to known application errors. Unexpected exceptions, including ValueError, use review_service_unavailable.
- Checks: backend pytest 49 passed; frontend Vitest 325 passed; frontend build passed. No provider calls.
- Next: continue the reliability and evaluation roadmap.

### 2026-12-15 — Review mode conflicts
- Reject opposite-mode active review claims with HTTP 409; compatible claims still reuse the existing job.
- Checks: backend pytest 51 passed; frontend Vitest 325 passed; frontend build passed. No provider requests.
- Next: continue the reliability and evaluation roadmap.

### 2026-12-15 — Billing evaluation fixture
- Added synthetic Billing Service history and a held-out invoice preview in a separate bank. The catalog and guarded demo reset include the new repository.
- Offline tests check answer leakage and provenance isolation. Live Hindsight/Gemini verification was not run.
- Checks: backend pytest 52 passed; frontend Vitest 325 passed; frontend build passed.
- Next: verify the new case with authorized free-tier provider access when available.

### 2026-12-15 — Decision path applicability
- Filter recalled decisions to explicit matching path scopes and reject citations for other files. Operation-level applicability remains a model judgment.
- Tests cover malformed scopes and multi-file citation isolation using local test doubles.
- Checks: backend pytest 59 passed; frontend Vitest 325 passed; frontend build passed. No provider calls.
- Next: continue the review integrity and evaluation roadmap.

### 2026-12-15 — Retention failure handling
- Persist only a safe retention failure code. Supersession reports HTTP 503 with a saved-decision notice if retention fails after commit.
- Tests verify provider messages are excluded and the saved decision remains active.
- Checks: backend pytest 62 passed; frontend Vitest 325 passed; frontend build passed. No provider calls.
- Next: continue the reliability and evaluation roadmap.

### 2026-12-15 — Validate supersession scope
- Reject missing, malformed and unsafe path globs before changing the active decision.
- Tests verify invalid scope leaves the predecessor active and creates no replacement or memory document.
- Checks: backend pytest 70 passed; frontend Vitest 325 passed; frontend build passed. No provider calls.
- Next: continue the reliability and evaluation roadmap.

### 2026-12-16 — Synchronous memory review boundary
- Reject unavailable memory clients with HTTP 503 before creating a review run.
- Checks: backend pytest 72 passed; frontend Vitest 325 passed; frontend build passed. No provider calls.
- Next: continue the reliability and evaluation roadmap.

### 2026-12-16 — Partial comparison diagnostics
- Persist the completed memory run link before starting the baseline. A failed comparison retains that link and remains failed.
- Checks: backend pytest 73 passed; frontend Vitest 325 passed; frontend build passed. Test doubles only, no provider calls.
- Next: continue the reliability and evaluation roadmap.

### 2026-12-16 — Atomic worker execution claim
- Claim queued jobs with a conditional update before starting provider work. Duplicate executions leave the winning job unchanged.
- Checks: backend pytest 74 passed; frontend Vitest 325 passed; frontend build passed. No provider calls.
- Next: continue the reliability and evaluation roadmap.

### 2026-12-16 — Record claim failures
- A failed execution claim marks a still queued job failed when the database is available. Other workers' running jobs remain unchanged.
- Checks: backend pytest 76 passed; frontend Vitest 325 passed; frontend build passed. No provider calls.
- Next: continue the reliability and evaluation roadmap.

### 2026-12-16 — Short review write transactions
- Defer review writes until recall and generation finish. Refresh decision authority and prompt text before accepting citations, excluding decisions changed during generation.
- Checks: `\.venv\Scripts\python.exe -m pytest backend/tests -q` passed 78 tests; frontend `npm.cmd test -- --run` passed 325 tests; `npm.cmd run build` passed. Tests used local doubles, with no provider calls.
- Next: verify the live provider workflow when authorized free-tier access is available.

### 2026-12-16 — Serialize policy supersession
- Serialize SQLite policy validation and mutation; return HTTP 409 when the transition is no longer available. Retention occurs after the policy commit.
- Checks: backend pytest 80 passed; frontend Vitest 325 passed; frontend build passed. No provider calls.
- Next: continue the reliability and evaluation roadmap.

### 2026-12-16 — Reject missing model output
- Require an explicit findings array from Gemini. Invalid or absent responses fail background jobs with a safe code and synchronous requests with HTTP 503.
- Checks: backend pytest 89 passed; frontend Vitest 325 passed; frontend build passed. No provider calls were made.
- Next: continue the reliability and evaluation roadmap.

### 2026-12-16 — Recover interrupted retention
- Retry documents left in `processing` on startup using their stable IDs. Roll back failed transactions before processing subsequent documents.
- Checks: backend pytest 91 passed; frontend Vitest 325 passed; frontend build passed. No provider calls.
- Next: continue the reliability and evaluation roadmap.

### 2026-12-17 — Ground citations per finding
- Require every team finding to cite evidence for the grounded-finding guardrail. Align the browser's independent check with the evaluator.
- Checks: backend pytest 93 passed; frontend Vitest 325 passed; frontend build passed. No provider calls.
- Next: continue the reliability and evaluation roadmap.

### 2026-12-17 — Validate both diff paths
- Reject unsafe old and new header paths, including Windows drive paths. Preserve `/dev/null` for new files.
- Checks: backend pytest 104 passed; frontend Vitest 326 passed; frontend build passed. No provider calls.
- Next: continue the reliability and evaluation roadmap.

### 2026-12-17 — Independent request clients
- Allow caller-thread Hindsight clients to overlap, so model generation does not hold a global client lock. Server-side throughput remains unverified.
- Checks: backend pytest 105 passed; frontend Vitest 326 passed; frontend build passed. No provider calls.
- Next: continue the reliability and evaluation roadmap.

### 2026-12-17 — Redact synchronous provider errors
- Return a safe HTTP 503 for unexpected provider value errors during synchronous review construction or generation. Preserve known input validation codes.
- Checks: backend pytest 107 passed; frontend Vitest 326 passed; frontend build passed. No provider calls.
- Next: continue the reliability and evaluation roadmap.

### 2026-12-17 — Guard Hindsight startup lifecycle
- Publish Hindsight resources after initialization only. Shutdown invalidates in-flight startup and late resources are closed.
- Checks: backend pytest 108 passed; frontend Vitest 326 passed; frontend build passed. Local test doubles only, no provider calls.
- Next: continue the reliability and evaluation roadmap.

### 2026-12-17 — Clean up failed client initialization
- Stop the started local Hindsight server on a client-construction failure before propagating the error. Cleanup is best effort.
- Backend lifecycle tests use local doubles. Full backend pytest passed 110 tests. Live provider verification was not run.
- Frontend Vitest passed 326 tests and the production build passed. No provider calls were made.
- Next: continue the reliability and evaluation roadmap.

### 2026-12-17 — Normalize repeated review citations
- Persist each validated decision once per finding when model output repeats an ID. The existing allowlist still rejects unknown IDs.
- Backend pytest passed 111 tests, including a local memory/model-double regression. Live provider verification was not run.
- Frontend Vitest passed 326 tests and the production build passed. No provider calls were made.

### 2026-12-17 — Preserve review outcomes during cleanup
- Isolate model cleanup exceptions from synchronous responses and background job results. Log a safe warning without the provider message.
- Backend pytest passed 114 tests, including cleanup after successful and failed generation. Frontend Vitest passed 326 tests and the production build passed. No provider calls were made.

### 2026-12-17 — Deduplicate recalled decisions
- Keep the first provenance-valid fact per decision. Preserve later facts in the raw trace with a duplicate rejection reason.
- Backend pytest passed 115 tests using local doubles. Frontend Vitest passed 326 tests and the production build passed. Live provider behavior remains unverified.

### 2026-12-18 — Require confirmed retention authority
- Reject proposed and revoked decisions before changing document state or calling Hindsight. Confirmed superseded decisions remain eligible for historical retention.
- Backend pytest passed 121 tests. Frontend Vitest passed 326 tests and the production build passed. No live provider calls were made.

### 2026-12-18 — Support independent policy lineages
- Derive stable successor IDs per predecessor, preserving the original Acme demo IDs. Reject source PRs older than the predecessor's effective time.
- Backend pytest passed 123 tests, including independent and chained transitions. Frontend Vitest passed 326 tests and the production build passed. No live provider calls were made.

### 2026-12-18 — Validate lineage graphs
- Reject missing parents, cycles, forks, and cross-repository links before returning lineage data. Corrupt graphs receive HTTP 409.
- Backend pytest passed 128 tests, including corrupt graph cases. Frontend Vitest passed 326 tests and the production build passed. No provider calls were made.

### 2026-12-18 — Validate decision read provenance
- Catalog, detail, and lineage responses reject foreign source PRs. Detail resolves successors through the validated lineage.
- Backend pytest passed 129 tests. Frontend Vitest passed 326 tests and the production build passed. No provider calls were made.

### 2026-12-21 — Bound page API reads

- Unwrapped API GET requests abort after 15 seconds. A timed-out pull-request read offers saved-state recovery, which reloads through GET without creating a review.
- Backend pytest passed 179 tests. Frontend Vitest passed 361 tests and the production build passed. The UI test covers a timed-out PR read and successful read-only recovery. The first full UI run caught a missing import; the corrected full rerun passed.
- No provider calls were made. Hindsight remains configured with autostart disabled.
- Next, verify recovery against a slow local API and authorized provider configuration.

### 2026-12-21 — Preserve review mode during missing-job recovery

- Automatic and manual missing-job recovery now fall back to the latest persisted review using the mode captured with the job. A baseline result cannot be missed by a memory-only fallback.
- Backend pytest passed 179 tests. Frontend Vitest passed 360 tests and the production build passed. UI tests verify both baseline-only paths with no replacement POST.
- The local API health endpoint and frontend returned successfully with Hindsight autostart disabled. No provider calls were made.
- Next, verify live memory/baseline review recovery with an authorized local provider configuration.

### 2026-12-20 — Surface startup retention failures

- Startup marks a pending document failed if retention cannot begin, while preserving any state already written. Invalid provenance receives a safe error code and never reaches the provider.
- Backend pytest passed 179 tests, including invalid provenance and transaction rollback. Frontend Vitest passed 358 tests and the production build passed. Tests used local doubles.
- The idle API was refreshed with Hindsight autostart disabled. Health and the frontend responded successfully. Live retention remains unverified.
- Next, verify retention with an authorized local Hindsight configuration.

### 2026-12-20 — Recover uncertain retention requests

- Team DNA bounds retry and status requests. After an uncertain response it checks stored status once and offers a read-only check while the state remains unresolved. It never automatically repeats retention.
- Backend pytest passed 178 tests. Frontend Vitest passed 358 tests and the production build passed. The new UI test covers a timed-out retry, failed status read, and manual recovery. No live provider calls were made.
- Next, verify the retry workflow with an authorized local Hindsight configuration.

### 2026-12-20 — Avoid automatic retention replay

- Startup retains pending documents only. Interrupted processing becomes failed with a safe error code, and failed documents require explicit Team DNA retry. The evolved scene follows the same rule.
- Backend pytest passed 178 tests, including repeated startup and evolved-scene coverage with local doubles. Frontend Vitest passed 357 tests and the production build passed. No live provider calls were made.
- The idle local API was refreshed with Hindsight autostart disabled. Health and the frontend responded successfully.
- Next, verify the retry workflow with an authorized local Hindsight configuration.

### 2026-12-20 — Advance job timestamps at browser precision

- Job updates advance to a later millisecond even when the wall clock stalls or regresses. Restart reconciliation follows the same rule. Logical timestamps may briefly lead wall time.
- Backend pytest passed 177 tests, including a stalled-clock comparison and restart. Frontend Vitest passed 357 tests and the production build passed. No live provider calls were made.
- The idle local API was refreshed with Hindsight autostart disabled. Health and the frontend responded successfully.
- Next, verify the live comparison workflow with an authorized local provider configuration.

### 2026-12-20 — Recheck review evidence provenance

- After generation, review validation refreshes document, source PR and repository identity. Changed provenance removes the evidence and prevents its citation.
- Offline tests cover source identity, PR number, document status, document bank and repository bank changes during generation.
- Backend pytest passed 176 tests; frontend Vitest passed 357 tests and the production build passed. No live provider calls were made.
- The idle local API was refreshed with Hindsight autostart disabled. Health and the frontend responded successfully.
- Next, verify the live review workflow with an authorized local provider configuration.

### 2026-12-20 — Isolate comparison results from standalone recovery

- Background workers persist each run with its job reference in one transaction. Latest standalone review lookup excludes comparison-linked runs, including partial comparisons. Older unlinked runs cannot be classified by origin.
- Backend pytest passed 171 tests, including completed and failed comparison isolation. Frontend Vitest passed 357 tests and the production build passed. No live provider calls were made.
- The idle local API was refreshed with Hindsight autostart disabled. Health and the frontend responded successfully.
- Next, verify the live comparison workflow with an authorized local provider configuration.

### 2026-12-20 — Add Ledger Service evaluation fixture

- Added synthetic Ledger Service PR #32 and held-out refund PR #68, an isolated bank and a confirmed balanced-posting decision. The candidate and query omit the historical helper. The new document starts pending.
- Offline tests cover query leakage, provenance, bank isolation and startup retention recovery. Updated catalog expectations after the initial backend runs exposed stale fixture counts.
- Backend pytest passed 170 tests. Frontend Vitest passed 357 tests and the production build passed. No live provider calls were made.
- The idle local API was refreshed with Hindsight autostart disabled; the read-only catalog exposed the new case and the frontend returned HTTP 200. Live verification remains pending.
- Next, verify the case with an authorized local provider configuration.

### 2026-12-20 — Retry failed memory retention

- Added an explicit Team DNA action and API endpoint for failed memory documents. The API validates provenance, selects the repository bank, and reuses the document ID. Requests for nonfailed documents are rejected.
- Backend pytest passed 169 tests. Frontend Vitest passed 357 tests and the production build passed. Tests use local provider doubles.
- The idle local API was refreshed with Hindsight autostart disabled. Health and the frontend responded successfully. Live retention retry remains unverified.
- Next, verify a failed-document retry with an authorized local Hindsight configuration.

### 2026-12-20 — Add Payments Service evaluation fixture

- Added synthetic Payments Service PR #24 and held-out PR #61, an isolated bank, a confirmed capture-key decision, and a pending memory document. The query identifies payment capture without including the historical key rule.
- The catalog and guarded demo reset include the new case. Offline tests cover leakage, provenance, bank isolation and startup retention recovery.
- Backend pytest passed 168 tests; frontend Vitest passed 355 tests and the production build passed. Initial backend assertions needed updates for the additional fixture.
- The local API was refreshed with Hindsight autostart disabled. The read-only catalog exposed the new case and the frontend returned HTTP 200. Live provider verification remains pending.
- Next, verify the case with an authorized local provider configuration.

### 2026-12-20 — Make feedback retries idempotent

- Feedback accepts an optional UUID submission ID. SQLite serializes matching retries and rejects conflicting reuse. The review page reuses IDs for identical submissions while mounted and validates the response.
- Backend pytest passed 167 tests, including concurrent retries. Frontend Vitest passed 355 tests and the production build passed. No live provider calls were made.
- The idle local API was refreshed with Hindsight autostart disabled. Health is available and the frontend returned HTTP 200.
- Next, verify live providers with an authorized local configuration.

### 2026-12-19 — Validate active-work progression

- The overview checks continuing job identity, timestamps and stage progression across read-only summary refreshes. Refreshes are single-flight.
- Backend pytest passed 166 tests; frontend Vitest passed 354 tests and the production build passed. Focused active-summary tests passed 8 checks after the single-flight change.
- No live provider calls were made. The local API remains configured with Hindsight autostart disabled.
- Next, verify live providers with an authorized local configuration.

### 2026-12-19 — Label active review modes

- Repository active-work summaries include the persisted review mode. The overview validates and labels memory-assisted and baseline reviews; comparisons carry null.
- Backend pytest passed 166 tests; frontend Vitest passed 347 tests and the production build passed. No live provider calls were made.
- The idle local API was restarted with Hindsight autostart disabled. Health reports `autostart_disabled`; the frontend returned HTTP 200.
- Next, verify live providers with an authorized local configuration.

### 2026-12-19 — Bind review job mode

- Job status exposes the persisted review mode. Polling checks mode continuity and validates the final result against it.
- Backend pytest passed 166 tests. Frontend Vitest passed 342 tests and the production build passed. No live provider calls were made.
- The local API was restarted with Hindsight autostart disabled to avoid provider calls. Health is available and reports Hindsight unavailable with reason `autostart_disabled`. The frontend returned HTTP 200.
- Next, verify live providers only with an authorized local configuration.

### 2026-12-19 — Validate stages at every job entry point
- Share active-stage checks across creation, discovery, repository summaries and polling. Updated test doubles to use actual comparison stages after the initial frontend run exposed stale fixtures.
- Backend pytest passed 166 tests. Frontend Vitest passed 341 tests on rerun and the production build passed. No live provider calls were made.

### 2026-12-19 — Add Access Service evaluation fixture
- Seed isolated synthetic history and a held-out permission-removal candidate; include its bank in the guarded demo reset.
- Offline tests cover answer omission, provenance and bank isolation. Backend pytest passed 166 tests; frontend Vitest passed 334 tests and the production build passed. No live provider calls were made.

### 2026-12-19 — Validate job-stage progression
- Reject unknown, incompatible and regressing running stages during status polling. Review and comparison tests cover backward transitions.
- Backend pytest passed 165 tests. Frontend Vitest passed 334 tests and the production build passed. No live provider calls were made.

### 2026-12-19 — Report memory job stages
- Persist separate recall and generation stages for memory reviews and comparisons, with workspace labels.
- Backend pytest passed 165 tests. Frontend Vitest passed 330 tests and the production build passed. Local doubles only; no live provider calls were made.

### 2026-12-19 — Redact unexpected synchronous review failures
- Return a safe HTTP 503 for unexpected review exceptions, with a generic warning and no provider details.
- Backend pytest passed 163 tests. Frontend Vitest passed 330 tests and the production build passed. No live provider calls were made.

### 2026-12-19 — Identify memory recall timeouts
- Report safe Hindsight recall timeout codes in synchronous reviews and background jobs; explain them in the workspace.
- Backend pytest passed 158 tests. Frontend Vitest passed 330 tests and the production build passed. Local doubles only; live provider behavior remains unverified.

### 2026-12-19 — Bound review model requests
- Configure a 45-second Gemini HTTP timeout and surface timeout failures in review jobs and the workspace.
- Backend pytest passed 157 tests. Frontend Vitest passed 329 tests and the production build passed. No live provider calls were made.

### 2026-12-19 — Add Notifications Service evaluation fixture
- Seed an isolated synthetic history and held-out receipt candidate, with a transactional delivery decision and answer-free recall query. Include its bank in explicit demo reset.
- Backend pytest passed 155 tests. Frontend Vitest passed 328 tests and the production build passed. No provider calls were made; live verification remains pending.

### 2026-12-19 — Surface failed memory retention
- Health counts failed documents across repositories and the workspace directs users to Team DNA.
- Backend pytest passed 154 tests. Frontend Vitest passed 328 tests and the production build passed. No provider calls were made.

### 2026-12-19 — Explain unavailable memory startup
- Health reports bounded startup reasons and the workspace displays safe explanations.
- Backend pytest passed 153 tests. Frontend Vitest passed 327 tests and the production build passed. No provider calls were made.

### 2026-12-19 — Validate restored comparison provenance
- Recheck source identity and chronology for stored validated evidence before returning comparisons.
- Backend pytest passed 152 tests. Frontend Vitest passed 326 tests and the production build passed. No provider calls were made.

### 2026-12-18 — Filter comparison prompts by chronology
- Comparison workers and the evaluation CLI exclude future and self-sourced decisions before prompting, and recheck eligibility before persisting citations.
- Backend pytest passed 150 tests. Frontend Vitest passed 326 tests and the production build passed. No provider calls were made.

### 2026-12-18 — Validate evaluation chronology
- Exclude catalog sources that do not predate the candidate and decisions effective after it.
- Backend pytest passed 147 tests. Frontend Vitest passed 326 tests and the production build passed. No provider calls were made.

### 2026-12-18 — Validate comparison model identity
- Omit stored comparisons when provider or model identity is missing or differs between runs.
- Backend pytest passed 144 tests. Frontend Vitest passed 326 tests and the production build passed. No provider calls were made.

### 2026-12-18 — Validate single-review job results
- Require completed single-review results to match the job's PR and memory mode. Omit invalid run references.
- Backend pytest passed 141 tests. Frontend Vitest passed 326 tests and the production build passed. No provider calls were made.

### 2026-12-18 — Validate evaluation catalog provenance
- Omit catalog entries with unconfirmed decisions or identical source and candidate PRs.
- Backend pytest passed 137 tests, including both corrupted catalog cases. Frontend Vitest passed 326 tests and the production build passed. No provider calls were made.

### 2026-12-18 — Validate stored comparison roles
- Omit comparisons with duplicate, incomplete, or incorrectly assigned runs from job and catalog reads.
- Backend pytest passed 135 tests, including corrupted role/status pairs. Frontend Vitest passed 326 tests and the production build passed. No provider calls were made.

### 2026-12-17 — Validate retention provenance
- Reject a source PR from another repository or a document bank that differs from the repository mapping before retention.
- Backend pytest passed 117 tests, including both mismatch cases with a local client double. Live provider verification was not run.
- Frontend Vitest passed 326 tests and the production build passed. No provider calls were made.
