import { useEffect, useRef, useState } from "react";
import { Link } from "react-router-dom";
import { api, isTransientRequestError, validateRepositoryActiveProgress, type Decision, type PullRequestSummary, type RepositoryActiveJob, type Summary } from "../api";
import { ActiveJobDetails } from "../components/ActiveJobDetails";
import { EmptyNote, ErrorNote, LoadingNote } from "../components/Status";
import { designStatus, formatWhen, recentPullRequests, sourceLabel, statValue } from "../text";
import { useWorkspace } from "../workspace";

const ACTIVE_WORK_REFRESH_MS = import.meta.env.MODE === "test" ? 10 : 5000;
const ACTIVE_WORK_RETRY_DELAYS_MS = import.meta.env.MODE === "test" ? [1, 2, 4] as const : [1000, 2000, 4000] as const;

function summaryMatchesCatalogs(summary: Summary, prs: PullRequestSummary[], decisions: Decision[]): boolean {
  return summary.pr_count === prs.length
    && summary.decision_count === decisions.length
    && summary.active_decisions === decisions.filter((item) => item.status === "active").length
    && summary.superseded_decisions === decisions.filter((item) => item.status === "superseded").length
    && summary.pending_decisions === decisions.filter((item) => item.status === "proposed").length;
}

export function OverviewPage() {
  const { repoId, repositories } = useWorkspace();
  const repo = repositories.find((item) => item.id === repoId);
  const [summary, setSummary] = useState<Summary | null>(null);
  const [summaryError, setSummaryError] = useState("");
  const [prs, setPrs] = useState<PullRequestSummary[]>([]);
  const [decisions, setDecisions] = useState<Decision[]>([]);
  const [activeJobs, setActiveJobs] = useState<RepositoryActiveJob[]>([]);
  const [activeJobsError, setActiveJobsError] = useState("");
  const [activeJobsRetryKey, setActiveJobsRetryKey] = useState(0);
  const [activeJobsCheckedAt, setActiveJobsCheckedAt] = useState<string>();
  const [activeWorkAnnouncement, setActiveWorkAnnouncement] = useState("");
  const hadActiveJobs = useRef(false);
  const manualRetryPending = useRef(false);
  const overviewHeadingRef = useRef<HTMLHeadingElement>(null);
  const activeWorkHeadingRef = useRef<HTMLHeadingElement>(null);
  const activeWorkRetryRef = useRef<HTMLButtonElement>(null);
  const [pendingFocus, setPendingFocus] = useState<"overview" | "active" | "retry" | null>(null);
  const [listError, setListError] = useState("");
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    manualRetryPending.current = false;
    setPendingFocus(null);
  }, [repoId]);

  useEffect(() => {
    if (!pendingFocus) return;
    const target = pendingFocus === "active"
      ? activeWorkHeadingRef.current
      : pendingFocus === "retry"
        ? activeWorkRetryRef.current
        : overviewHeadingRef.current;
    if (target) {
      target.focus();
      setPendingFocus(null);
    }
  }, [pendingFocus, activeJobs.length, activeJobsError]);

  useEffect(() => {
    let cancelled = false;
    setLoading(true);
    setSummaryError("");
    setListError("");
    setSummary(null);
    setPrs([]);
    setDecisions([]);
    Promise.allSettled([api.summary(repoId), api.prs(repoId), api.decisions(repoId)]).then(([summaryResult, prResult, decisionResult]) => {
      if (cancelled) return;
      const trustedPrs = prResult.status === "fulfilled" ? prResult.value : null;
      const trustedDecisions = decisionResult.status === "fulfilled" ? decisionResult.value : null;
      if (summaryResult.status === "fulfilled" && trustedPrs && trustedDecisions
        && summaryMatchesCatalogs(summaryResult.value, trustedPrs, trustedDecisions)) {
        setSummary(summaryResult.value);
      } else {
        setSummary(null);
        setSummaryError("Repository summary is unavailable.");
      }
      const problems: string[] = [];
      if (prResult.status === "fulfilled") setPrs(prResult.value);
      else problems.push(prResult.reason instanceof Error ? prResult.reason.message : "Pull requests are unavailable.");
      if (decisionResult.status === "fulfilled") setDecisions(decisionResult.value);
      else problems.push(decisionResult.reason instanceof Error ? decisionResult.reason.message : "Decisions are unavailable.");
      if (prResult.status === "rejected") setPrs([]);
      if (decisionResult.status === "rejected") setDecisions([]);
      setListError(problems.join(" "));
      setLoading(false);
    });
    return () => {
      cancelled = true;
    };
  }, [repoId]);

  useEffect(() => {
    let cancelled = false;
    let timer = 0;
    let consecutiveFailures = 0;
    let waitingForVisibility = false;
    let visibilityResumeEnabled = true;
    let refreshing = false;
    let previousJobs: RepositoryActiveJob[] = [];
    setActiveJobs([]);
    setActiveJobsError("");
    setActiveJobsCheckedAt(undefined);
    setActiveWorkAnnouncement("");
    hadActiveJobs.current = false;

    function scheduleRefresh(delay: number) {
      window.clearTimeout(timer);
      timer = 0;
      if (document.visibilityState === "hidden") {
        waitingForVisibility = true;
        return;
      }
      waitingForVisibility = false;
      timer = window.setTimeout(() => {
        timer = 0;
        void refresh();
      }, delay);
    }

    function handleVisibilityChange() {
      if (cancelled || !visibilityResumeEnabled) return;
      if (document.visibilityState === "hidden") {
        window.clearTimeout(timer);
        timer = 0;
        waitingForVisibility = true;
      } else if (waitingForVisibility) {
        waitingForVisibility = false;
        void refresh();
      }
    }

    async function refresh() {
      if (refreshing || cancelled) return;
      refreshing = true;
      try {
        const rows = await api.repositoryActiveJobs(repoId);
        if (cancelled) return;
        validateRepositoryActiveProgress(previousJobs, rows);
        previousJobs = rows;
        consecutiveFailures = 0;
        visibilityResumeEnabled = true;
        setActiveJobs(rows);
        setActiveJobsError("");
        setActiveJobsCheckedAt(new Date().toISOString());
        if (manualRetryPending.current) {
          manualRetryPending.current = false;
          setPendingFocus(rows.length > 0 ? "active" : "overview");
        }
        if (rows.length > 0) {
          hadActiveJobs.current = true;
          setActiveWorkAnnouncement("");
          scheduleRefresh(ACTIVE_WORK_REFRESH_MS);
        } else if (hadActiveJobs.current) {
          hadActiveJobs.current = false;
          setActiveWorkAnnouncement("Active work is no longer running. Open the pull request to inspect its saved result or failure.");
        }
      } catch (reason) {
        if (cancelled) return;
        if (isTransientRequestError(reason) && consecutiveFailures < ACTIVE_WORK_RETRY_DELAYS_MS.length) {
          const delay = ACTIVE_WORK_RETRY_DELAYS_MS[consecutiveFailures];
          consecutiveFailures += 1;
          setActiveJobsError("Active work status was interrupted. Retrying the read-only summary…");
          scheduleRefresh(delay);
          return;
        }
        setActiveJobs([]);
        setActiveJobsError("Active work is unavailable.");
        visibilityResumeEnabled = false;
        waitingForVisibility = false;
        if (manualRetryPending.current) {
          manualRetryPending.current = false;
          setPendingFocus("retry");
        }
      } finally {
        refreshing = false;
      }
    }

    document.addEventListener("visibilitychange", handleVisibilityChange);
    scheduleRefresh(0);
    return () => {
      cancelled = true;
      window.clearTimeout(timer);
      document.removeEventListener("visibilitychange", handleVisibilityChange);
    };
  }, [repoId, activeJobsRetryKey]);

  const name = summary?.display_name || repo?.display_name || repoId;
  const recent = recentPullRequests(prs);
  const checkActiveWorkAgain = () => {
    manualRetryPending.current = true;
    setActiveJobsRetryKey((value) => value + 1);
  };

  return (
    <div className="page">
      <header className="page-head">
        <div>
          <h1 ref={overviewHeadingRef} tabIndex={-1}>Repository overview</h1>
          <p>Engineering memory for {name}.</p>
        </div>
      </header>
      {loading ? <LoadingNote>Loading repository overview…</LoadingNote> : null}
      {summaryError ? <ErrorNote>{summaryError}</ErrorNote> : null}
      {summary ? (
        <section className="stat-grid" aria-label="Repository counts">
          <article className="card stat-card" aria-label="Pull requests">
            <span>Pull requests</span>
            <strong>{statValue(summary.pr_count)}</strong>
            <small>Indexed in this repository</small>
          </article>
          <article className="card stat-card" aria-label="Recorded decisions">
            <span>Recorded decisions</span>
            <strong>{statValue(summary.decision_count)}</strong>
            <small>{statValue(summary.active_decisions)} active · {statValue(summary.superseded_decisions)} superseded · {statValue(summary.pending_decisions)} pending</small>
          </article>
          <article className="card stat-card" aria-label="Review runs">
            <span>Review runs</span>
            <strong>{statValue(summary.review_run_count)}</strong>
            <small>Completed CodeDNA reviews</small>
          </article>
        </section>
      ) : null}
      {listError ? <ErrorNote>{listError}</ErrorNote> : null}
      {activeJobsError ? (
        <ErrorNote>
          <span>{activeJobsError}</span>
          {activeJobsError === "Active work is unavailable." ? (
            <button
              ref={activeWorkRetryRef}
              className="secondary"
              type="button"
              onClick={checkActiveWorkAgain}
            >
              Check active work again
            </button>
          ) : null}
        </ErrorNote>
      ) : null}
      <p className="sr-only" role="status" aria-live="polite" aria-atomic="true">{activeWorkAnnouncement}</p>
      {!loading && activeJobsCheckedAt && activeJobs.length === 0 && !activeJobsError ? (
        <section className="card active-work-empty" aria-labelledby="no-active-work-heading">
          <h2 id="no-active-work-heading">No active work</h2>
          <p>No queued or running CodeDNA reviews or Memory Lab comparisons were found.</p>
          <p className="quiet active-work-checked">
            Last checked <time dateTime={activeJobsCheckedAt}>{formatWhen(activeJobsCheckedAt) ?? activeJobsCheckedAt}</time>
          </p>
          <button className="secondary" type="button" onClick={checkActiveWorkAgain}>Check for active work</button>
        </section>
      ) : null}
      {!loading && activeJobs.length > 0 ? (
        <section className="card active-work" aria-labelledby="active-work-heading">
          <div className="panel-head">
            <div>
              <h2 ref={activeWorkHeadingRef} id="active-work-heading" tabIndex={-1}>Active work</h2>
              <p className="quiet">Read-only status from persisted background jobs. Opening a PR does not start new provider work.</p>
              {activeJobsCheckedAt ? (
                <p className="quiet active-work-checked">
                  Last checked <time dateTime={activeJobsCheckedAt}>{formatWhen(activeJobsCheckedAt) ?? activeJobsCheckedAt}</time>
                </p>
              ) : null}
            </div>
            <span className="nav-count" aria-label={`${activeJobs.length} active jobs`}>{activeJobs.length}</span>
          </div>
          <ul className="active-work-list">
            {activeJobs.map((job) => (
              <li key={job.jobId}>
                <div>
                  <Link to={`/repos/${repoId}/prs/${job.prId}`}>PR #{job.prNumber}: {job.prTitle}</Link>
                  <p>{job.kind === "comparison" ? "Memory Lab comparison" : job.reviewMode === "memory" ? "Memory-assisted review" : "Baseline review"} · {job.status} · {job.stage.replaceAll("_", " ")}</p>
                </div>
                <ActiveJobDetails
                  jobId={job.jobId}
                  status={`${job.status} · ${job.stage.replaceAll("_", " ")}`}
                  createdAt={job.createdAt}
                  updatedAt={job.updatedAt}
                />
              </li>
            ))}
          </ul>
        </section>
      ) : null}
      <div className="split">
        <section className="card list-card">
          <div className="panel-head">
            <h2>Pull requests</h2>
          </div>
          {recent.length === 0 && !loading ? <EmptyNote title="No pull requests">Nothing is indexed for this repository yet.</EmptyNote> : null}
          {recent.length > 0 ? (
            <table className="table">
              <thead>
                <tr><th scope="col">#</th><th scope="col">Title</th><th scope="col">Opened</th></tr>
              </thead>
              <tbody>
                {recent.map((item) => (
                  <tr key={item.id}>
                    <td>#{item.number}</td>
                    <td><Link to={`/repos/${repoId}/prs/${item.id}`}>{item.title}</Link></td>
                    <td>{formatWhen(item.created_at) ?? "—"}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          ) : null}
        </section>
        <section className="card list-card">
          <div className="panel-head">
            <h2>Decisions</h2>
          </div>
          {decisions.length === 0 && !loading ? <EmptyNote title="No decisions">No design decisions are recorded for this repository.</EmptyNote> : null}
          {decisions.length > 0 ? (
            <table className="table">
              <thead>
                <tr><th scope="col">Decision</th><th scope="col">Status</th><th scope="col">Source</th></tr>
              </thead>
              <tbody>
                {decisions.map((item) => (
                  <tr key={item.id}>
                    <td><Link to={`/repos/${repoId}/dna/${item.id}`}>{item.title}</Link></td>
                    <td><span className={`status ${item.status}`}>{item.status}</span> <span className="quiet">{designStatus(item.status)}</span></td>
                    <td>{sourceLabel(item, recent) ?? "—"}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          ) : null}
        </section>
      </div>
    </div>
  );
}
