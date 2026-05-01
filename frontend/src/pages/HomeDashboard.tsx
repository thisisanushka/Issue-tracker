import { useState } from "react";
import { AnalyticsPanel } from "../components/home/AnalyticsPanel";
import { HomeNavbar } from "../components/home/HomeNavbar";
import { IssueDetailPanel } from "../components/home/IssueDetailPanel";
import { IssueFiltersBar } from "../components/home/IssueFilters";
import { IssueListItem } from "../components/home/IssueListItem";
import { LeftPanel } from "../components/home/LeftPanel";
import { ProfilePanel } from "../components/home/ProfilePanel";
import { useHomePage } from "../hooks/useHomePage";

type PanelView =
  | { type: "list" }
  | { type: "issue"; projectId: string; issueId: string }
  | { type: "profile" };

const ISSUE_LIST_SKELETON_KEYS = ["s0", "s1", "s2", "s3", "s4", "s5"] as const;

export function HomeDashboard() {
  const {
    projectsList,
    selectedProjectId,
    filteredIssues,
    analytics,
    filters,
    assigneeOptions,
    isFiltersActive,
    isAnalyticsExpanded,
    loadingProjects,
    loadingIssues,
    loadingAnalytics,
    error,
    selectProject,
    setFilter,
    clearFilters,
    toggleAnalytics,
    refreshIssues,
    epicOptions,
  } = useHomePage();

  const [view, setView] = useState<PanelView>({ type: "list" });

  const selectedProject = selectedProjectId
    ? projectsList.find((p) => p.project_id === selectedProjectId)
    : null;

  function handleIssueClick(projectId: string, issueId: string) {
    setView({ type: "issue", projectId, issueId });
  }

  function handleProjectSelect(id: string) {
    selectProject(id);
    setView({ type: "list" });
  }

  return (
    <div className="flex h-screen flex-col overflow-hidden bg-white dark:bg-zinc-950">
      <HomeNavbar onProfileClick={() => setView({ type: "profile" })} />

      <div className="flex flex-1 overflow-hidden">
        {/* Left control panel */}
        <LeftPanel
          projects={projectsList}
          selectedProjectId={selectedProjectId}
          onSelectProject={handleProjectSelect}
          loadingProjects={loadingProjects}
        />

        {/* Right main panel */}
        <main className="flex flex-1 flex-col overflow-hidden">
          {/* ── Profile view ─────────────────────────────────────── */}
          {view.type === "profile" && <ProfilePanel onBack={() => setView({ type: "list" })} />}

          {/* ── Issue detail view ─────────────────────────────────── */}
          {view.type === "issue" && (
            <IssueDetailPanel
              projectId={view.projectId}
              issueId={view.issueId}
              onBack={() => setView({ type: "list" })}
              onIssueUpdated={refreshIssues}
            />
          )}

          {/* ── Issue list view ───────────────────────────────────── */}
          {view.type === "list" && (
            <>
              {/* Analytics header (collapsible) */}
              <AnalyticsPanel
                analytics={analytics}
                loading={loadingAnalytics}
                error={null}
                isExpanded={isAnalyticsExpanded}
                onToggle={toggleAnalytics}
                projectTitle={selectedProject?.title}
              />

              {/* Filters */}
              {selectedProjectId && (
                <IssueFiltersBar
                  filters={filters}
                  assigneeOptions={assigneeOptions}
                  epicOptions={epicOptions}
                  isFiltersActive={isFiltersActive}
                  onSetFilter={setFilter}
                  onClearFilters={clearFilters}
                />
              )}

              {/* Issue list */}
              <div className="flex-1 overflow-y-auto">
                {error && (
                  <div className="m-4 rounded-lg border border-rose-200 bg-rose-50 px-4 py-3 text-sm text-rose-700 dark:border-rose-800 dark:bg-rose-950/40 dark:text-rose-300">
                    {error}
                  </div>
                )}

                {!selectedProjectId && !loadingProjects && projectsList.length === 0 && (
                  <div className="flex flex-col items-center justify-center gap-3 px-6 py-20 text-center">
                    <p className="text-base font-semibold text-zinc-700 dark:text-zinc-300">
                      No projects yet
                    </p>
                    <p className="text-sm text-zinc-500">Create a project to get started.</p>
                  </div>
                )}

                {loadingIssues && (
                  <div className="space-y-px">
                    {ISSUE_LIST_SKELETON_KEYS.map((key) => (
                      <div
                        key={key}
                        className="flex items-center gap-3 border-b border-zinc-100 px-4 py-3 dark:border-zinc-800/60"
                      >
                        <div className="h-3 w-16 animate-pulse rounded bg-zinc-100 dark:bg-zinc-800" />
                        <div className="h-3 flex-1 animate-pulse rounded bg-zinc-100 dark:bg-zinc-800" />
                        <div className="h-5 w-14 animate-pulse rounded-full bg-zinc-100 dark:bg-zinc-800" />
                      </div>
                    ))}
                  </div>
                )}

                {!loadingIssues &&
                  selectedProjectId &&
                  (filteredIssues.length === 0 ? (
                    <div className="flex flex-col items-center justify-center gap-2 px-6 py-16 text-center">
                      <p className="text-sm font-medium text-zinc-600 dark:text-zinc-400">
                        {isFiltersActive
                          ? "No issues match the current filters."
                          : "No issues in this project yet."}
                      </p>
                      {isFiltersActive && (
                        <button
                          type="button"
                          onClick={clearFilters}
                          className="text-xs font-medium text-sky-600 hover:underline dark:text-sky-400"
                        >
                          Clear filters
                        </button>
                      )}
                    </div>
                  ) : (
                    filteredIssues.map((issue) => (
                      <IssueListItem
                        key={issue.issue_id}
                        issue={issue}
                        projectId={selectedProjectId}
                        onClick={() => handleIssueClick(selectedProjectId, issue.issue_id)}
                      />
                    ))
                  ))}
              </div>
            </>
          )}
        </main>
      </div>
    </div>
  );
}
