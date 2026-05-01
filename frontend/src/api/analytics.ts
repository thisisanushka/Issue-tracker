import { projectApi } from "../lib/projectApi";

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

export async function postProjectAnalytics(
  projectId: string,
  request: AnalyticsRequest,
): Promise<AnalyticsResponse> {
  const { data } = await projectApi.post<AnalyticsResponse>(`/projects/analytics/${projectId}`, {
    epic_id: request.epic_id ?? null,
    user_id: request.user_id ?? null,
  });
  return data;
}
