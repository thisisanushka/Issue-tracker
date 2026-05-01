import { useEffect, useRef, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { listIssues } from "../api/issue";
import { FormError } from "../components/FormError";
import { PageHeader } from "../components/ui/PageHeader";
import { PageWrapper } from "../components/ui/PageWrapper";
import { useProjects } from "../hooks/useProjects";
import { getApiErrorMessage } from "../lib/api";
import { useProjectStore } from "../store/projectStore";
import type { IssueDetail } from "../types/issue";

function formatCreatedAt(iso: string): string {
  const t = Date.parse(iso);
  if (Number.isNaN(t)) {
    return iso;
  }
  return new Date(t).toLocaleString(undefined, {
    dateStyle: "medium",
    timeStyle: "short",
  });
}

export function ProjectDetail() {
  const { projectId } = useParams<{ projectId: string }>();
  const decodedId = projectId ? decodeURIComponent(projectId) : "";

  const {
    currentProject: row,
    loading,
    error,
    listHydrated,
    fetchProjects,
    setCurrentProject,
  } = useProjects();

  const refetchScheduled = useRef(false);

  const [issues, setIssues] = useState<IssueDetail[]>([]);
  const [issuesLoading, setIssuesLoading] = useState(false);
  const [issuesError, setIssuesError] = useState<string | null>(null);

  useEffect(() => {
    refetchScheduled.current = false;
    if (decodedId === "") {
      setCurrentProject(null);
      return;
    }
    setCurrentProject(decodedId);
    return () => setCurrentProject(null);
  }, [decodedId, setCurrentProject]);

  useEffect(() => {
    if (decodedId === "") {
      return;
    }
    if (useProjectStore.getState().projects[decodedId]) {
      return;
    }
    if (refetchScheduled.current) {
      return;
    }
    refetchScheduled.current = true;
    void fetchProjects().catch(() => {
      /* store holds error */
    });
  }, [decodedId, fetchProjects]);

  useEffect(() => {
    if (row === null || decodedId === "") {
      setIssues([]);
      setIssuesError(null);
      setIssuesLoading(false);
      return;
    }

    let cancelled = false;
    setIssuesLoading(true);
    setIssuesError(null);

    void (async () => {
      try {
        const list = await listIssues(decodedId);
        if (!cancelled) {
          setIssues(list);
        }
      } catch (e) {
        if (!cancelled) {
          setIssues([]);
          setIssuesError(getApiErrorMessage(e));
        }
      } finally {
        if (!cancelled) {
          setIssuesLoading(false);
        }
      }
    })();

    return () => {
      cancelled = true;
    };
  }, [row, decodedId]);

  const showLoading = loading && row === null;
  const showMissing =
    !showLoading && row === null && listHydrated && refetchScheduled.current && error === null;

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
            to="/projects"
            className="text-sm font-medium text-primary underline-offset-4 hover:underline"
          >
            All projects
          </Link>
        </div>

        {row ? (
          <PageHeader
            title={row.title}
            description={row.project_id}
            actions={
              <Link
                to={`/projects/${encodeURIComponent(row.project_id)}/issues/create`}
                className="rounded-lg border border-border bg-primary px-4 py-2 text-sm font-semibold text-primary-foreground shadow-sm hover:brightness-110"
              >
                Create issue
              </Link>
            }
          />
        ) : (
          <PageHeader title="Project" description={decodedId || undefined} />
        )}

        <div className="rounded-xl border border-border bg-card p-6 text-card-foreground shadow-sm">
          <FormError message={error} />

          {showLoading ? (
            <div className="flex items-center gap-3 text-muted-foreground" role="status">
              <span
                className="size-5 shrink-0 animate-spin rounded-full border-2 border-primary border-t-transparent"
                aria-hidden
              />
              Loading project…
            </div>
          ) : row ? (
            <>
              <dl className="grid gap-6 text-sm sm:grid-cols-2">
                <div className="rounded-lg border border-border bg-muted/20 p-4">
                  <dt className="text-xs font-medium uppercase tracking-wide text-muted-foreground">
                    Owner
                  </dt>
                  <dd className="mt-1 text-base font-semibold text-foreground">
                    {row.owner_username}
                  </dd>
                </div>
                <div className="rounded-lg border border-border bg-muted/20 p-4">
                  <dt className="text-xs font-medium uppercase tracking-wide text-muted-foreground">
                    Total issues
                  </dt>
                  <dd className="mt-1 text-base font-semibold text-foreground">
                    {row.total_issues}
                  </dd>
                </div>
                <div className="rounded-lg border border-border bg-muted/20 p-4 sm:col-span-2">
                  <dt className="text-xs font-medium uppercase tracking-wide text-muted-foreground">
                    Created
                  </dt>
                  <dd className="mt-1 text-base font-semibold text-foreground">
                    {formatCreatedAt(row.created_at)}
                  </dd>
                </div>
              </dl>

              <div className="mt-8 border-t border-border pt-6">
                <h2 className="text-sm font-semibold text-foreground">Issues in this project</h2>
                <FormError message={issuesError} />
                {issuesLoading ? (
                  <div className="mt-4 flex items-center gap-3 text-muted-foreground" role="status">
                    <span
                      className="size-5 shrink-0 animate-spin rounded-full border-2 border-primary border-t-transparent"
                      aria-hidden
                    />
                    Loading issues…
                  </div>
                ) : issues.length === 0 ? (
                  <p className="mt-3 text-sm text-muted-foreground">
                    No issues yet.{" "}
                    <Link
                      to={`/projects/${encodeURIComponent(row.project_id)}/issues/create`}
                      className="font-medium text-primary hover:underline"
                    >
                      Create the first issue
                    </Link>
                    .
                  </p>
                ) : (
                  <ul className="mt-4 divide-y divide-border rounded-lg border border-border">
                    {issues.map((issue) => (
                      <li key={issue.issue_id}>
                        <Link
                          to={`/projects/${encodeURIComponent(row.project_id)}/issues/${encodeURIComponent(issue.issue_id)}`}
                          className="flex flex-col gap-1 px-4 py-3 text-sm transition hover:bg-muted/40"
                        >
                          <span className="font-medium text-foreground">{issue.title}</span>
                          <span className="text-xs text-muted-foreground">
                            {issue.issue_id} · {issue.status} · {issue.issue_type}
                          </span>
                        </Link>
                      </li>
                    ))}
                  </ul>
                )}
              </div>
            </>
          ) : showMissing ? (
            <p className="text-sm text-muted-foreground">
              This project is not in your list, or it does not exist.{" "}
              <Link to="/projects" className="font-medium text-primary hover:underline">
                Back to projects
              </Link>
            </p>
          ) : decodedId === "" ? (
            <p className="text-sm text-muted-foreground">Invalid project link.</p>
          ) : null}

          <nav className="mt-8 flex flex-wrap gap-x-4 gap-y-2 border-t border-border pt-6 text-sm">
            <Link to="/projects" className="font-medium text-primary hover:underline">
              All projects
            </Link>
            <Link to="/projects/create" className="font-medium text-primary hover:underline">
              Create project
            </Link>
            <Link to="/dashboard" className="font-medium text-primary hover:underline">
              Dashboard
            </Link>
          </nav>
        </div>
      </div>
    </PageWrapper>
  );
}
