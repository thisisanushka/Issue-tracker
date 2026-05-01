import { useProfileWorkspace } from "../../hooks/useProfileWorkspace";

type ProfilePanelProps = {
  onBack: () => void;
};

function initials(name: string): string {
  return name.slice(0, 2).toUpperCase();
}

export function ProfilePanel({ onBack }: Readonly<ProfilePanelProps>) {
  const { profile, profileError, profileLoading, projects, issuesMetrics, workspaceLoading } =
    useProfileWorkspace();

  const loading = profileLoading || workspaceLoading;
  const totalIssues = issuesMetrics.open + issuesMetrics.in_progress + issuesMetrics.done;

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
          Back
        </button>
        <span className="text-sm font-semibold text-zinc-700 dark:text-zinc-200">Profile</span>
      </div>

      {/* Body */}
      <div className="flex-1 overflow-y-auto px-6 py-6">
        {loading && (
          <div className="flex items-center gap-2 text-sm text-zinc-400">
            <span className="h-4 w-4 animate-spin rounded-full border-2 border-sky-500 border-t-transparent" />
            Loading profile…
          </div>
        )}

        {profileError && (
          <div className="rounded-lg border border-rose-200 bg-rose-50 px-4 py-3 text-sm text-rose-700 dark:border-rose-800 dark:bg-rose-950/40 dark:text-rose-300">
            {profileError}
          </div>
        )}

        {!loading && profile && (
          <div className="space-y-6 max-w-lg">
            {/* Avatar + name */}
            <div className="flex items-center gap-4">
              {profile.avatar ? (
                <img
                  src={profile.avatar}
                  alt=""
                  className="h-16 w-16 rounded-2xl object-cover ring-2 ring-zinc-200 dark:ring-zinc-700"
                />
              ) : (
                <div className="grid h-16 w-16 shrink-0 place-items-center rounded-2xl bg-sky-600 text-xl font-bold text-white">
                  {initials(profile.username)}
                </div>
              )}
              <div>
                <p className="text-lg font-bold text-zinc-900 dark:text-zinc-50">
                  {profile.username}
                </p>
                <p className="text-sm text-zinc-500 dark:text-zinc-400">{profile.email}</p>
              </div>
            </div>

            <hr className="border-zinc-100 dark:border-zinc-800" />

            {/* Stats grid */}
            <div className="grid grid-cols-2 gap-3">
              <StatCard label="Projects" value={projects.length} />
              <StatCard label="Total issues" value={totalIssues} />
              <StatCard
                label="Open"
                value={issuesMetrics.open}
                accent="text-blue-600 dark:text-blue-400"
              />
              <StatCard
                label="In progress"
                value={issuesMetrics.in_progress}
                accent="text-yellow-600 dark:text-yellow-400"
              />
              <StatCard
                label="Done"
                value={issuesMetrics.done}
                accent="text-green-600 dark:text-green-400"
              />
            </div>

            {/* Projects list */}
            {projects.length > 0 && (
              <div>
                <p className="mb-2 text-xs font-semibold uppercase tracking-wider text-zinc-400 dark:text-zinc-500">
                  Your projects
                </p>
                <ul className="space-y-1.5">
                  {projects.map((p) => (
                    <li
                      key={p.project_id}
                      className="flex items-center justify-between rounded-lg border border-zinc-100 bg-zinc-50 px-3 py-2 dark:border-zinc-800 dark:bg-zinc-900/60"
                    >
                      <span className="text-sm font-medium text-zinc-800 dark:text-zinc-200">
                        {p.title}
                      </span>
                      <span className="text-xs text-zinc-400 dark:text-zinc-500">
                        {p.total_issues} issues
                      </span>
                    </li>
                  ))}
                </ul>
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
}

function StatCard({
  label,
  value,
  accent,
}: Readonly<{ label: string; value: number; accent?: string }>) {
  return (
    <div className="rounded-xl border border-zinc-100 bg-zinc-50 p-4 dark:border-zinc-800 dark:bg-zinc-900/60">
      <p className="text-[11px] font-semibold uppercase tracking-wider text-zinc-400 dark:text-zinc-500">
        {label}
      </p>
      <p className={`mt-1 text-2xl font-bold ${accent ?? "text-zinc-900 dark:text-zinc-50"}`}>
        {value}
      </p>
    </div>
  );
}
