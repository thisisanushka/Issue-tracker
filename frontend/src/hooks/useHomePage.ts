import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { useShallow } from "zustand/shallow";
import type { AnalyticsResponse } from "../api/analytics";
import { postProjectAnalytics } from "../api/analytics";
import { listIssues } from "../api/issue";
import { getApiErrorMessage } from "../lib/api";
import { useProjectStore } from "../store/projectStore";
import type { IssueDetail } from "../types/issue";

export type IssueFilters = {
  status: string;
  priority: string;
  issue_type: string;
  assignee: string;
  epicId: string;
  sortDate: "asc" | "desc" | "";
};

function createdAtToMs(createdAt: string | null): number {
  if (!createdAt) return 0;
  const ts = Date.parse(createdAt);
  return Number.isNaN(ts) ? 0 : ts;
}

const EMPTY_FILTERS: IssueFilters = {
  status: "",
  priority: "",
  issue_type: "",
  assignee: "",
  epicId: "",
  sortDate: "",
};

export function useHomePage() {
  const { projects, listHydrated, ensureProjectListLoaded, setCurrentProject } = useProjectStore(
    useShallow((s) => ({
      projects: s.projects,
      listHydrated: s.listHydrated,
      ensureProjectListLoaded: s.ensureProjectListLoaded,
      setCurrentProject: s.setCurrentProject,
    })),
  );

  const projectsList = useMemo(
    () =>
      Object.values(projects).sort(
        (a, b) => new Date(b.created_at).getTime() - new Date(a.created_at).getTime(),
      ),
    [projects],
  );

  const [selectedProjectId, setSelectedProjectId] = useState<string | null>(null);
  const [issues, setIssues] = useState<IssueDetail[]>([]);
  const [analytics, setAnalytics] = useState<AnalyticsResponse | null>(null);
  const [filters, setFilters] = useState<IssueFilters>(EMPTY_FILTERS);
  const [isAnalyticsExpanded, setIsAnalyticsExpanded] = useState(false);
  const [loadingProjects, setLoadingProjects] = useState(true);
  const [loadingIssues, setLoadingIssues] = useState(false);
  const [loadingAnalytics, setLoadingAnalytics] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const hasFetchedProjectsRef = useRef(false);

  // Load project list once
  useEffect(() => {
    if (hasFetchedProjectsRef.current) return;
    hasFetchedProjectsRef.current = true;
    void (async () => {
      try {
        await ensureProjectListLoaded();
      } catch (err) {
        setError(getApiErrorMessage(err));
      } finally {
        setLoadingProjects(false);
      }
    })();
  }, [ensureProjectListLoaded]);

  // Auto-select first project once list is ready
  useEffect(() => {
    if (!listHydrated) return;
    setLoadingProjects(false);
    if (selectedProjectId === null && projectsList.length > 0) {
      const firstId = projectsList[0].project_id;
      setSelectedProjectId(firstId);
      setCurrentProject(firstId);
    }
  }, [listHydrated, projectsList, selectedProjectId, setCurrentProject]);

  // Fetch issues + analytics when selected project changes
  useEffect(() => {
    if (!selectedProjectId) return;
    let cancelled = false;

    void (async () => {
      setLoadingIssues(true);
      setLoadingAnalytics(true);
      setError(null);

      const [issueResult, analyticsResult] = await Promise.allSettled([
        listIssues(selectedProjectId),
        postProjectAnalytics(selectedProjectId, { epic_id: null, user_id: null }),
      ]);

      if (cancelled) return;

      if (issueResult.status === "fulfilled") {
        setIssues(issueResult.value);
      } else {
        setError(getApiErrorMessage(issueResult.reason));
      }
      setLoadingIssues(false);

      if (analyticsResult.status === "fulfilled") {
        setAnalytics(analyticsResult.value);
      }
      setLoadingAnalytics(false);
    })();

    return () => {
      cancelled = true;
    };
  }, [selectedProjectId]);

  const selectProject = useCallback(
    (projectId: string) => {
      setSelectedProjectId(projectId);
      setCurrentProject(projectId);
      setFilters(EMPTY_FILTERS);
    },
    [setCurrentProject],
  );

  const setFilter = (key: keyof IssueFilters, value: string) => {
    setFilters((prev) => ({ ...prev, [key]: value }));
  };

  const clearFilters = () => {
    setFilters(EMPTY_FILTERS);
  };

  const toggleAnalytics = () => {
    setIsAnalyticsExpanded((prev) => !prev);
  };

  const refreshIssues = () => {
    if (!selectedProjectId) return;
    void (async () => {
      try {
        const data = await listIssues(selectedProjectId);
        setIssues(data);
      } catch {
        /* silent refresh */
      }
    })();
  };

  const filteredIssues = useMemo(() => {
    let result = issues.filter((issue) => {
      if (filters.status && issue.status !== filters.status) return false;
      if (filters.priority && issue.priority !== filters.priority) return false;
      if (filters.issue_type && issue.issue_type !== filters.issue_type) return false;
      if (filters.assignee && issue.assignee_name !== filters.assignee) return false;
      if (filters.epicId && issue.parent_id !== filters.epicId) return false;
      return true;
    });

    const compareByCreatedAt = (a: IssueDetail, b: IssueDetail) => {
      const diff = createdAtToMs(a.created_at) - createdAtToMs(b.created_at);
      // Keep ordering deterministic when timestamps are identical.
      if (diff !== 0) return diff;
      return a.issue_id.localeCompare(b.issue_id);
    };

    if (filters.sortDate === "asc") {
      result = [...result].sort(compareByCreatedAt);
    } else if (filters.sortDate === "desc") {
      result = [...result].sort((a, b) => compareByCreatedAt(b, a));
    }
    return result;
  }, [issues, filters]);

  const assigneeOptions = useMemo(() => {
    const names = new Set<string>();
    for (const issue of issues) {
      if (issue.assignee_name) names.add(issue.assignee_name);
    }
    return Array.from(names).sort((a, b) => a.localeCompare(b));
  }, [issues]);

  // Epics = issues with type EPIC; used as parent filter options
  const epicOptions = useMemo(() => {
    return issues
      .filter((i) => i.issue_type === "EPIC")
      .map((i) => ({ id: i.issue_id, title: i.title }))
      .sort((a, b) => a.id.localeCompare(b.id));
  }, [issues]);

  const isFiltersActive = Object.values(filters).some(Boolean);

  return {
    projectsList,
    selectedProjectId,
    issues,
    filteredIssues,
    analytics,
    filters,
    assigneeOptions,
    epicOptions,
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
  };
}
