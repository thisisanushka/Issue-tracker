import clsx from "clsx";
import { type FormEvent, useEffect, useId, useRef, useState } from "react";
import type { MentionResult } from "../../api/issue";
import {
  deleteComment,
  getIssue,
  listIssues,
  patchComment,
  patchIssue,
  postComment,
  searchMentions,
} from "../../api/issue";
import { getProjectMembers } from "../../api/project";
import { getApiErrorMessage } from "../../lib/api";
import { datetimeLocalToDueISO, dueIsoToDatetimeLocalValue } from "../../lib/issueDueDate";
import { ISSUE_PRIORITIES, ISSUE_STATUSES, ISSUE_TYPES } from "../../lib/issueFieldOptions";
import { STATUS_CHIP } from "../../lib/issueStatusChips";
import { useAuthStore } from "../../store/authStore";
import type { IssueDetail, UpdateIssueRequest } from "../../types/issue";
import type { ProjectMember } from "../../types/project";
import { renderWithLinks } from "../../utils/linkify";

// ─── helpers ────────────────────────────────────────────────────────────────

function formatWhen(iso: string | null | undefined): string {
  if (!iso) return "—";
  const t = Date.parse(iso);
  if (Number.isNaN(t)) return iso;
  return new Date(t).toLocaleString(undefined, { dateStyle: "medium", timeStyle: "short" });
}

function timeAgo(iso: string | null | undefined): string {
  if (!iso) return "";
  const diff = Date.now() - Date.parse(iso);
  const mins = Math.floor(diff / 60000);
  if (mins < 1) return "just now";
  if (mins < 60) return `${mins}m ago`;
  const hours = Math.floor(mins / 60);
  if (hours < 24) return `${hours}h ago`;
  return `${Math.floor(hours / 24)}d ago`;
}

const PRIORITY_COLOR: Record<string, string> = {
  LOW: "text-green-600 dark:text-green-400",
  MEDIUM: "text-yellow-600 dark:text-yellow-400",
  HIGH: "text-orange-600 dark:text-orange-400",
  CRITICAL: "text-red-600 dark:text-red-400",
};

// ─── draft types ────────────────────────────────────────────────────────────

type IssueDraft = {
  status: string;
  issue_type: string;
  priority: string;
  description: string;
  assigneeUserId: string;
  parentId: string;
  dueLocal: string;
};

function draftFromIssue(issue: IssueDetail): IssueDraft {
  return {
    status: issue.status,
    issue_type: issue.issue_type,
    priority: issue.priority,
    description: issue.description ?? "",
    assigneeUserId: issue.assignee_id ?? "",
    parentId: issue.parent_id ?? "",
    dueLocal: dueIsoToDatetimeLocalValue(issue.due_date),
  };
}

function buildPatch(
  issue: IssueDetail,
  d: IssueDraft,
  members: ProjectMember[],
): UpdateIssueRequest {
  const patch: UpdateIssueRequest = {};
  if (d.status !== issue.status) patch.status = d.status;
  if (d.issue_type !== issue.issue_type) patch.issue_type = d.issue_type;
  if (d.priority !== issue.priority) patch.priority = d.priority;
  const desc = d.description.trim();
  if (desc !== (issue.description ?? "")) patch.description = desc === "" ? null : desc;
  if (d.assigneeUserId !== (issue.assignee_id ?? "")) {
    if (d.assigneeUserId === "") {
      patch.assignee_id = null;
      patch.assignee_name = null;
    } else {
      const m = members.find((x) => x.user_id === d.assigneeUserId);
      patch.assignee_id = d.assigneeUserId;
      patch.assignee_name = m?.username ?? issue.assignee_name ?? "";
    }
  }
  if (d.parentId !== (issue.parent_id ?? "")) {
    patch.parent_id = d.parentId === "" ? null : d.parentId;
  }
  if (d.dueLocal.trim() !== dueIsoToDatetimeLocalValue(issue.due_date)) {
    patch.due_date = datetimeLocalToDueISO(d.dueLocal);
  }
  return patch;
}

// ─── sidebar field ──────────────────────────────────────────────────────────

function SideField({ label, children }: Readonly<{ label: string; children: React.ReactNode }>) {
  return (
    <div className="space-y-0.5">
      <p className="text-[10px] font-semibold uppercase tracking-wider text-zinc-400 dark:text-zinc-500">
        {label}
      </p>
      <div className="text-sm font-medium text-zinc-800 dark:text-zinc-200">{children}</div>
    </div>
  );
}

// ─── main component ─────────────────────────────────────────────────────────

type IssueDetailPanelProps = {
  projectId: string;
  issueId: string;
  canEditIssue: boolean;
  onBack: () => void;
  onIssueUpdated?: () => void;
};

export function IssueDetailPanel({
  projectId,
  issueId,
  canEditIssue,
  onBack,
  onIssueUpdated,
}: Readonly<IssueDetailPanelProps>) {
  const user = useAuthStore((s) => s.user);

  const [issue, setIssue] = useState<IssueDetail | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  // edit
  const [isEditing, setIsEditing] = useState(false);
  const [draft, setDraft] = useState<IssueDraft | null>(null);
  const [members, setMembers] = useState<ProjectMember[]>([]);
  const [siblingIssues, setSiblingIssues] = useState<IssueDetail[]>([]);
  const [optionsLoading, setOptionsLoading] = useState(false);
  const [patching, setPatching] = useState(false);
  const [patchError, setPatchError] = useState<string | null>(null);

  // comment
  const [commentBody, setCommentBody] = useState("");
  const [submittingComment, setSubmittingComment] = useState(false);
  const [commentError, setCommentError] = useState<string | null>(null);

  const statusId = useId();
  const typeId = useId();
  const priorityId = useId();
  const assigneeId = useId();
  const parentId = useId();
  const dueId = useId();
  const descId = useId();
  // ─── comment inline-edit state ────────────────────────────────────────────

  /** ID of the comment currently open in the inline editor, or null. */
  const [editingCommentId, setEditingCommentId] = useState<string | null>(null);
  /** Draft text while a comment is being edited inline. */
  const [editBody, setEditBody] = useState("");
  const [savingEdit, setSavingEdit] = useState(false);
  const [editError, setEditError] = useState<string | null>(null);
  /** ID of the comment whose soft-delete is in flight, or null. */
  const [deletingCommentId, setDeletingCommentId] = useState<string | null>(null);

  const [sidebarCollapsed, setSidebarCollapsed] = useState(true);

  // ─── @mention autocomplete state ─────────────────────────────────────────

  const [mentionResults, setMentionResults] = useState<MentionResult[]>([]);
  const [showMentionDropdown, setShowMentionDropdown] = useState(false);
  /** Highlighted row index in the mention dropdown (for keyboard navigation). */
  const [mentionIndex, setMentionIndex] = useState(0);

  const commentTextareaRef = useRef<HTMLTextAreaElement>(null);
  /** Debounce timer for the mention search network call. */
  const mentionDebounceRef = useRef<ReturnType<typeof setTimeout> | null>(null);

  // ─── load issue ───────────────────────────────────────────────────────────

  useEffect(() => {
    let cancelled = false;
    setLoading(true);
    setError(null);
    setIsEditing(false);
    setDraft(null);
    setCommentBody("");

    void (async () => {
      try {
        const data = await getIssue(projectId, issueId);
        if (!cancelled) setIssue(data);
      } catch (e) {
        if (!cancelled) {
          setIssue(null);
          setError(getApiErrorMessage(e));
        }
      } finally {
        if (!cancelled) setLoading(false);
      }
    })();

    return () => {
      cancelled = true;
    };
  }, [projectId, issueId]);

  // ─── refresh ──────────────────────────────────────────────────────────────

  async function refresh() {
    try {
      const data = await getIssue(projectId, issueId);
      setIssue(data);
    } catch {
      /* silent */
    }
  }

  // ─── edit ─────────────────────────────────────────────────────────────────

  async function startEdit() {
    if (!issue || !canEditIssue) return;
    setOptionsLoading(true);
    setPatchError(null);
    try {
      const [m, issues] = await Promise.all([getProjectMembers(projectId), listIssues(projectId)]);
      setMembers(m);
      setSiblingIssues(issues.filter((i) => i.issue_id !== issue.issue_id));
      setDraft(draftFromIssue(issue));
      setIsEditing(true);
    } catch (e) {
      setPatchError(getApiErrorMessage(e));
    } finally {
      setOptionsLoading(false);
    }
  }

  async function handleSave(e: FormEvent) {
    e.preventDefault();
    if (!issue || !draft) return;
    const patch = buildPatch(issue, draft, members);
    if (Object.keys(patch).length === 0) {
      setPatchError("No changes to save.");
      return;
    }
    setPatching(true);
    setPatchError(null);
    try {
      await patchIssue(projectId, issueId, patch);
      await refresh();
      setIsEditing(false);
      setDraft(null);
      onIssueUpdated?.();
    } catch (e) {
      setPatchError(getApiErrorMessage(e));
    } finally {
      setPatching(false);
    }
  }

  // ─── comment ──────────────────────────────────────────────────────────────

  async function handlePostComment(e: FormEvent) {
    e.preventDefault();
    const body = commentBody.trim();
    if (!body) return;
    setSubmittingComment(true);
    setCommentError(null);
    try {
      await postComment(projectId, issueId, body);
      setCommentBody("");
      await refresh();
    } catch (e) {
      setCommentError(getApiErrorMessage(e));
    } finally {
      setSubmittingComment(false);
    }
  }

  // ─── comment edit ─────────────────────────────────────────────────────────

  /**
   * Opens the inline editor for a comment.
   */
  function startEditComment(commentId: string, currentBody: string) {
    setEditingCommentId(commentId);
    setEditBody(currentBody);
    setEditError(null);
  }

  /**
   * Saves edited comment.
   */
  async function handleSaveEdit(commentId: string) {
    const trimmed = editBody.trim();
    if (!trimmed) return;

    setSavingEdit(true);
    setEditError(null);

    try {
      await patchComment(projectId, issueId, commentId, trimmed);
      setEditingCommentId(null);
      setEditBody("");
      await refresh();
    } catch (e) {
      setEditError(getApiErrorMessage(e));
    } finally {
      setSavingEdit(false);
    }
  }

  // ─── comment delete ───────────────────────────────────────────────────────

  /**
   * Soft deletes a comment.
   */
  async function handleDeleteComment(commentId: string) {
    setDeletingCommentId(commentId);
    try {
      await deleteComment(projectId, issueId, commentId);
      await refresh();
    } finally {
      setDeletingCommentId(null);
    }
  }

  // ─── @mention autocomplete ────────────────────────────────────────────────

  function handleCommentChange(e: React.ChangeEvent<HTMLTextAreaElement>) {
    const value = e.target.value;
    setCommentBody(value);

    const cursorPos = e.target.selectionStart ?? value.length;
    const beforeCursor = value.slice(0, cursorPos);

    const mentionMatch = beforeCursor.match(/@(\w+)$/);

    if (mentionMatch) {
      const query = mentionMatch[1];

      if (mentionDebounceRef.current) clearTimeout(mentionDebounceRef.current);

      mentionDebounceRef.current = setTimeout(async () => {
        try {
          const results = await searchMentions(projectId, issueId, query);
          setMentionResults(results);
          setShowMentionDropdown(results.length > 0);
          setMentionIndex(0);
        } catch {
          setShowMentionDropdown(false);
        }
      }, 200);
    } else {
      if (mentionDebounceRef.current) clearTimeout(mentionDebounceRef.current);
      setShowMentionDropdown(false);
      setMentionResults([]);
    }
  }

  function handleCommentKeyDown(e: React.KeyboardEvent<HTMLTextAreaElement>) {
    if (!showMentionDropdown || mentionResults.length === 0) return;

    if (e.key === "ArrowDown") {
      e.preventDefault();
      setMentionIndex((i) => Math.min(i + 1, mentionResults.length - 1));
    } else if (e.key === "ArrowUp") {
      e.preventDefault();
      setMentionIndex((i) => Math.max(i - 1, 0));
    } else if (e.key === "Enter" || e.key === "Tab") {
      e.preventDefault();
      insertMention(mentionResults[mentionIndex].username);
    } else if (e.key === "Escape") {
      setShowMentionDropdown(false);
    }
  }

  function insertMention(username: string) {
    const textarea = commentTextareaRef.current;
    const cursorPos = textarea?.selectionStart ?? commentBody.length;

    const beforeCursor = commentBody.slice(0, cursorPos);
    const afterCursor = commentBody.slice(cursorPos);

    const mentionMatch = beforeCursor.match(/@(\w+)$/);
    if (!mentionMatch) return;

    const replacement = `@${username} `;

    const newBody =
      beforeCursor.slice(0, beforeCursor.length - mentionMatch[0].length) +
      replacement +
      afterCursor;

    setCommentBody(newBody);
    setShowMentionDropdown(false);

    setTimeout(() => {
      if (textarea) {
        const newCursor = beforeCursor.length - mentionMatch[0].length + replacement.length;

        textarea.focus();
        textarea.setSelectionRange(newCursor, newCursor);
      }
    }, 0);
  }

  // ─── member options ───────────────────────────────────────────────────────

  const memberOptions: ProjectMember[] = (() => {
    if (!issue) return members;
    const aid = issue.assignee_id;
    const an = issue.assignee_name;
    if (aid && !members.some((m) => m.user_id === aid)) {
      return [
        ...members,
        { user_id: aid, username: an?.trim() || "Member", user_email: "", role: "" },
      ];
    }
    return members;
  })();

  // ─── render ───────────────────────────────────────────────────────────────

  return (
    <div className="flex h-full flex-col overflow-hidden">
      {/* Top bar */}
      <div className="flex shrink-0 items-center gap-3 border-b border-zinc-200 bg-white px-4 py-2.5 dark:border-zinc-800 dark:bg-zinc-950">
        <button
          type="button"
          onClick={onBack}
          className="flex items-center gap-1.5 rounded-md px-2 py-1 text-xs font-medium text-zinc-500 transition-colors hover:bg-zinc-100 hover:text-zinc-800 dark:text-zinc-400 dark:hover:bg-zinc-800 dark:hover:text-zinc-200"
        >
          <svg
            className="h-3.5 w-3.5"
            fill="none"
            stroke="currentColor"
            strokeWidth={2}
            viewBox="0 0 24 24"
          >
            <title>Back</title>
            <path strokeLinecap="round" strokeLinejoin="round" d="M15 19l-7-7 7-7" />
          </svg>
          Back to issues
        </button>

        {issue && (
          <>
            <span className="text-zinc-300 dark:text-zinc-700" aria-hidden>
              |
            </span>
            <span className="font-mono text-xs text-zinc-400 dark:text-zinc-500">
              {issue.issue_id}
            </span>
            <span
              className={clsx(
                "inline-flex items-center rounded-full px-2 py-0.5 text-[11px] font-semibold",
                STATUS_CHIP[issue.status] ?? "bg-zinc-100 text-zinc-600",
              )}
            >
              {issue.status.replaceAll("_", " ")}
            </span>
          </>
        )}

        {issue && user && canEditIssue && (
          <div className="ml-auto">
            {!isEditing ? (
              <button
                type="button"
                disabled={optionsLoading}
                onClick={() => {
                  void startEdit();
                }}
                className="rounded-md bg-sky-600 px-3 py-1.5 text-xs font-semibold text-white transition-colors hover:bg-sky-700 disabled:opacity-50"
              >
                {optionsLoading ? "Loading…" : "Edit"}
              </button>
            ) : (
              <button
                type="button"
                onClick={() => {
                  setIsEditing(false);
                  setDraft(null);
                  setPatchError(null);
                }}
                className="rounded-md border border-zinc-300 px-3 py-1.5 text-xs font-semibold text-zinc-600 transition-colors hover:bg-zinc-50 dark:border-zinc-600 dark:text-zinc-400"
              >
                Cancel
              </button>
            )}
          </div>
        )}
      </div>

      {/* Body */}
      <div className="flex flex-1 overflow-hidden">
        {loading && (
          <div className="flex flex-1 items-center justify-center text-sm text-zinc-400">
            <span className="h-5 w-5 animate-spin rounded-full border-2 border-sky-500 border-t-transparent" />
          </div>
        )}

        {!loading && error && (
          <div className="m-4 rounded-lg border border-rose-200 bg-rose-50 px-4 py-3 text-sm text-rose-700 dark:border-rose-800 dark:bg-rose-950/40 dark:text-rose-300">
            {error}
          </div>
        )}

        {!loading && issue && (
          <div className="flex flex-1 overflow-hidden">
            {/* ── Main content ─────────────────────────────────────── */}
            <div className="flex flex-1 flex-col overflow-y-auto px-6 py-5">
              {/* Title */}
              <h1 className="text-xl font-bold leading-snug text-zinc-900 dark:text-zinc-50">
                {issue.title}
              </h1>
              <p className="mt-1 text-xs text-zinc-400 dark:text-zinc-500">
                Opened {timeAgo(issue.created_at)} by{" "}
                <span className="font-medium">{issue.reporter_name ?? "unknown"}</span>
                {issue.updated_at !== issue.created_at && ` · updated ${timeAgo(issue.updated_at)}`}
              </p>

              {/* Labels / badges */}
              {issue.labels.length > 0 && (
                <div className="mt-3 flex flex-wrap gap-1.5">
                  {issue.labels.map((l) => (
                    <span
                      key={l}
                      className="inline-flex items-center rounded-full bg-violet-100 px-2 py-0.5 text-[11px] font-semibold text-violet-700 dark:bg-violet-900/40 dark:text-violet-300"
                    >
                      {l}
                    </span>
                  ))}
                </div>
              )}

              <hr className="my-4 border-zinc-100 dark:border-zinc-800" />

              {/* Edit form OR description */}
              {isEditing && draft ? (
                <form
                  onSubmit={(e) => {
                    void handleSave(e);
                  }}
                  className="space-y-4"
                >
                  {patchError && (
                    <p className="rounded-lg border border-rose-200 bg-rose-50 px-3 py-2 text-sm text-rose-700 dark:border-rose-800 dark:bg-rose-950/40 dark:text-rose-300">
                      {patchError}
                    </p>
                  )}
                  <div className="grid gap-3 sm:grid-cols-2">
                    {/* Status */}
                    <div className="space-y-1">
                      <label
                        htmlFor={statusId}
                        className="text-xs font-semibold uppercase tracking-wider text-zinc-500"
                      >
                        Status
                      </label>
                      <select
                        id={statusId}
                        value={draft.status}
                        onChange={(e) =>
                          setDraft((d) => (d ? { ...d, status: e.target.value } : d))
                        }
                        className="w-full rounded-lg border border-zinc-200 bg-white px-3 py-2 text-sm text-zinc-800 shadow-sm outline-none focus:border-sky-400 focus:ring-1 focus:ring-sky-400 dark:border-zinc-700 dark:bg-zinc-900 dark:text-zinc-200"
                      >
                        {ISSUE_STATUSES.map((s) => (
                          <option key={s} value={s}>
                            {s.replaceAll("_", " ")}
                          </option>
                        ))}
                      </select>
                    </div>
                    {/* Type */}
                    <div className="space-y-1">
                      <label
                        htmlFor={typeId}
                        className="text-xs font-semibold uppercase tracking-wider text-zinc-500"
                      >
                        Type
                      </label>
                      <select
                        id={typeId}
                        value={draft.issue_type}
                        onChange={(e) =>
                          setDraft((d) => (d ? { ...d, issue_type: e.target.value } : d))
                        }
                        className="w-full rounded-lg border border-zinc-200 bg-white px-3 py-2 text-sm text-zinc-800 shadow-sm outline-none focus:border-sky-400 focus:ring-1 focus:ring-sky-400 dark:border-zinc-700 dark:bg-zinc-900 dark:text-zinc-200"
                      >
                        {ISSUE_TYPES.map((t) => (
                          <option key={t} value={t}>
                            {t}
                          </option>
                        ))}
                      </select>
                    </div>
                    {/* Priority */}
                    <div className="space-y-1">
                      <label
                        htmlFor={priorityId}
                        className="text-xs font-semibold uppercase tracking-wider text-zinc-500"
                      >
                        Priority
                      </label>
                      <select
                        id={priorityId}
                        value={draft.priority}
                        onChange={(e) =>
                          setDraft((d) => (d ? { ...d, priority: e.target.value } : d))
                        }
                        className="w-full rounded-lg border border-zinc-200 bg-white px-3 py-2 text-sm text-zinc-800 shadow-sm outline-none focus:border-sky-400 focus:ring-1 focus:ring-sky-400 dark:border-zinc-700 dark:bg-zinc-900 dark:text-zinc-200"
                      >
                        {ISSUE_PRIORITIES.map((p) => (
                          <option key={p} value={p}>
                            {p}
                          </option>
                        ))}
                      </select>
                    </div>
                    {/* Assignee */}
                    <div className="space-y-1">
                      <label
                        htmlFor={assigneeId}
                        className="text-xs font-semibold uppercase tracking-wider text-zinc-500"
                      >
                        Assignee
                      </label>
                      <select
                        id={assigneeId}
                        value={draft.assigneeUserId}
                        onChange={(e) =>
                          setDraft((d) => (d ? { ...d, assigneeUserId: e.target.value } : d))
                        }
                        className="w-full rounded-lg border border-zinc-200 bg-white px-3 py-2 text-sm text-zinc-800 shadow-sm outline-none focus:border-sky-400 focus:ring-1 focus:ring-sky-400 dark:border-zinc-700 dark:bg-zinc-900 dark:text-zinc-200"
                      >
                        <option value="">Unassigned</option>
                        {memberOptions.map((m) => (
                          <option key={m.user_id} value={m.user_id}>
                            {m.username}
                          </option>
                        ))}
                      </select>
                    </div>
                    {/* Due date */}
                    <div className="space-y-1 sm:col-span-2">
                      <label
                        htmlFor={dueId}
                        className="text-xs font-semibold uppercase tracking-wider text-zinc-500"
                      >
                        Due date
                      </label>
                      <input
                        id={dueId}
                        type="datetime-local"
                        value={draft.dueLocal}
                        onChange={(e) =>
                          setDraft((d) => (d ? { ...d, dueLocal: e.target.value } : d))
                        }
                        className="w-full rounded-lg border border-zinc-200 bg-white px-3 py-2 text-sm text-zinc-800 shadow-sm outline-none focus:border-sky-400 focus:ring-1 focus:ring-sky-400 dark:border-zinc-700 dark:bg-zinc-900 dark:text-zinc-200"
                      />
                    </div>
                    {/* Parent */}
                    <div className="space-y-1 sm:col-span-2">
                      <label
                        htmlFor={parentId}
                        className="text-xs font-semibold uppercase tracking-wider text-zinc-500"
                      >
                        Parent issue
                      </label>
                      <select
                        id={parentId}
                        value={draft.parentId}
                        onChange={(e) =>
                          setDraft((d) => (d ? { ...d, parentId: e.target.value } : d))
                        }
                        className="w-full rounded-lg border border-zinc-200 bg-white px-3 py-2 text-sm text-zinc-800 shadow-sm outline-none focus:border-sky-400 focus:ring-1 focus:ring-sky-400 dark:border-zinc-700 dark:bg-zinc-900 dark:text-zinc-200"
                      >
                        <option value="">None</option>
                        {[...siblingIssues]
                          .sort((a, b) => a.issue_id.localeCompare(b.issue_id))
                          .map((r) => (
                            <option key={r.issue_id} value={r.issue_id}>
                              {r.issue_id} — {r.title}
                            </option>
                          ))}
                      </select>
                    </div>
                    {/* Description */}
                    <div className="space-y-1 sm:col-span-2">
                      <label
                        htmlFor={descId}
                        className="text-xs font-semibold uppercase tracking-wider text-zinc-500"
                      >
                        Description
                      </label>
                      <textarea
                        id={descId}
                        rows={5}
                        value={draft.description}
                        onChange={(e) =>
                          setDraft((d) => (d ? { ...d, description: e.target.value } : d))
                        }
                        className="w-full resize-y rounded-lg border border-zinc-200 bg-white px-3 py-2 text-sm text-zinc-800 shadow-sm outline-none focus:border-sky-400 focus:ring-1 focus:ring-sky-400 dark:border-zinc-700 dark:bg-zinc-900 dark:text-zinc-200"
                      />
                    </div>
                  </div>
                  <div className="flex justify-end gap-2 pt-1">
                    <button
                      type="submit"
                      disabled={patching}
                      className="rounded-md bg-sky-600 px-4 py-1.5 text-sm font-semibold text-white transition-colors hover:bg-sky-700 disabled:opacity-50"
                    >
                      {patching ? "Saving…" : "Save changes"}
                    </button>
                  </div>
                </form>
              ) : (
                <div>
                  {issue.description ? (
                    <p className="whitespace-pre-wrap text-sm leading-relaxed text-zinc-700 dark:text-zinc-300">
                      {issue.description}
                    </p>
                  ) : (
                    <p className="text-sm italic text-zinc-400 dark:text-zinc-600">
                      No description provided.
                    </p>
                  )}
                </div>
              )}

              <hr className="my-6 border-zinc-100 dark:border-zinc-800" />

              {/* Activity */}
              <div>
                <h2 className="mb-4 text-sm font-semibold uppercase tracking-wider text-zinc-500 dark:text-zinc-400">
                  Activity
                  <span className="ml-2 rounded-full bg-zinc-100 px-1.5 py-0.5 text-[10px] font-bold text-zinc-500 dark:bg-zinc-800 dark:text-zinc-400">
                    {issue.comments.length}
                  </span>
                </h2>

                {/* ── Add comment (always at top) ── */}
                {user && (
                  <form
                    onSubmit={(e) => {
                      void handlePostComment(e);
                    }}
                    className="mb-6 flex gap-3"
                  >
                    <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-sky-600 text-[11px] font-bold text-white shadow-sm">
                      {user.username.slice(0, 2).toUpperCase()}
                    </div>
                    <div className="relative flex flex-1 flex-col gap-2">
                      <textarea
                        ref={commentTextareaRef}
                        rows={3}
                        value={commentBody}
                        onChange={handleCommentChange}
                        onKeyDown={handleCommentKeyDown}
                        placeholder="Add a comment…"
                        className="w-full resize-none rounded-xl border border-zinc-200 bg-white px-4 py-3 text-sm text-zinc-800 shadow-sm outline-none transition-all placeholder:text-zinc-400 focus:border-sky-400 focus:ring-2 focus:ring-sky-400/20 dark:border-zinc-700 dark:bg-zinc-900 dark:text-zinc-200 dark:placeholder-zinc-600 dark:focus:border-sky-500"
                      />
                      {showMentionDropdown && mentionResults.length > 0 && (
                        <ul className="absolute z-10 mt-1 max-h-40 w-56 overflow-y-auto rounded-lg border border-zinc-200 bg-white shadow-lg dark:border-zinc-700 dark:bg-zinc-900">
                          {mentionResults.map((r, i) => (
                            <li key={r.user_id}>
                              <button
                                type="button"
                                onMouseDown={(e) => {
                                  e.preventDefault();
                                  insertMention(r.username);
                                }}
                                className={clsx(
                                  "w-full px-3 py-2 text-left text-sm",
                                  i === mentionIndex
                                    ? "bg-sky-50 text-sky-700 dark:bg-sky-900/30 dark:text-sky-300"
                                    : "text-zinc-700 hover:bg-zinc-50 dark:text-zinc-300 dark:hover:bg-zinc-800",
                                )}
                              >
                                @{r.username}
                              </button>
                            </li>
                          ))}
                        </ul>
                      )}
                      {commentError && (
                        <p className="text-xs text-rose-600 dark:text-rose-400">{commentError}</p>
                      )}
                      <div className="flex justify-end">
                        <button
                          type="submit"
                          disabled={submittingComment || commentBody.trim() === ""}
                          className="rounded-lg bg-sky-600 px-4 py-1.5 text-sm font-semibold text-white shadow-sm transition-colors hover:bg-sky-700 disabled:opacity-40"
                        >
                          {submittingComment ? "Posting…" : "Comment"}
                        </button>
                      </div>
                    </div>
                  </form>
                )}

                {/* ── Comment list ── */}
                {issue.comments.length === 0 ? (
                  <p className="py-4 text-center text-sm text-zinc-400 dark:text-zinc-600">
                    No comments yet.
                  </p>
                ) : (
                  <ul className="space-y-3">
                    {issue.comments.map((c) => (
                      <li key={c.id} className="flex gap-3">
                        <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-zinc-700 text-[11px] font-bold text-zinc-200 shadow-sm dark:bg-zinc-600">
                          {(c.author_name ?? c.author_id).slice(0, 2).toUpperCase()}
                        </div>
                        <div className="flex-1 overflow-hidden rounded-xl border border-zinc-200 bg-white shadow-sm dark:border-zinc-700/60 dark:bg-zinc-900">
                          <div className="flex items-center gap-2 border-b border-zinc-100 bg-zinc-50 px-4 py-2 dark:border-zinc-800 dark:bg-zinc-800/60">
                            <span className="text-xs font-semibold text-zinc-700 dark:text-zinc-300">
                              {c.author_name ?? c.author_id}
                            </span>
                            <span className="text-zinc-300 dark:text-zinc-600" aria-hidden>
                              ·
                            </span>
                            <span className="text-[11px] text-zinc-400 dark:text-zinc-500">
                              {timeAgo(c.created_at)}
                            </span>
                            {user && c.author_id === user.id && editingCommentId !== c.id && (
                              <div className="ml-auto flex gap-1">
                                <button
                                  type="button"
                                  onClick={() => startEditComment(c.id, c.body)}
                                  className="rounded px-1.5 py-0.5 text-[11px] text-zinc-400 hover:bg-zinc-100 hover:text-zinc-700 dark:hover:bg-zinc-700 dark:hover:text-zinc-200"
                                >
                                  Edit
                                </button>
                                <button
                                  type="button"
                                  disabled={deletingCommentId === c.id}
                                  onClick={() => {
                                    void handleDeleteComment(c.id);
                                  }}
                                  className="rounded px-1.5 py-0.5 text-[11px] text-zinc-400 hover:bg-rose-50 hover:text-rose-600 dark:hover:bg-rose-950/30 dark:hover:text-rose-400 disabled:opacity-50"
                                >
                                  {deletingCommentId === c.id ? "Deleting…" : "Delete"}
                                </button>
                              </div>
                            )}
                          </div>
                          {editingCommentId === c.id ? (
                            <div className="space-y-2 px-4 py-3">
                              <textarea
                                rows={3}
                                value={editBody}
                                onChange={(e) => setEditBody(e.target.value)}
                                className="w-full resize-y rounded-lg border border-zinc-200 bg-white px-3 py-2 text-sm text-zinc-800 shadow-sm outline-none focus:border-sky-400 focus:ring-1 focus:ring-sky-400 dark:border-zinc-700 dark:bg-zinc-900 dark:text-zinc-200"
                              />
                              {editError && (
                                <p className="text-xs text-rose-600 dark:text-rose-400">
                                  {editError}
                                </p>
                              )}
                              <div className="flex justify-end gap-2">
                                <button
                                  type="button"
                                  onClick={() => {
                                    setEditingCommentId(null);
                                    setEditBody("");
                                  }}
                                  className="rounded-md border border-zinc-300 px-3 py-1 text-xs font-semibold text-zinc-600 hover:bg-zinc-50 dark:border-zinc-600 dark:text-zinc-400"
                                >
                                  Cancel
                                </button>
                                <button
                                  type="button"
                                  disabled={savingEdit}
                                  onClick={() => {
                                    void handleSaveEdit(c.id);
                                  }}
                                  className="rounded-md bg-sky-600 px-3 py-1 text-xs font-semibold text-white hover:bg-sky-700 disabled:opacity-50"
                                >
                                  {savingEdit ? "Saving…" : "Save"}
                                </button>
                              </div>
                            </div>
                          ) : (
                            <p className="whitespace-pre-wrap px-4 py-3 text-sm leading-relaxed text-zinc-700 dark:text-zinc-300">
                              {renderWithLinks(c.body)}
                            </p>
                          )}
                        </div>
                      </li>
                    ))}
                  </ul>
                )}
              </div>
            </div>

            {/* ── Sidebar ───────────────────────────────────────────── */}
            <div className="flex shrink-0">
              {/* Collapse toggle tab */}
              <div className="flex flex-col items-center justify-center">
                <button
                  type="button"
                  onClick={() => setSidebarCollapsed((c) => !c)}
                  title={sidebarCollapsed ? "Show details" : "Hide details"}
                  className="flex h-7 w-4 items-center justify-center rounded-l-md border border-r-0 border-zinc-200 bg-zinc-50 text-zinc-400 shadow-sm transition-colors hover:bg-zinc-100 hover:text-zinc-700 dark:border-zinc-700 dark:bg-zinc-900 dark:hover:bg-zinc-800 dark:hover:text-zinc-200"
                >
                  <svg
                    className="h-3 w-3"
                    fill="none"
                    stroke="currentColor"
                    strokeWidth={2.5}
                    viewBox="0 0 24 24"
                  >
                    <title>{sidebarCollapsed ? "Expand" : "Collapse"}</title>
                    {sidebarCollapsed ? (
                      <path strokeLinecap="round" strokeLinejoin="round" d="M15 19l-7-7 7-7" />
                    ) : (
                      <path strokeLinecap="round" strokeLinejoin="round" d="M9 5l7 7-7 7" />
                    )}
                  </svg>
                </button>
              </div>
              <aside
                className="overflow-hidden border-l border-zinc-100 transition-all duration-200 dark:border-zinc-800"
                style={{ width: sidebarCollapsed ? 0 : 224, minWidth: sidebarCollapsed ? 0 : 224 }}
              >
                <div className="overflow-y-auto px-4 py-5">
                  <div className="space-y-5">
                    <SideField label="Status">
                      <span
                        className={clsx(
                          "inline-flex items-center rounded-full px-2 py-0.5 text-[11px] font-semibold",
                          STATUS_CHIP[issue.status] ?? "bg-zinc-100 text-zinc-600",
                        )}
                      >
                        {issue.status.replaceAll("_", " ")}
                      </span>
                    </SideField>

                    <SideField label="Priority">
                      <span className={PRIORITY_COLOR[issue.priority] ?? "text-zinc-600"}>
                        {issue.priority}
                      </span>
                    </SideField>

                    <SideField label="Type">
                      <span className="inline-flex items-center rounded-full bg-sky-100 px-2 py-0.5 text-[11px] font-semibold text-sky-700 dark:bg-sky-900/40 dark:text-sky-300">
                        {issue.issue_type}
                      </span>
                    </SideField>

                    <SideField label="Assignee">
                      {issue.assignee_name ?? <span className="text-zinc-400">Unassigned</span>}
                    </SideField>

                    <SideField label="Reporter">{issue.reporter_name ?? "—"}</SideField>

                    {issue.due_date && (
                      <SideField label="Due date">
                        <span className="text-orange-600 dark:text-orange-400">
                          {formatWhen(issue.due_date)}
                        </span>
                      </SideField>
                    )}

                    {issue.parent_id && (
                      <SideField label="Parent issue">
                        <button
                          type="button"
                          className="font-mono text-sky-600 hover:underline dark:text-sky-400"
                        >
                          {issue.parent_id}
                        </button>
                      </SideField>
                    )}

                    <SideField label="Created">
                      <span className="text-zinc-500 dark:text-zinc-400">
                        {formatWhen(issue.created_at)}
                      </span>
                    </SideField>
                  </div>
                </div>
              </aside>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
