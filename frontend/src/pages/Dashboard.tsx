import { useNavigate } from "react-router-dom";
import { Button } from "../components/Button";
import { PageHeader } from "../components/ui/PageHeader";
import { PageWrapper } from "../components/ui/PageWrapper";
import { useAuth } from "../hooks/useAuth";
import { useDashboardData } from "../hooks/useDashboardData";
import { getAppName } from "../lib/env";

export function Dashboard() {
  useDashboardData();

  const { user, logout, loading } = useAuth();
  const navigate = useNavigate();

  async function handleLogout() {
    await logout();
    navigate("/login", { replace: true });
  }

  return (
    <div className="min-h-[calc(100vh-4rem)] bg-muted/15">
      <PageWrapper>
        <PageHeader title={getAppName()} description="Your workspace overview" />

        <div className="space-y-6">
          <div className="rounded-xl border border-border bg-card p-6 text-card-foreground shadow-sm sm:p-8">
            <p className="text-xs font-medium uppercase tracking-wide text-muted-foreground">
              Signed in as
            </p>
            <p className="mt-2 text-xl font-semibold tracking-tight text-foreground">
              {user?.username}
            </p>
            <p className="mt-1 text-sm text-muted-foreground">{user?.email}</p>

            <div className="mt-8 border-t border-border pt-8">
              <p className="text-sm font-medium text-foreground">Projects</p>
              <p className="mt-1 text-sm text-muted-foreground">
                View your work or start something new.
              </p>
              <div className="mt-4 flex flex-wrap gap-3">
                <Button type="button" variant="secondary" onClick={() => navigate("/profile")}>
                  Profile
                </Button>
                <Button type="button" variant="secondary" onClick={() => navigate("/projects")}>
                  My projects
                </Button>
                <Button type="button" onClick={() => navigate("/projects/create")}>
                  Create project
                </Button>
                <Button
                  type="button"
                  variant="secondary"
                  onClick={() => navigate("/issues/create")}
                >
                  Create issue
                </Button>
                <Button type="button" variant="secondary" onClick={() => navigate("/my-issues")}>
                  My issues
                </Button>
              </div>
            </div>

            <div className="mt-8 border-t border-border pt-8">
              <Button type="button" variant="secondary" loading={loading} onClick={handleLogout}>
                Sign out
              </Button>
            </div>
          </div>
        </div>
      </PageWrapper>
    </div>
  );
}
