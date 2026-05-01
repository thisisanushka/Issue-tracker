import { create } from "zustand";
import {
  type CreateProjectRequest,
  createProject as createProjectRequest,
  getProjects,
  type ProjectDetail,
} from "../api/project";
import { getApiErrorMessage } from "../lib/api";
import type { ProjectListItem } from "../types/project";
import { listItemFromDetail, listToRecord } from "../utils/projectList";

type ProjectState = {
  projects: Record<string, ProjectListItem>;
  currentProjectId: string | null;
  /** After first successful list fetch; used to avoid duplicate loads. */
  listHydrated: boolean;
  loading: boolean;
  error: string | null;

  fetchProjects: () => Promise<void>;
  /** Idempotent list load for dashboard bootstrap. */
  ensureProjectListLoaded: () => Promise<void>;
  setCurrentProject: (id: string | null) => void;
  getCurrentProject: () => ProjectListItem | null;
  createProject: (data: CreateProjectRequest) => Promise<ProjectDetail>;
  clearError: () => void;
};

export const useProjectStore = create<ProjectState>((set, get) => ({
  projects: {},
  currentProjectId: null,
  listHydrated: false,
  loading: false,
  error: null,

  clearError: () => set({ error: null }),

  setCurrentProject: (id) => set({ currentProjectId: id }),

  getCurrentProject: () => {
    const id = get().currentProjectId;
    if (id === null || id === "") {
      return null;
    }
    return get().projects[id] ?? null;
  },

  ensureProjectListLoaded: async () => {
    if (get().listHydrated) {
      return;
    }
    try {
      await get().fetchProjects();
    } catch {
      /* error stored */
    }
  },

  fetchProjects: async () => {
    set({ loading: true, error: null });
    try {
      const list = await getProjects();
      set({
        projects: listToRecord(list),
        loading: false,
        error: null,
        listHydrated: true,
      });
    } catch (e) {
      set({
        loading: false,
        error: getApiErrorMessage(e),
      });
      throw e;
    }
  },

  createProject: async (data: CreateProjectRequest) => {
    set({ error: null });
    try {
      const created = await createProjectRequest(data);
      const row = listItemFromDetail(created);
      set((s) => ({
        projects: { ...s.projects, [row.project_id]: row },
        error: null,
        listHydrated: true,
      }));
      return created;
    } catch (e) {
      set({ error: getApiErrorMessage(e) });
      throw e;
    }
  },
}));
