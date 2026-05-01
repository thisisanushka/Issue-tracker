import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { listIssues } from "../api/issue";
import { FormError } from "../components/FormError";
import { PageHeader } from "../components/ui/PageHeader";
import { PageWrapper } from "../components/ui/PageWrapper";
import { useAuth } from "../hooks/useAuth";
import { useProjects } from "../hooks/useProjects";
import { getApiErrorMessage } from "../lib/api";
import { useProjectStore } from "../store/projectStore";
import type { IssueDetail } from "../types/issue";
import { sortProjectsByCreatedDesc } from "../utils/projectList";

type Row = IssueDetail & { projectTitle: string };

export function MyIssues() {
  const { user } = useAuth();
  const { ensureProjectListLoaded } = useProjects();
  const [rows, setRows] = useState<Row[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (user === null) {
      setRows([]);
      setLoading(false);
      return;
    }

    let cancelled = false;
    setLoading(true);
    setError(null);

    void (async () => {
      try {
        await ensureProjectListLoaded();
        const projects = sortProjectsByCreatedDesc(
          Object.values(useProjectStore.getState().projects),
        );
        const pairs = await Promise.all(
          projects.map(async (p) => {
            const issues = await listIssues(p.project_id);
            return issues
              .filter((i) => i.assignee_id === user.id)
              .map((i) => ({ ...i, projectTitle: p.title }));
          }),
        );
        const flat = pairs.flat().sort((a, b) => {
          const ta = a.updated_at ?? a.created_at ?? "";
          const tb = b.updated_at ?? b.created_at ?? "";
          return tb.localeCompare(ta);
        });
        if (!cancelled) {
          setRows(flat);
        }
      } catch (e) {
        if (!cancelled) {
          setError(getApiErrorMessage(e));
          setRows([]);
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
  }, [user, ensureProjectListLoaded]);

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
            to="/projects"
            className="text-sm font-medium text-primary underline-offset-4 hover:underline"
          >
            All projects
          </Link>
        </div>

        <PageHeader title="My issues" description="Issues assigned to you across your projects." />

        <div className="rounded-xl border border-border bg-card p-6 text-card-foreground shadow-sm">
          <FormError message={error} />

          {user === null ? (
            <p className="text-sm text-muted-foreground">Sign in to see your assigned issues.</p>
          ) : loading ? (
            <div className="flex items-center gap-3 text-muted-foreground" role="status">
              <span
                className="size-5 shrink-0 animate-spin rounded-full border-2 border-primary border-t-transparent"
                aria-hidden
              />
              Loading…
            </div>
          ) : rows.length === 0 ? (
            <p className="text-sm text-muted-foreground">
              No assigned issues yet. Open a project and use{" "}
              <Link to="/issues/create" className="font-medium text-primary hover:underline">
                Create issue
              </Link>{" "}
              with an assignee, or ask a teammate to assign you.
            </p>
          ) : (
            <ul className="divide-y divide-border rounded-lg border border-border">
              {rows.map((row) => (
                <li key={`${row.project_id}-${row.issue_id}`}>
                  <Link
                    to={`/projects/${encodeURIComponent(row.project_id)}/issues/${encodeURIComponent(row.issue_id)}`}
                    className="flex flex-col gap-1 px-4 py-3 text-sm transition hover:bg-muted/40"
                  >
                    <span className="font-medium text-foreground">{row.title}</span>
                    <span className="text-xs text-muted-foreground">
                      {row.projectTitle} · {row.issue_id} · {row.status}
                    </span>
                  </Link>
                </li>
              ))}
            </ul>
          )}
        </div>
      </div>
    </PageWrapper>
  );
}
