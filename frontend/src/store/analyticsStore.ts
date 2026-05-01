import { create } from "zustand";
import {
  type AnalyticsProject,
  type AnalyticsResponse,
  getAnalyticsProjects,
  postProjectAnalytics,
} from "../api/analytics";
import { getApiErrorMessage } from "../lib/api";

export type MockProjectOption = {
  id: string;
  code: string;
  name: string;
};

const MOCK_PROJECT_OPTIONS: MockProjectOption[] = [
  { id: "1", code: "PRJ-001", name: "Atlas Ops" },
  { id: "2", code: "PRJ-002", name: "Nova Board" },
  { id: "3", code: "PRJ-003", name: "Helix Core" },
];

function withMockedDisplayNames(projects: AnalyticsProject[]): MockProjectOption[] {
  if (projects.length === 0) {
    return MOCK_PROJECT_OPTIONS;
  }

  return projects.map((project, index) => {
    const mock = MOCK_PROJECT_OPTIONS[index % MOCK_PROJECT_OPTIONS.length];
    return {
      id: project.project_id ?? String(project.id),
      code: mock.code,
      name: mock.name,
    };
  });
}

type AnalyticsState = {
  projectOptions: MockProjectOption[];
  selectedProjectId: string;
  showCurrentUserOnly: boolean;
  isExpanded: boolean;
  loading: boolean;
  error: string | null;
  analytics: AnalyticsResponse | null;
  backendProjects: AnalyticsProject[];
  initializeAnalyticsPage: (currentUserId?: string | null) => Promise<void>;
  setSelectedProject: (projectId: string, currentUserId?: string | null) => Promise<void>;
  setShowCurrentUserOnly: (enabled: boolean, currentUserId?: string | null) => Promise<void>;
  toggleExpanded: () => void;
  fetchAnalytics: (currentUserId?: string | null) => Promise<void>;
};

export const useAnalyticsStore = create<AnalyticsState>((set, get) => ({
  projectOptions: MOCK_PROJECT_OPTIONS,
  selectedProjectId: MOCK_PROJECT_OPTIONS[0]?.id ?? "",
  showCurrentUserOnly: false,
  isExpanded: false,
  loading: false,
  error: null,
  analytics: null,
  backendProjects: [],

  initializeAnalyticsPage: async (currentUserId?: string | null) => {
    try {
      const response = await getAnalyticsProjects();
      const projectOptions = withMockedDisplayNames(response.projects);
      const selectedProjectId = projectOptions[0]?.id ?? "";
      set({
        backendProjects: response.projects,
        projectOptions,
        selectedProjectId,
      });
    } catch {
      // Page continues with mocked project metadata if this request fails.
    }
    await get().fetchAnalytics(currentUserId);
  },

  setSelectedProject: async (projectId: string, currentUserId?: string | null) => {
    set({ selectedProjectId: projectId });
    await get().fetchAnalytics(currentUserId);
  },

  setShowCurrentUserOnly: async (enabled: boolean, currentUserId?: string | null) => {
    set({ showCurrentUserOnly: enabled });
    await get().fetchAnalytics(currentUserId);
  },

  toggleExpanded: () => {
    set((state) => ({ isExpanded: !state.isExpanded }));
  },

  fetchAnalytics: async (currentUserId?: string | null) => {
    const { selectedProjectId, showCurrentUserOnly } = get();

    if (!selectedProjectId) {
      set({ analytics: null, error: "No project selected.", loading: false });
      return;
    }

    set({ loading: true, error: null });

    try {
      const analytics = await postProjectAnalytics(selectedProjectId, {
        epic_id: null,
        user_id: showCurrentUserOnly ? (currentUserId ?? null) : null,
      });
      set({ analytics, loading: false, error: null });
    } catch (error) {
      set({ analytics: null, loading: false, error: getApiErrorMessage(error) });
    }
  },
}));
