import { useMemo } from "react";
import { PageHeader } from "../components/ui/PageHeader";
import { PageWrapper } from "../components/ui/PageWrapper";
import { useProfileWorkspace } from "../hooks/useProfileWorkspace";

function initials(name: string): string {
  return name.slice(0, 1).toUpperCase();
}

export function ProfileDashboard() {
  const {
    userId,
    profile,
    profileError,
    profileLoading,
    projects,
    issuesMetrics,
    workspaceLoading,
    workspaceError,
  } = useProfileWorkspace();

  const projectsAssigned = projects.length;

  const totalAssignedIssues = useMemo(
    () => issuesMetrics.open + issuesMetrics.in_progress + issuesMetrics.done,
    [issuesMetrics],
  );

  const pageLoading = profileLoading || workspaceLoading;

  if (!userId) {
    return (
      <div className="min-h-[calc(100vh-4rem)] bg-muted/15">
        <PageWrapper className="!max-w-5xl">
          <PageHeader title="Profile" description="Sign in to view your profile." />
          <p className="text-sm text-muted-foreground">No active session.</p>
        </PageWrapper>
      </div>
    );
  }

  return (
    <div className="min-h-[calc(100vh-4rem)] bg-muted/15">
      <PageWrapper className="!max-w-5xl">
        <PageHeader title="Account overview" description="Profile info and your workspace stats." />

        <div className="space-y-4">
          {pageLoading ? (
            <p className="text-sm text-muted-foreground">Loading profile and workspace…</p>
          ) : null}

          {profileError ? (
            <div className="rounded-xl border border-destructive/30 bg-destructive/5 px-4 py-3 text-sm text-destructive">
              {profileError}
            </div>
          ) : null}

          {workspaceError ? (
            <div className="rounded-xl border border-destructive/30 bg-destructive/5 px-4 py-3 text-sm text-destructive">
              {workspaceError}
            </div>
          ) : null}

          {profile ? (
            <div className="grid gap-6 md:grid-cols-3">
              <article className="rounded-xl border border-border bg-card p-6 text-card-foreground shadow-sm md:col-span-2 sm:p-8">
                <div className="mb-6 flex items-center gap-4">
                  {profile.avatar ? (
                    <img
                      src={profile.avatar}
                      alt=""
                      className="h-16 w-16 rounded-xl object-cover ring-2 ring-border"
                    />
                  ) : (
                    <div className="grid h-16 w-16 place-items-center rounded-xl bg-primary text-xl font-semibold text-primary-foreground ring-2 ring-border">
                      {initials(profile.username)}
                    </div>
                  )}
                  <div>
                    <p className="text-xs font-medium uppercase tracking-wide text-muted-foreground">
                      Username
                    </p>
                    <p className="text-lg font-semibold tracking-tight text-foreground">
                      {profile.username}
                    </p>
                  </div>
                </div>

                <dl className="grid gap-4 sm:grid-cols-2">
                  <div className="rounded-xl border border-border bg-muted/30 p-4">
                    <dt className="text-xs font-medium uppercase tracking-wide text-muted-foreground">
                      Email
                    </dt>
                    <dd className="mt-1 text-sm font-medium text-foreground">{profile.email}</dd>
                  </div>
                  <div className="rounded-xl border border-border bg-muted/30 p-4">
                    <dt className="text-xs font-medium uppercase tracking-wide text-muted-foreground">
                      Projects you&apos;re on
                    </dt>
                    <dd className="mt-1 text-sm font-medium text-foreground">{projectsAssigned}</dd>
                  </div>
                  <div className="rounded-xl border border-border bg-muted/30 p-4 sm:col-span-2">
                    <dt className="text-xs font-medium uppercase tracking-wide text-muted-foreground">
                      Your assigned issues (all projects)
                    </dt>
                    <dd className="mt-1 text-sm font-medium text-foreground">
                      {totalAssignedIssues}
                    </dd>
                  </div>
                </dl>
              </article>

              <aside className="rounded-xl border border-border bg-card p-6 text-card-foreground shadow-sm sm:p-8">
                <p className="text-xs font-medium uppercase tracking-wide text-muted-foreground">
                  Assigned issues by status
                </p>
                <div className="mt-4 space-y-3">
                  <div className="rounded-lg border border-border bg-muted/20 px-3 py-2">
                    <p className="text-xs uppercase tracking-wide text-muted-foreground">Open</p>
                    <p className="text-xl font-semibold text-foreground">{issuesMetrics.open}</p>
                  </div>
                  <div className="rounded-lg border border-border bg-muted/20 px-3 py-2">
                    <p className="text-xs uppercase tracking-wide text-muted-foreground">
                      In progress
                    </p>
                    <p className="text-xl font-semibold text-foreground">
                      {issuesMetrics.in_progress}
                    </p>
                  </div>
                  <div className="rounded-lg border border-border bg-muted/20 px-3 py-2">
                    <p className="text-xs uppercase tracking-wide text-muted-foreground">Done</p>
                    <p className="text-xl font-semibold text-foreground">{issuesMetrics.done}</p>
                  </div>
                </div>
              </aside>
            </div>
          ) : null}

          {!pageLoading && !profile && !profileError ? (
            <p className="text-sm text-muted-foreground">No profile data.</p>
          ) : null}
        </div>
      </PageWrapper>
    </div>
  );
}
