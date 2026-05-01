import { useEffect, useRef } from "react";
import { Link, useParams } from "react-router-dom";
import { FormError } from "../components/FormError";
import { PageHeader } from "../components/ui/PageHeader";
import { PageWrapper } from "../components/ui/PageWrapper";
import { useProjects } from "../hooks/useProjects";
import { useProjectStore } from "../store/projectStore";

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

  const showLoading = loading && row === null;
  const showMissing =
    !showLoading && row === null && listHydrated && refetchScheduled.current && error === null;

  return (
    <PageWrapper>
      <div className="space-y-6">
        {row ? (
          <PageHeader title={row.title} description={row.project_id} />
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
                <dd className="mt-1 text-base font-semibold text-foreground">{row.total_issues}</dd>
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
