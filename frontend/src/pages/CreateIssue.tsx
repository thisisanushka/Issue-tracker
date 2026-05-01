import clsx from "clsx";
import { type FormEvent, useEffect, useId, useState } from "react";
import { Link, useNavigate, useParams, useSearchParams } from "react-router-dom";
import { createIssue, listIssues } from "../api/issue";
import { getProjectMembers } from "../api/project";
import { Button } from "../components/Button";
import { FormError } from "../components/FormError";
import { IconCalendar } from "../components/icons/IssueMetaIcons";
import { PageHeader } from "../components/ui/PageHeader";
import { PageWrapper } from "../components/ui/PageWrapper";
import { useAuth } from "../hooks/useAuth";
import { useProjects } from "../hooks/useProjects";
import { getApiErrorMessage } from "../lib/api";
import { getAppName } from "../lib/env";
import { datetimeLocalToDueISO } from "../lib/issueDueDate";
import { ISSUE_PRIORITIES, ISSUE_TYPES } from "../lib/issueFieldOptions";
import type { IssueDetail } from "../types/issue";
import type { ProjectMember } from "../types/project";

/**
 * Create a new issue. Project defaults from (in order): route param, `?project=`,
 * workspace current project, then first project in the list.
 */
export function CreateIssue() {
  const navigate = useNavigate();
  const { projectId: routeProjectId } = useParams<{ projectId: string }>();
  const [searchParams] = useSearchParams();
  const queryProject = searchParams.get("project");

  const decodedRouteProject = routeProjectId ? decodeURIComponent(routeProjectId) : "";
  const { user } = useAuth();
  const {
    projectsList,
    ensureProjectListLoaded,
    currentProjectId,
    clearError,
    error: storeError,
  } = useProjects();

  const [title, setTitle] = useState("");
  const [description, setDescription] = useState("");
  const [issueType, setIssueType] = useState<string>("TASK");
  const [priority, setPriority] = useState<string>("LOW");
  const [selectedProjectId, setSelectedProjectId] = useState("");
  const [assigneeUserId, setAssigneeUserId] = useState("");
  const [parentIssueId, setParentIssueId] = useState("");
  const [dueLocal, setDueLocal] = useState("");
  const [members, setMembers] = useState<ProjectMember[]>([]);
  const [projectIssues, setProjectIssues] = useState<IssueDetail[]>([]);
  const [optionsLoading, setOptionsLoading] = useState(false);
  const [listLoading, setListLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [submitError, setSubmitError] = useState<string | null>(null);
  const [titleError, setTitleError] = useState<string | null>(null);

  const titleId = useId();
  const projectFieldId = useId();
  const typeId = useId();
  const priorityId = useId();
  const assigneeId = useId();
  const parentId = useId();
  const descId = useId();
  const dueId = useId();
  const titleErrId = `${titleId}-error`;

  useEffect(() => {
    void (async () => {
      setListLoading(true);
      try {
        await ensureProjectListLoaded();
      } finally {
        setListLoading(false);
      }
    })();
  }, [ensureProjectListLoaded]);

  useEffect(() => {
    if (projectsList.length === 0) {
      return;
    }
    const allowed = new Set(projectsList.map((p) => p.project_id));
    setSelectedProjectId((prev) => {
      if (prev !== "" && allowed.has(prev)) {
        return prev;
      }
      const fromRoute = decodedRouteProject !== "" && allowed.has(decodedRouteProject);
      const fromQuery = queryProject !== null && queryProject !== "" && allowed.has(queryProject);
      const fromStore =
        currentProjectId !== null && currentProjectId !== "" && allowed.has(currentProjectId);
      const pick =
        (fromRoute ? decodedRouteProject : "") ||
        (fromQuery ? queryProject : "") ||
        (fromStore ? currentProjectId : "") ||
        projectsList[0].project_id;
      return pick;
    });
  }, [projectsList, decodedRouteProject, queryProject, currentProjectId]);

  useEffect(() => {
    if (selectedProjectId === "") {
      setMembers([]);
      setProjectIssues([]);
      return;
    }

    let cancelled = false;
    setOptionsLoading(true);
    setSubmitError(null);

    void (async () => {
      try {
        const [m, issues] = await Promise.all([
          getProjectMembers(selectedProjectId),
          listIssues(selectedProjectId),
        ]);
        if (!cancelled) {
          setMembers(m);
          setProjectIssues(issues);
        }
      } catch (e) {
        if (!cancelled) {
          setMembers([]);
          setProjectIssues([]);
          setSubmitError(getApiErrorMessage(e));
        }
      } finally {
        if (!cancelled) {
          setOptionsLoading(false);
        }
      }
    })();

    return () => {
      cancelled = true;
    };
  }, [selectedProjectId]);

  useEffect(() => {
    if (selectedProjectId === "") {
      return;
    }
    setAssigneeUserId("");
    setParentIssueId("");
    setDueLocal("");
  }, [selectedProjectId]);

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();
    clearError();
    setSubmitError(null);
    setTitleError(null);

    if (user === null) {
      setSubmitError("You must be signed in to create an issue.");
      return;
    }

    const trimmedTitle = title.trim();
    if (trimmedTitle === "") {
      setTitleError("Title is required.");
      return;
    }

    if (selectedProjectId === "" || !projectsList.some((p) => p.project_id === selectedProjectId)) {
      setSubmitError("Choose a project.");
      return;
    }

    const member = members.find((x) => x.user_id === assigneeUserId);
    const dueIso = datetimeLocalToDueISO(dueLocal);

    setSubmitting(true);
    try {
      const created = await createIssue(selectedProjectId, {
        title: trimmedTitle,
        description: description.trim() === "" ? null : description.trim(),
        issue_type: issueType,
        priority: priority === "LOW" ? null : priority,
        reporter_id: user.id,
        reporter_name: user.username,
        assignee_id: assigneeUserId !== "" && member !== undefined ? assigneeUserId : null,
        assignee_name: assigneeUserId !== "" && member !== undefined ? member.username : null,
        parent_id: parentIssueId.trim() === "" ? null : parentIssueId.trim(),
        due_date: dueIso,
      });
      navigate(
        `/projects/${encodeURIComponent(selectedProjectId)}/issues/${encodeURIComponent(created.issue_id)}`,
        { replace: true },
      );
    } catch (err) {
      setSubmitError(getApiErrorMessage(err));
    } finally {
      setSubmitting(false);
    }
  }

  const combinedError = submitError ?? storeError;
  const titleTrimmed = title.trim();
  const canSubmit =
    titleTrimmed.length > 0 &&
    selectedProjectId !== "" &&
    user !== null &&
    !submitting &&
    !listLoading &&
    projectsList.length > 0;

  const parentOptions = [...projectIssues].sort((a, b) => a.issue_id.localeCompare(b.issue_id));

  return (
    <PageWrapper className="flex min-h-[calc(100vh-4rem)] flex-col justify-center py-12">
      <div className="mx-auto w-full max-w-2xl space-y-6">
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
        </div>

        <div className="rounded-xl border border-border bg-card p-6 text-card-foreground shadow-sm sm:p-8">
          <PageHeader
            title="Create issue"
            description={`Add an issue to a project in ${getAppName()}.`}
            className="mb-8"
          />

          <FormError message={combinedError} />

          {listLoading ? (
            <div className="flex items-center gap-3 text-muted-foreground" role="status">
              <span
                className="size-5 shrink-0 animate-spin rounded-full border-2 border-primary border-t-transparent"
                aria-hidden
              />
              Loading projects…
            </div>
          ) : projectsList.length === 0 ? (
            <p className="text-sm text-muted-foreground">
              You do not have any projects yet.{" "}
              <Link to="/projects/create" className="font-medium text-primary hover:underline">
                Create a project
              </Link>{" "}
              first.
            </p>
          ) : (
            <form className="space-y-4" onSubmit={handleSubmit} noValidate>
              <div className="space-y-2">
                <label htmlFor={projectFieldId} className="text-sm font-medium text-foreground">
                  Project <span className="text-destructive">*</span>
                </label>
                <select
                  id={projectFieldId}
                  name="project_id"
                  value={selectedProjectId}
                  onChange={(ev) => {
                    setSelectedProjectId(ev.target.value);
                    setSubmitError(null);
                    clearError();
                  }}
                  className={clsx(
                    "w-full rounded-lg border border-border bg-card px-3 py-2.5 text-foreground shadow-sm outline-none transition",
                    "focus-visible:border-primary focus-visible:ring-2 focus-visible:ring-ring/25",
                  )}
                >
                  {projectsList.map((p) => (
                    <option key={p.project_id} value={p.project_id}>
                      {p.title} ({p.project_id})
                    </option>
                  ))}
                </select>
              </div>

              {optionsLoading ? (
                <p className="text-sm text-muted-foreground" role="status">
                  Loading assignees and parent issues…
                </p>
              ) : null}

              <div className="space-y-2">
                <label htmlFor={titleId} className="text-sm font-medium text-foreground">
                  Title <span className="text-destructive">*</span>
                </label>
                <input
                  id={titleId}
                  name="title"
                  type="text"
                  autoComplete="off"
                  aria-invalid={Boolean(titleError)}
                  aria-describedby={titleError ? titleErrId : undefined}
                  value={title}
                  onChange={(ev) => {
                    setTitle(ev.target.value);
                    if (titleError) {
                      setTitleError(null);
                    }
                    setSubmitError(null);
                    clearError();
                  }}
                  className={clsx(
                    "w-full rounded-lg border bg-card px-3 py-2.5 text-foreground shadow-sm outline-none transition",
                    "placeholder:text-muted-foreground",
                    "focus-visible:border-primary focus-visible:ring-2 focus-visible:ring-ring/25",
                    titleError
                      ? "border-destructive focus-visible:border-destructive focus-visible:ring-destructive/20"
                      : "border-border",
                  )}
                  placeholder="Short summary"
                />
                {titleError ? (
                  <p id={titleErrId} className="text-sm text-destructive" role="alert">
                    {titleError}
                  </p>
                ) : null}
              </div>

              <div className="space-y-2">
                <label htmlFor={descId} className="text-sm font-medium text-foreground">
                  Description <span className="font-normal text-muted-foreground">(optional)</span>
                </label>
                <textarea
                  id={descId}
                  name="description"
                  rows={4}
                  value={description}
                  onChange={(ev) => {
                    setDescription(ev.target.value);
                    setSubmitError(null);
                    clearError();
                  }}
                  className={clsx(
                    "w-full resize-y rounded-lg border border-border bg-card px-3 py-2.5 text-foreground shadow-sm outline-none transition",
                    "placeholder:text-muted-foreground",
                    "focus-visible:border-primary focus-visible:ring-2 focus-visible:ring-ring/25",
                  )}
                  placeholder="Steps, context, acceptance criteria…"
                />
              </div>

              <div className="grid gap-4 sm:grid-cols-2">
                <div className="space-y-2">
                  <label htmlFor={typeId} className="text-sm font-medium text-foreground">
                    Type
                  </label>
                  <select
                    id={typeId}
                    name="issue_type"
                    value={issueType}
                    onChange={(ev) => setIssueType(ev.target.value)}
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
                    name="priority"
                    value={priority}
                    onChange={(ev) => setPriority(ev.target.value)}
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
              </div>

              <div className="space-y-2">
                <label htmlFor={assigneeId} className="text-sm font-medium text-foreground">
                  Assignee <span className="font-normal text-muted-foreground">(optional)</span>
                </label>
                <select
                  id={assigneeId}
                  name="assignee"
                  value={assigneeUserId}
                  onChange={(ev) => setAssigneeUserId(ev.target.value)}
                  disabled={optionsLoading}
                  className={clsx(
                    "w-full rounded-lg border border-border bg-card px-3 py-2.5 text-foreground shadow-sm outline-none transition",
                    "focus-visible:border-primary focus-visible:ring-2 focus-visible:ring-ring/25",
                  )}
                >
                  <option value="">Unassigned</option>
                  {members.map((m) => (
                    <option key={m.user_id} value={m.user_id}>
                      {m.username}
                    </option>
                  ))}
                </select>
              </div>

              <div className="space-y-2">
                <label htmlFor={parentId} className="text-sm font-medium text-foreground">
                  Parent issue <span className="font-normal text-muted-foreground">(optional)</span>
                </label>
                <select
                  id={parentId}
                  name="parent_id"
                  value={parentIssueId}
                  onChange={(ev) => setParentIssueId(ev.target.value)}
                  disabled={optionsLoading}
                  className={clsx(
                    "w-full rounded-lg border border-border bg-card px-3 py-2.5 text-foreground shadow-sm outline-none transition",
                    "focus-visible:border-primary focus-visible:ring-2 focus-visible:ring-ring/25",
                  )}
                >
                  <option value="">None</option>
                  {parentOptions.map((row) => (
                    <option key={row.issue_id} value={row.issue_id}>
                      {row.issue_id} — {row.title}
                    </option>
                  ))}
                </select>
              </div>

              <div className="space-y-2">
                <label
                  htmlFor={dueId}
                  className="flex items-center gap-2 text-sm font-medium text-foreground"
                >
                  <IconCalendar />
                  Due date <span className="font-normal text-muted-foreground">(optional)</span>
                </label>
                <input
                  id={dueId}
                  name="due_date"
                  type="datetime-local"
                  value={dueLocal}
                  onChange={(ev) => setDueLocal(ev.target.value)}
                  className={clsx(
                    "w-full rounded-lg border border-border bg-card px-3 py-2.5 text-foreground shadow-sm outline-none transition",
                    "focus-visible:border-primary focus-visible:ring-2 focus-visible:ring-ring/25",
                  )}
                />
              </div>

              <div className="flex justify-end pt-2">
                <Button type="submit" loading={submitting} disabled={!canSubmit}>
                  Create issue
                </Button>
              </div>
            </form>
          )}
        </div>

        <p className="text-center text-sm text-muted-foreground">
          <Link to="/projects" className="font-medium text-primary hover:underline">
            All projects
          </Link>
        </p>
      </div>
    </PageWrapper>
  );
}
