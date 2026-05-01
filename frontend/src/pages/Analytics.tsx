import { useEffect, useMemo, useRef } from "react";
import { useShallow } from "zustand/shallow";
import type { BreakdownItem, CombinedAnalytics } from "../api/analytics";
import { ProjectHeader } from "../components/ProjectHeader";
import { useAuth } from "../hooks/useAuth";
import { useAnalyticsStore } from "../store/analyticsStore";

type BreakdownBlockProps = {
  title: string;
  items: BreakdownItem[];
};

function BreakdownBlock({ title, items }: Readonly<BreakdownBlockProps>) {
  const maxCount = useMemo(() => {
    if (items.length === 0) {
      return 1;
    }
    return Math.max(...items.map((item) => item.count), 1);
  }, [items]);

  return (
    <article className="rounded-2xl border border-zinc-200/80 bg-white/95 p-5 shadow-[0_18px_40px_-30px_rgba(15,23,42,0.45)] dark:border-zinc-700/80 dark:bg-zinc-900/95">
      <h3 className="text-xs font-semibold uppercase tracking-[0.18em] text-zinc-500 dark:text-zinc-400">
        {title}
      </h3>

      {items.length === 0 ? (
        <p className="mt-4 text-sm text-zinc-500 dark:text-zinc-400">No items available.</p>
      ) : (
        <ul className="mt-5 space-y-4">
          {items.map((item) => {
            const width = `${Math.max((item.count / maxCount) * 100, 8)}%`;
            return (
              <li key={item.name} className="space-y-2">
                <div className="flex items-center justify-between gap-3 text-sm text-zinc-700 dark:text-zinc-200">
                  <span className="truncate font-medium">{item.name}</span>
                  <span className="rounded-full bg-zinc-100 px-2.5 py-1 text-xs font-semibold text-zinc-700 dark:bg-zinc-800 dark:text-zinc-200">
                    {item.count}
                  </span>
                </div>
                <div className="h-2.5 rounded-full bg-zinc-100 dark:bg-zinc-800">
                  <div
                    className="h-2.5 rounded-full bg-gradient-to-r from-sky-500 to-cyan-400"
                    style={{ width }}
                  />
                </div>
              </li>
            );
          })}
        </ul>
      )}
    </article>
  );
}

function CombinedBlock({ items }: Readonly<{ items: CombinedAnalytics[] }>) {
  return (
    <article className="rounded-2xl border border-zinc-200/80 bg-white/95 p-5 shadow-[0_18px_40px_-30px_rgba(15,23,42,0.45)] dark:border-zinc-700/80 dark:bg-zinc-900/95">
      <div className="flex items-center justify-between gap-3">
        <h3 className="text-xs font-semibold uppercase tracking-[0.18em] text-zinc-500 dark:text-zinc-400">
          Combined Analytics
        </h3>
        <span className="rounded-full bg-zinc-100 px-2.5 py-1 text-xs font-semibold text-zinc-600 dark:bg-zinc-800 dark:text-zinc-300">
          {items.length} rows
        </span>
      </div>

      {items.length === 0 ? (
        <p className="mt-4 text-sm text-zinc-500 dark:text-zinc-400">
          No combined analytics available.
        </p>
      ) : (
        <div className="mt-5 overflow-x-auto rounded-2xl border border-zinc-200 dark:border-zinc-700">
          <table className="w-full min-w-[520px] text-left text-sm">
            <thead className="bg-zinc-50 text-xs uppercase tracking-[0.14em] text-zinc-500 dark:bg-zinc-800/80 dark:text-zinc-400">
              <tr>
                <th className="px-4 py-3 font-semibold">Status</th>
                <th className="px-4 py-3 font-semibold">Priority</th>
                <th className="px-4 py-3 font-semibold">Type</th>
                <th className="px-4 py-3 text-right font-semibold">Count</th>
              </tr>
            </thead>
            <tbody>
              {items.map((item, index) => (
                <tr
                  key={`${item.status}-${item.priority}-${item.issue_type}`}
                  className={
                    index % 2 === 0
                      ? "bg-zinc-50/60 dark:bg-zinc-900/60"
                      : "bg-white dark:bg-zinc-950/50"
                  }
                >
                  <td className="px-4 py-3 text-zinc-700 dark:text-zinc-200">{item.status}</td>
                  <td className="px-4 py-3 text-zinc-700 dark:text-zinc-200">{item.priority}</td>
                  <td className="px-4 py-3 text-zinc-700 dark:text-zinc-200">{item.issue_type}</td>
                  <td className="px-4 py-3 text-right font-semibold text-zinc-900 dark:text-zinc-100">
                    {item.count}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </article>
  );
}

export function Analytics() {
  const { user } = useAuth();
  const hasInitializedRef = useRef(false);

  const {
    projectOptions,
    selectedProjectId,
    showCurrentUserOnly,
    isExpanded,
    loading,
    error,
    analytics,
    initializeAnalyticsPage,
    setSelectedProject,
    setShowCurrentUserOnly,
    toggleExpanded,
  } = useAnalyticsStore(
    useShallow((state) => ({
      projectOptions: state.projectOptions,
      selectedProjectId: state.selectedProjectId,
      showCurrentUserOnly: state.showCurrentUserOnly,
      isExpanded: state.isExpanded,
      loading: state.loading,
      error: state.error,
      analytics: state.analytics,
      initializeAnalyticsPage: state.initializeAnalyticsPage,
      setSelectedProject: state.setSelectedProject,
      setShowCurrentUserOnly: state.setShowCurrentUserOnly,
      toggleExpanded: state.toggleExpanded,
    })),
  );

  useEffect(() => {
    if (hasInitializedRef.current) {
      return;
    }
    hasInitializedRef.current = true;
    void initializeAnalyticsPage(user?.id ?? null);
  }, [initializeAnalyticsPage, user?.id]);

  async function handleProjectChange(projectId: string) {
    await setSelectedProject(projectId, user?.id ?? null);
  }

  async function handleToggleCurrentUserOnly(enabled: boolean) {
    await setShowCurrentUserOnly(enabled, user?.id ?? null);
  }

  return (
    <main className="mx-auto w-full max-w-5xl px-4 py-8 md:px-6 md:py-10">
      <section className="relative overflow-hidden rounded-[28px] bg-gradient-to-br from-slate-100 via-white to-sky-100/80 p-3 dark:from-zinc-950 dark:via-zinc-950 dark:to-sky-950/40 md:p-4">
        <div className="absolute right-0 top-0 h-40 w-40 rounded-full bg-sky-200/50 blur-3xl dark:bg-sky-500/10" />
        <div className="absolute bottom-0 left-0 h-32 w-32 rounded-full bg-amber-200/40 blur-3xl dark:bg-amber-400/10" />
        <ProjectHeader
          projectOptions={projectOptions}
          selectedProjectId={selectedProjectId}
          showCurrentUserOnly={showCurrentUserOnly}
          isExpanded={isExpanded}
          loading={loading}
          onProjectChange={(projectId) => {
            void handleProjectChange(projectId);
          }}
          onToggleCurrentUserOnly={(enabled) => {
            void handleToggleCurrentUserOnly(enabled);
          }}
          onToggleExpanded={toggleExpanded}
        />

        {isExpanded ? null : (
          <section className="mt-4 rounded-2xl border border-dashed border-zinc-300/90 bg-white/70 px-4 py-5 text-sm text-zinc-600 backdrop-blur dark:border-zinc-700 dark:bg-zinc-900/70 dark:text-zinc-300">
            Expand the panel to inspect issue totals, breakdowns, and combined analytics for this
            project.
          </section>
        )}

        {isExpanded ? (
          <section className="mt-4 space-y-4">
            {loading ? (
              <div className="rounded-2xl border border-zinc-200 bg-white/90 px-4 py-5 text-sm text-zinc-600 shadow-sm dark:border-zinc-700 dark:bg-zinc-900/90 dark:text-zinc-300">
                Loading analytics...
              </div>
            ) : null}

            {error ? (
              <div className="rounded-2xl border border-rose-200 bg-rose-50/95 px-4 py-5 text-sm text-rose-700 shadow-sm dark:border-rose-800 dark:bg-rose-950/40 dark:text-rose-300">
                {error}
              </div>
            ) : null}

            {!loading && !error && analytics ? (
              <>
                <article className="rounded-2xl border border-zinc-200/80 bg-white/95 p-5 shadow-[0_18px_40px_-30px_rgba(15,23,42,0.45)] dark:border-zinc-700/80 dark:bg-zinc-900/95">
                  <div className="flex items-end justify-between gap-4">
                    <div>
                      <p className="text-xs font-semibold uppercase tracking-[0.18em] text-zinc-500 dark:text-zinc-400">
                        Total Issues
                      </p>
                      <p className="mt-2 text-4xl font-bold tracking-tight text-zinc-950 dark:text-zinc-50">
                        {analytics.total_issues}
                      </p>
                    </div>
                    <div className="rounded-2xl bg-zinc-100 px-4 py-3 text-right dark:bg-zinc-800">
                      <p className="text-[11px] font-semibold uppercase tracking-[0.16em] text-zinc-500 dark:text-zinc-400">
                        Snapshot
                      </p>
                      <p className="mt-1 text-sm font-medium text-zinc-700 dark:text-zinc-200">
                        Live project issue load
                      </p>
                    </div>
                  </div>
                </article>

                <div className="grid gap-4 md:grid-cols-3">
                  <BreakdownBlock title="By Status" items={analytics.by_status} />
                  <BreakdownBlock title="By Priority" items={analytics.by_priority} />
                  <BreakdownBlock title="By Type" items={analytics.by_type} />
                </div>

                <CombinedBlock items={analytics.combined} />
              </>
            ) : null}
          </section>
        ) : null}
      </section>
    </main>
  );
}
