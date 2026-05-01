import { create } from "zustand";
import { postProjectAnalytics } from "../api/analytics";
import { getProjects } from "../api/project";
import { getApiErrorMessage } from "../lib/api";
import {
  mergeStatusBreakdownIntoProfileMetrics,
  type ProfileIssueMetrics,
  sumProfileIssueMetrics,
} from "../lib/issueStatusProfile";
import type { ProjectListItem } from "../types/project";

type ProfileWorkspaceState = {
  projects: ProjectListItem[];
  issuesMetrics: ProfileIssueMetrics;
  loading: boolean;
  error: string | null;
  lastLoadedUserId: string | null;
  loadWorkspace: (userId: string) => Promise<void>;
  reset: () => void;
};

const emptyMetrics = (): ProfileIssueMetrics => ({ open: 0, in_progress: 0, done: 0 });

export const useProfileWorkspaceStore = create<ProfileWorkspaceState>((set) => ({
  projects: [],
  issuesMetrics: emptyMetrics(),
  loading: false,
  error: null,
  lastLoadedUserId: null,

  reset: () =>
    set({
      projects: [],
      issuesMetrics: emptyMetrics(),
      loading: false,
      error: null,
      lastLoadedUserId: null,
    }),

  loadWorkspace: async (userId: string) => {
    set({ loading: true, error: null });

    try {
      const projects = await getProjects();
      if (projects.length === 0) {
        set({
          projects: [],
          issuesMetrics: emptyMetrics(),
          loading: false,
          error: null,
          lastLoadedUserId: userId,
        });
        return;
      }

      const results = await Promise.all(
        projects.map((p) =>
          postProjectAnalytics(p.project_id, {
            epic_id: null,
            user_id: userId,
          }),
        ),
      );

      let rolled = emptyMetrics();
      for (const res of results) {
        rolled = sumProfileIssueMetrics(
          rolled,
          mergeStatusBreakdownIntoProfileMetrics(res.by_status),
        );
      }

      set({
        projects,
        issuesMetrics: rolled,
        loading: false,
        error: null,
        lastLoadedUserId: userId,
      });
    } catch (err) {
      set({
        projects: [],
        issuesMetrics: emptyMetrics(),
        loading: false,
        error: getApiErrorMessage(err),
        lastLoadedUserId: null,
      });
    }
  },
}));
