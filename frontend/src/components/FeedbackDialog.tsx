import { useEffect, useId, useRef, useState } from "react";
import type { Finding } from "../api";
import { bindingCopy, FEEDBACK_CHOICES, feedbackPayload, type FeedbackChoice } from "../text";

export function FeedbackDialog({
  finding,
  submitFeedback,
  onClose,
  onSaved,
}: {
  finding: Finding;
  submitFeedback: (findingId: string, action: string, reason: string) => Promise<{ id: string; binding: boolean }>;
  onClose: () => void;
  onSaved: (message: string) => void;
}) {
  const titleId = useId();
  const dialogRef = useRef<HTMLDivElement>(null);
  const onCloseRef = useRef(onClose);
  const [choice, setChoice] = useState<FeedbackChoice | "">("");
  const [note, setNote] = useState("");
  const [pending, setPending] = useState(false);
  const [error, setError] = useState("");

  onCloseRef.current = onClose;

  useEffect(() => {
    const returnTarget = document.activeElement instanceof HTMLElement ? document.activeElement : null;
    dialogRef.current?.focus();
    function onKey(event: KeyboardEvent) {
      if (event.key === "Escape") {
        event.preventDefault();
        onCloseRef.current();
        return;
      }
      if (event.key !== "Tab" || !dialogRef.current) return;
      const focusable = Array.from(
        dialogRef.current.querySelectorAll<HTMLElement>(
          'button:not([disabled]), input:not([disabled]), textarea:not([disabled]), select:not([disabled]), a[href], [tabindex]:not([tabindex="-1"])',
        ),
      );
      if (focusable.length === 0) {
        event.preventDefault();
        dialogRef.current.focus();
        return;
      }
      const first = focusable[0];
      const last = focusable[focusable.length - 1];
      if (event.shiftKey && (document.activeElement === first || document.activeElement === dialogRef.current)) {
        event.preventDefault();
        last.focus();
      } else if (!event.shiftKey && (document.activeElement === last || document.activeElement === dialogRef.current)) {
        event.preventDefault();
        first.focus();
      }
    }
    window.addEventListener("keydown", onKey);
    return () => {
      window.removeEventListener("keydown", onKey);
      returnTarget?.focus();
    };
  }, []);

  async function save() {
    if (!choice) return;
    setPending(true);
    setError("");
    try {
      const payload = feedbackPayload(choice, note);
      const result = await submitFeedback(finding.id, payload.action, payload.reason);
      onSaved(`${finding.title}: ${bindingCopy(result.binding)}`);
      onClose();
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : "Feedback failed");
      setPending(false);
    }
  }

  return (
    <div className="modal-backdrop" onMouseDown={onClose}>
      <div
        className="modal"
        role="dialog"
        aria-modal="true"
        aria-labelledby={titleId}
        tabIndex={-1}
        ref={dialogRef}
        onMouseDown={(event) => event.stopPropagation()}
      >
        <div className="modal-head">
          <h2 id={titleId}>Record review feedback</h2>
          <button type="button" className="icon-button" aria-label="Close feedback" onClick={onClose}>×</button>
        </div>
        <p>Your note is stored as review feedback. This does not change the active design.</p>
        <p className="finding-ref">{finding.title}</p>
        <form
          onSubmit={(event) => {
            event.preventDefault();
            void save();
          }}
        >
          <fieldset>
            <legend>What best describes the issue?</legend>
            {FEEDBACK_CHOICES.map((item) => (
              <label className="choice" key={item.id}>
                <input
                  type="radio"
                  name="feedback-choice"
                  value={item.id}
                  checked={choice === item.id}
                  onChange={() => setChoice(item.id)}
                />
                <span>{item.label}</span>
              </label>
            ))}
          </fieldset>
          <label className="stack" htmlFor="feedback-note">Additional context</label>
          <textarea
            id="feedback-note"
            value={note}
            onChange={(event) => setNote(event.target.value)}
            rows={3}
            placeholder="Optional detail for this review"
          />
          {error ? <p className="form-error" role="alert">{error}</p> : null}
          <div className="modal-actions">
            <button type="button" onClick={onClose}>Cancel</button>
            <button type="submit" className="primary" disabled={!choice || pending}>{pending ? "Saving…" : "Save feedback"}</button>
          </div>
        </form>
      </div>
    </div>
  );
}
