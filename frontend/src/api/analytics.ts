import { api } from "../lib/api";

export type AnalyticsProject = {
  id: number;
  project_id: string | null;
  title: string;
  created_at: string;
};

export type AnalyticsProjectsResponse = {
  projects: AnalyticsProject[];
};

export type AnalyticsRequest = {
  epic_id?: number | null;
  user_id?: string | null;
};

export type BreakdownItem = {
  name: string;
  count: number;
};

export type CombinedAnalytics = {
  status: string;
  priority: string;
  issue_type: string;
  count: number;
};

export type AnalyticsResponse = {
  total_issues: number;
  by_status: BreakdownItem[];
  by_priority: BreakdownItem[];
  by_type: BreakdownItem[];
  combined: CombinedAnalytics[];
};

export async function getAnalyticsProjects(): Promise<AnalyticsProjectsResponse> {
  const { data } = await api.get<AnalyticsProjectsResponse>("/projects/analytics/u");
  return data;
}

export async function postProjectAnalytics(
  projectId: string,
  request: AnalyticsRequest,
): Promise<AnalyticsResponse> {
  const { data } = await api.post<AnalyticsResponse>(`/projects/analytics/${projectId}`, {
    epic_id: request.epic_id ?? null,
    user_id: request.user_id ?? null,
  });
  return data;
}
