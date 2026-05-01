import { Link, useNavigate } from "react-router-dom";
import { Button } from "../components/Button";
import { FormError } from "../components/FormError";
import { PageHeader } from "../components/ui/PageHeader";
import { PageWrapper } from "../components/ui/PageWrapper";
import { useDashboardData } from "../hooks/useDashboardData";
import { useProjects } from "../hooks/useProjects";

export function ProjectsList() {
  useDashboardData();

  const navigate = useNavigate();
  const { projectsList, loading, error } = useProjects();

  return (
    <PageWrapper>
      <PageHeader
        title="My projects"
        description="Projects you belong to"
        actions={
          <Button type="button" onClick={() => navigate("/projects/create")}>
            Create project
          </Button>
        }
      />

      <div className="space-y-6">
        <FormError message={error} />

        <div className="rounded-xl border border-border bg-card p-6 text-card-foreground shadow-sm">
          {loading ? (
            <div className="flex items-center gap-3 text-muted-foreground" role="status">
              <span
                className="size-5 shrink-0 animate-spin rounded-full border-2 border-primary border-t-transparent"
                aria-hidden
              />
              Loading projects…
            </div>
          ) : projectsList.length === 0 ? (
            <p className="text-sm text-muted-foreground">
              No projects yet.{" "}
              <Link to="/projects/create" className="font-medium text-primary hover:underline">
                Create your first project
              </Link>
              .
            </p>
          ) : (
            <ul className="space-y-3">
              {projectsList.map((p) => (
                <li key={p.project_id}>
                  <Link
                    to={`/projects/${encodeURIComponent(p.project_id)}`}
                    className="block rounded-xl border border-border bg-muted/30 p-4 shadow-sm transition hover:border-primary/30 hover:bg-muted/50 hover:shadow-md"
                  >
                    <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
                      <div className="min-w-0">
                        <p className="font-semibold tracking-tight text-foreground">{p.title}</p>
                        <p className="mt-1 font-mono text-xs text-muted-foreground">
                          {p.project_id}
                        </p>
                      </div>
                      <div className="flex flex-wrap gap-x-6 gap-y-1 text-sm text-muted-foreground">
                        <span>
                          <span className="text-foreground/80">Owner</span> @{p.owner_username}
                        </span>
                        <span>
                          <span className="text-foreground/80">Issues</span> {p.total_issues}
                        </span>
                      </div>
                    </div>
                  </Link>
                </li>
              ))}
            </ul>
          )}
        </div>
      </div>

      <p className="mt-10 text-center text-sm text-muted-foreground">
        <Link to="/dashboard" className="font-medium text-primary hover:underline">
          Back to dashboard
        </Link>
      </p>
    </PageWrapper>
  );
}
