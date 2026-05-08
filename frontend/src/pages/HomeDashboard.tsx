import { useState } from "react";
import { Panel, Group as PanelGroup, Separator as PanelResizeHandle } from "react-resizable-panels";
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

  const [leftCollapsed, setLeftCollapsed] = useState(false);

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

  // ── Shared issue-list content (used in both list view and issue split view) ──
  const issueListContent = (
    <div className="flex h-full flex-col overflow-hidden">
      <AnalyticsPanel
        analytics={analytics}
        loading={loadingAnalytics}
        error={null}
        isExpanded={isAnalyticsExpanded}
        onToggle={toggleAnalytics}
        projectTitle={selectedProject?.title}
      />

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
    </div>
  );

  return (
    <div className="flex h-screen flex-col overflow-hidden bg-white dark:bg-zinc-950">
      <HomeNavbar onProfileClick={() => setView({ type: "profile" })} />

      <div className="flex flex-1 overflow-hidden">
        {/* Left nav — fixed width, collapsible only (no resize) */}
        <div
          className="flex flex-col overflow-hidden border-r border-zinc-200 bg-zinc-50 transition-all duration-200 dark:border-zinc-800 dark:bg-zinc-900"
          style={{ width: leftCollapsed ? 0 : 240, minWidth: leftCollapsed ? 0 : 240 }}
        >
          <LeftPanel
            projects={projectsList}
            selectedProjectId={selectedProjectId}
            onSelectProject={handleProjectSelect}
            loadingProjects={loadingProjects}
          />
        </div>

        {/* Collapse toggle button — sits on the edge of the left panel */}
        <div className="relative flex shrink-0 flex-col items-center justify-center">
          <button
            type="button"
            onClick={() => setLeftCollapsed((c) => !c)}
            title={leftCollapsed ? "Expand sidebar" : "Collapse sidebar"}
            className="z-20 flex h-7 w-4 items-center justify-center rounded-r-md border border-l-0 border-zinc-200 bg-zinc-50 text-zinc-400 shadow-sm transition-colors hover:bg-zinc-100 hover:text-zinc-700 dark:border-zinc-700 dark:bg-zinc-900 dark:hover:bg-zinc-800 dark:hover:text-zinc-200"
          >
            <svg
              className="h-3 w-3"
              fill="none"
              stroke="currentColor"
              strokeWidth={2.5}
              viewBox="0 0 24 24"
            >
              <title>{leftCollapsed ? "Expand" : "Collapse"}</title>
              {leftCollapsed ? (
                <path strokeLinecap="round" strokeLinejoin="round" d="M9 5l7 7-7 7" />
              ) : (
                <path strokeLinecap="round" strokeLinejoin="round" d="M15 19l-7-7 7-7" />
              )}
            </svg>
          </button>
        </div>

        {/* Right main area */}
        <div className="flex flex-1 flex-col overflow-hidden">
          {/* ── Profile view ───────────────────────────────────────── */}
          {view.type === "profile" && <ProfilePanel onBack={() => setView({ type: "list" })} />}

          {/* ── Issue detail: issue list + detail, resizable ── */}
          {view.type === "issue" && (
            <PanelGroup orientation="horizontal" className="h-full">
              <Panel
                id="issue-list-pane"
                defaultSize={38}
                minSize={20}
                className="flex flex-col overflow-hidden"
              >
                {issueListContent}
              </Panel>
              <PanelResizeHandle className="group flex w-1.5 cursor-col-resize items-center justify-center bg-zinc-100 transition-colors hover:bg-zinc-200 dark:bg-zinc-800 dark:hover:bg-zinc-700">
                <div className="h-8 w-0.5 rounded-full bg-zinc-300 transition-colors group-hover:bg-zinc-400 dark:bg-zinc-600 dark:group-hover:bg-zinc-500" />
              </PanelResizeHandle>
              <Panel
                id="issue-detail-pane"
                defaultSize={62}
                minSize={30}
                className="flex flex-col overflow-hidden"
              >
                <IssueDetailPanel
                  projectId={view.projectId}
                  issueId={view.issueId}
                  onBack={() => setView({ type: "list" })}
                  onIssueUpdated={refreshIssues}
                />
              </Panel>
            </PanelGroup>
          )}

          {/* ── Issue list view ─────────────────────────────────────── */}
          {view.type === "list" && issueListContent}
        </div>
      </div>
    </div>
  );
}
