import clsx from "clsx";
import { type FormEvent, useEffect, useId, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { getIssue, listIssues, patchIssue } from "../api/issue";
import { getProjectMembers } from "../api/project";
import { Button } from "../components/Button";
import { FormError } from "../components/FormError";
import { IconCalendar, IconParentIssue } from "../components/icons/IssueMetaIcons";
import { PageHeader } from "../components/ui/PageHeader";
import { PageWrapper } from "../components/ui/PageWrapper";
import { useAuth } from "../hooks/useAuth";
import { getApiErrorMessage } from "../lib/api";
import { datetimeLocalToDueISO, dueIsoToDatetimeLocalValue } from "../lib/issueDueDate";
import { ISSUE_PRIORITIES, ISSUE_STATUSES, ISSUE_TYPES } from "../lib/issueFieldOptions";
import type { IssueDetail as IssueDetailModel, UpdateIssueRequest } from "../types/issue";
import type { ProjectMember } from "../types/project";

function formatWhen(iso: string | null): string {
  if (iso === null || iso === "") {
    return "—";
  }
  const t = Date.parse(iso);
  if (Number.isNaN(t)) {
    return iso;
  }
  return new Date(t).toLocaleString(undefined, {
    dateStyle: "medium",
    timeStyle: "short",
  });
}

type IssueDraft = {
  status: string;
  issue_type: string;
  priority: string;
  description: string;
  assigneeUserId: string;
  parentId: string;
  dueLocal: string;
};

function draftFromIssue(issue: IssueDetailModel): IssueDraft {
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
  issue: IssueDetailModel,
  d: IssueDraft,
  members: ProjectMember[],
): UpdateIssueRequest {
  const patch: UpdateIssueRequest = {};
  if (d.status !== issue.status) {
    patch.status = d.status;
  }
  if (d.issue_type !== issue.issue_type) {
    patch.issue_type = d.issue_type;
  }
  if (d.priority !== issue.priority) {
    patch.priority = d.priority;
  }
  const descTrim = d.description.trim();
  const prevDesc = issue.description ?? "";
  if (descTrim !== prevDesc) {
    patch.description = descTrim === "" ? null : descTrim;
  }

  const prevAssignee = issue.assignee_id ?? "";
  if (d.assigneeUserId !== prevAssignee) {
    if (d.assigneeUserId === "") {
      patch.assignee_id = null;
      patch.assignee_name = null;
    } else {
      const m = members.find((x) => x.user_id === d.assigneeUserId);
      patch.assignee_id = d.assigneeUserId;
      patch.assignee_name = m?.username ?? issue.assignee_name ?? "";
    }
  }

  const prevParent = issue.parent_id ?? "";
  if (d.parentId !== prevParent) {
    patch.parent_id = d.parentId === "" ? null : d.parentId;
  }

  const prevDueLocal = dueIsoToDatetimeLocalValue(issue.due_date);
  if (d.dueLocal.trim() !== prevDueLocal) {
    patch.due_date = datetimeLocalToDueISO(d.dueLocal);
  }

  return patch;
}

export function IssueDetail() {
  const { user } = useAuth();
  const { projectId, issueId } = useParams<{ projectId: string; issueId: string }>();
  const decodedProject = projectId ? decodeURIComponent(projectId) : "";
  const decodedIssue = issueId ? decodeURIComponent(issueId) : "";

  const [issue, setIssue] = useState<IssueDetailModel | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [isEditing, setIsEditing] = useState(false);
  const [draft, setDraft] = useState<IssueDraft | null>(null);
  const [members, setMembers] = useState<ProjectMember[]>([]);
  const [siblingIssues, setSiblingIssues] = useState<IssueDetailModel[]>([]);
  const [optionsLoading, setOptionsLoading] = useState(false);
  const [patching, setPatching] = useState(false);
  const [actionError, setActionError] = useState<string | null>(null);

  const statusId = useId();
  const typeId = useId();
  const priorityId = useId();
  const assigneeId = useId();
  const parentId = useId();
  const dueId = useId();
  const descEditId = useId();

  useEffect(() => {
    if (decodedProject === "" || decodedIssue === "") {
      setLoading(false);
      setIssue(null);
      setError("Invalid issue link.");
      return;
    }

    let cancelled = false;
    setLoading(true);
    setError(null);

    void (async () => {
      try {
        const data = await getIssue(decodedProject, decodedIssue);
        if (!cancelled) {
          setIssue(data);
        }
      } catch (e) {
        if (!cancelled) {
          setIssue(null);
          setError(getApiErrorMessage(e));
        }
      } finally {
        if (!cancelled) {
          setLoading(false);
        }
      }
    })();

    return () => {
      cancelled = true;
    };
  }, [decodedProject, decodedIssue]);

  useEffect(() => {
    if (decodedProject === "" && decodedIssue === "") {
      return;
    }
    setIsEditing(false);
    setDraft(null);
    setMembers([]);
    setSiblingIssues([]);
    setActionError(null);
  }, [decodedProject, decodedIssue]);

  async function applyUpdate(body: UpdateIssueRequest) {
    if (decodedProject === "" || decodedIssue === "") {
      return;
    }
    setActionError(null);
    setPatching(true);
    try {
      await patchIssue(decodedProject, decodedIssue, body);
      const fresh = await getIssue(decodedProject, decodedIssue);
      setIssue(fresh);
    } catch (e) {
      setActionError(getApiErrorMessage(e));
    } finally {
      setPatching(false);
    }
  }

  async function startEdit() {
    if (issue === null || decodedProject === "") {
      return;
    }
    setActionError(null);
    setOptionsLoading(true);
    try {
      const [m, issues] = await Promise.all([
        getProjectMembers(decodedProject),
        listIssues(decodedProject),
      ]);
      setMembers(m);
      setSiblingIssues(issues.filter((i) => i.issue_id !== issue.issue_id));
      setDraft(draftFromIssue(issue));
      setIsEditing(true);
    } catch (e) {
      setActionError(getApiErrorMessage(e));
    } finally {
      setOptionsLoading(false);
    }
  }

  function cancelEdit() {
    setIsEditing(false);
    setDraft(null);
    setActionError(null);
  }

  async function handleSave(e: FormEvent) {
    e.preventDefault();
    if (issue === null || draft === null) {
      return;
    }
    const patch = buildPatch(issue, draft, members);
    if (Object.keys(patch).length === 0) {
      setActionError("No changes to save.");
      return;
    }
    await applyUpdate(patch);
    setIsEditing(false);
    setDraft(null);
  }

  const projectHref =
    decodedProject !== "" ? `/projects/${encodeURIComponent(decodedProject)}` : "/projects";

  const canEdit = user !== null && issue !== null && !patching && !optionsLoading;

  const parentHref =
    issue?.parent_id !== null &&
    issue?.parent_id !== undefined &&
    issue.parent_id !== "" &&
    decodedProject !== ""
      ? `/projects/${encodeURIComponent(decodedProject)}/issues/${encodeURIComponent(issue.parent_id)}`
      : null;

  const memberOptions: ProjectMember[] = (() => {
    if (issue === null) {
      return members;
    }
    const aid = issue.assignee_id;
    const an = issue.assignee_name;
    if (
      aid !== null &&
      aid !== undefined &&
      aid !== "" &&
      !members.some((m) => m.user_id === aid)
    ) {
      return [
        ...members,
        { user_id: aid, username: an?.trim() || "Member", user_email: "", role: "" },
      ];
    }
    return members;
  })();

  return (
    <PageWrapper>
      <div className="space-y-6">
        <div className="flex flex-wrap items-center gap-3">
          <Link
            to="/"
            className="text-sm font-medium text-primary underline-offset-4 hover:underline"
          >
            Back to home
          </Link>
          <span className="text-muted-foreground" aria-hidden>
            ·
          </span>
          <Link
            to="/dashboard"
            className="text-sm font-medium text-primary underline-offset-4 hover:underline"
          >
            Dashboard
          </Link>
          <span className="text-muted-foreground" aria-hidden>
            ·
          </span>
          <Link
            to="/my-issues"
            className="text-sm font-medium text-primary underline-offset-4 hover:underline"
          >
            My issues
          </Link>
          <span className="text-muted-foreground" aria-hidden>
            ·
          </span>
          <Link
            to={projectHref}
            className="text-sm font-medium text-primary underline-offset-4 hover:underline"
          >
            Back to project
          </Link>
        </div>

        {issue ? (
          <PageHeader
            title={issue.title}
            description={issue.issue_id}
            actions={
              user !== null ? (
                <div className="flex flex-wrap gap-2">
                  {!isEditing ? (
                    <Button
                      type="button"
                      variant="secondary"
                      disabled={optionsLoading}
                      onClick={startEdit}
                    >
                      {optionsLoading ? "Loading…" : "Edit"}
                    </Button>
                  ) : null}
                </div>
              ) : null
            }
          />
        ) : (
          <PageHeader title="Issue" description={decodedIssue || undefined} />
        )}

        <div className="rounded-xl border border-border bg-card p-6 text-card-foreground shadow-sm">
          <FormError message={error} />

          {loading ? (
            <div className="flex items-center gap-3 text-muted-foreground" role="status">
              <span
                className="size-5 shrink-0 animate-spin rounded-full border-2 border-primary border-t-transparent"
                aria-hidden
              />
              Loading issue…
            </div>
          ) : issue ? (
            <div className="space-y-6 text-sm">
              {isEditing && draft !== null ? (
                <form className="space-y-4 border-b border-border pb-6" onSubmit={handleSave}>
                  <FormError message={actionError} />
                  <div className="grid gap-4 sm:grid-cols-2">
                    <div className="space-y-2">
                      <label htmlFor={statusId} className="text-sm font-medium text-foreground">
                        Status
                      </label>
                      <select
                        id={statusId}
                        value={draft.status}
                        onChange={(ev) =>
                          setDraft((d) => (d ? { ...d, status: ev.target.value } : d))
                        }
                        className={clsx(
                          "w-full rounded-lg border border-border bg-card px-3 py-2.5 text-foreground shadow-sm outline-none transition",
                          "focus-visible:border-primary focus-visible:ring-2 focus-visible:ring-ring/25",
                        )}
                      >
                        {ISSUE_STATUSES.map((s) => (
                          <option key={s} value={s}>
                            {s.replaceAll("_", " ")}
                          </option>
                        ))}
                      </select>
                    </div>
                    <div className="space-y-2">
                      <label htmlFor={typeId} className="text-sm font-medium text-foreground">
                        Type
                      </label>
                      <select
                        id={typeId}
                        value={draft.issue_type}
                        onChange={(ev) =>
                          setDraft((d) => (d ? { ...d, issue_type: ev.target.value } : d))
                        }
                        className={clsx(
                          "w-full rounded-lg border border-border bg-card px-3 py-2.5 text-foreground shadow-sm outline-none transition",
                          "focus-visible:border-primary focus-visible:ring-2 focus-visible:ring-ring/25",
                        )}
                      >
                        {ISSUE_TYPES.map((t) => (
                          <option key={t} value={t}>
                            {t.replaceAll("_", " ")}
                          </option>
                        ))}
                      </select>
                    </div>
                    <div className="space-y-2">
                      <label htmlFor={priorityId} className="text-sm font-medium text-foreground">
                        Priority
                      </label>
                      <select
                        id={priorityId}
                        value={draft.priority}
                        onChange={(ev) =>
                          setDraft((d) => (d ? { ...d, priority: ev.target.value } : d))
                        }
                        className={clsx(
                          "w-full rounded-lg border border-border bg-card px-3 py-2.5 text-foreground shadow-sm outline-none transition",
                          "focus-visible:border-primary focus-visible:ring-2 focus-visible:ring-ring/25",
                        )}
                      >
                        {ISSUE_PRIORITIES.map((p) => (
                          <option key={p} value={p}>
                            {p}
                          </option>
                        ))}
                      </select>
                    </div>
                    <div className="space-y-2">
                      <label htmlFor={assigneeId} className="text-sm font-medium text-foreground">
                        Assignee
                      </label>
                      <select
                        id={assigneeId}
                        value={draft.assigneeUserId}
                        onChange={(ev) =>
                          setDraft((d) => (d ? { ...d, assigneeUserId: ev.target.value } : d))
                        }
                        className={clsx(
                          "w-full rounded-lg border border-border bg-card px-3 py-2.5 text-foreground shadow-sm outline-none transition",
                          "focus-visible:border-primary focus-visible:ring-2 focus-visible:ring-ring/25",
                        )}
                      >
                        <option value="">Unassigned</option>
                        {memberOptions.map((m) => (
                          <option key={m.user_id} value={m.user_id}>
                            {m.username}
                          </option>
                        ))}
                      </select>
                    </div>
                    <div className="space-y-2 sm:col-span-2">
                      <label
                        htmlFor={parentId}
                        className="flex items-center gap-2 font-medium text-foreground"
                      >
                        <IconParentIssue />
                        Parent issue
                      </label>
                      <select
                        id={parentId}
                        value={draft.parentId}
                        onChange={(ev) =>
                          setDraft((d) => (d ? { ...d, parentId: ev.target.value } : d))
                        }
                        className={clsx(
                          "w-full rounded-lg border border-border bg-card px-3 py-2.5 text-foreground shadow-sm outline-none transition",
                          "focus-visible:border-primary focus-visible:ring-2 focus-visible:ring-ring/25",
                        )}
                      >
                        <option value="">None</option>
                        {[...siblingIssues]
                          .sort((a, b) => a.issue_id.localeCompare(b.issue_id))
                          .map((row) => (
                            <option key={row.issue_id} value={row.issue_id}>
                              {row.issue_id} — {row.title}
                            </option>
                          ))}
                      </select>
                    </div>
                    <div className="space-y-2 sm:col-span-2">
                      <label
                        htmlFor={dueId}
                        className="flex items-center gap-2 font-medium text-foreground"
                      >
                        <IconCalendar />
                        Due date
                      </label>
                      <input
                        id={dueId}
                        type="datetime-local"
                        value={draft.dueLocal}
                        onChange={(ev) =>
                          setDraft((d) => (d ? { ...d, dueLocal: ev.target.value } : d))
                        }
                        className={clsx(
                          "w-full rounded-lg border border-border bg-card px-3 py-2.5 text-foreground shadow-sm outline-none transition",
                          "focus-visible:border-primary focus-visible:ring-2 focus-visible:ring-ring/25",
                        )}
                      />
                    </div>
                  </div>
                  <div className="space-y-2">
                    <label htmlFor={descEditId} className="text-sm font-medium text-foreground">
                      Description
                    </label>
                    <textarea
                      id={descEditId}
                      rows={4}
                      value={draft.description}
                      onChange={(ev) =>
                        setDraft((d) => (d ? { ...d, description: ev.target.value } : d))
                      }
                      className={clsx(
                        "w-full resize-y rounded-lg border border-border bg-card px-3 py-2.5 text-foreground shadow-sm outline-none transition",
                        "focus-visible:border-primary focus-visible:ring-2 focus-visible:ring-ring/25",
                      )}
                    />
                  </div>
                  <div className="flex flex-wrap justify-end gap-2 pt-2">
                    <Button
                      type="button"
                      variant="secondary"
                      disabled={patching}
                      onClick={cancelEdit}
                    >
                      Cancel
                    </Button>
                    <Button type="submit" loading={patching} disabled={!canEdit}>
                      Save changes
                    </Button>
                  </div>
                </form>
              ) : (
                <>
                  <dl className="grid gap-4 sm:grid-cols-2">
                    <div className="rounded-lg border border-border bg-muted/20 p-4">
                      <dt className="text-xs font-medium uppercase tracking-wide text-muted-foreground">
                        Status
                      </dt>
                      <dd className="mt-1 font-semibold text-foreground">{issue.status}</dd>
                    </div>
                    <div className="rounded-lg border border-border bg-muted/20 p-4">
                      <dt className="text-xs font-medium uppercase tracking-wide text-muted-foreground">
                        Type
                      </dt>
                      <dd className="mt-1 font-semibold text-foreground">{issue.issue_type}</dd>
                    </div>
                    <div className="rounded-lg border border-border bg-muted/20 p-4">
                      <dt className="text-xs font-medium uppercase tracking-wide text-muted-foreground">
                        Priority
                      </dt>
                      <dd className="mt-1 font-semibold text-foreground">{issue.priority}</dd>
                    </div>
                    <div className="rounded-lg border border-border bg-muted/20 p-4">
                      <dt className="text-xs font-medium uppercase tracking-wide text-muted-foreground">
                        Reporter
                      </dt>
                      <dd className="mt-1 font-semibold text-foreground">
                        {issue.reporter_name ?? "—"}
                      </dd>
                    </div>
                    <div className="rounded-lg border border-border bg-muted/20 p-4 sm:col-span-2">
                      <dt className="text-xs font-medium uppercase tracking-wide text-muted-foreground">
                        Assignee
                      </dt>
                      <dd className="mt-1 font-semibold text-foreground">
                        {issue.assignee_name !== null &&
                        issue.assignee_name !== undefined &&
                        issue.assignee_name.trim() !== ""
                          ? issue.assignee_name
                          : issue.assignee_id !== null &&
                              issue.assignee_id !== undefined &&
                              issue.assignee_id !== ""
                            ? "Assigned"
                            : "Unassigned"}
                      </dd>
                    </div>
                    <div className="rounded-lg border border-border bg-muted/20 p-4 sm:col-span-2">
                      <dt className="flex items-center gap-2 text-xs font-medium uppercase tracking-wide text-muted-foreground">
                        <IconCalendar />
                        Due date
                      </dt>
                      <dd className="mt-1 font-semibold text-foreground">
                        {issue.due_date !== null &&
                        issue.due_date !== undefined &&
                        issue.due_date !== ""
                          ? formatWhen(issue.due_date)
                          : "—"}
                      </dd>
                    </div>
                    <div className="rounded-lg border border-border bg-muted/20 p-4 sm:col-span-2">
                      <dt className="flex items-center gap-2 text-xs font-medium uppercase tracking-wide text-muted-foreground">
                        <IconParentIssue />
                        Parent issue
                      </dt>
                      <dd className="mt-1 font-semibold text-foreground">
                        {parentHref !== null ? (
                          <Link
                            to={parentHref}
                            className="text-primary underline-offset-4 hover:underline"
                          >
                            {issue.parent_id}
                          </Link>
                        ) : (
                          "—"
                        )}
                      </dd>
                    </div>
                    <div className="rounded-lg border border-border bg-muted/20 p-4 sm:col-span-2">
                      <dt className="text-xs font-medium uppercase tracking-wide text-muted-foreground">
                        Created
                      </dt>
                      <dd className="mt-1 font-semibold text-foreground">
                        {formatWhen(issue.created_at)}
                      </dd>
                    </div>
                  </dl>

                  {user === null ? (
                    <p className="text-sm text-muted-foreground">Sign in to edit this issue.</p>
                  ) : null}
                </>
              )}

              {!isEditing && issue.description ? (
                <div>
                  <h2 className="text-xs font-medium uppercase tracking-wide text-muted-foreground">
                    Description
                  </h2>
                  <p className="mt-2 whitespace-pre-wrap text-foreground">{issue.description}</p>
                </div>
              ) : null}

              <div>
                <h2 className="text-xs font-medium uppercase tracking-wide text-muted-foreground">
                  Comments ({issue.comments.length})
                </h2>
                {issue.comments.length === 0 ? (
                  <p className="mt-2 text-muted-foreground">No comments yet.</p>
                ) : (
                  <ul className="mt-3 space-y-3">
                    {issue.comments.map((c) => (
                      <li
                        key={c.id}
                        className="rounded-lg border border-border bg-muted/10 p-3 text-foreground"
                      >
                        <p className="text-xs text-muted-foreground">{formatWhen(c.created_at)}</p>
                        <p className="mt-1 whitespace-pre-wrap">{c.body}</p>
                      </li>
                    ))}
                  </ul>
                )}
              </div>
            </div>
          ) : null}
        </div>
      </div>
    </PageWrapper>
  );
}
