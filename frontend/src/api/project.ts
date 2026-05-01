import type { AnalyticsRequest, AnalyticsResponse } from "../lib/api";
import { projectApi } from "../lib/projectApi";
import type { ProjectDetail, ProjectListItem } from "../types/project";

export type { ProjectDetail, ProjectListItem } from "../types/project";

export type CreateProjectRequest = {
  title: string;
  description?: string;
};

export async function createProject(data: CreateProjectRequest): Promise<ProjectDetail> {
  const body: { title: string; description?: string } = {
    title: data.title.trim(),
  };
  const desc = data.description?.trim();
  if (desc !== undefined && desc !== "") {
    body.description = desc;
  }
  const { data: created } = await projectApi.post<ProjectDetail>("/project/create", body);
  return created;
}

export async function getProjects(): Promise<ProjectListItem[]> {
  const { data } = await projectApi.get<ProjectListItem[]>("/project/list");
  return data;
}

/** POST /projects/analytics/{project_id} on the project service (assignee filter via user_id). */
export async function postProjectServiceAnalytics(
  projectId: string,
  request: AnalyticsRequest,
): Promise<AnalyticsResponse> {
  const { data } = await projectApi.post<AnalyticsResponse>(`/projects/analytics/${projectId}`, {
    epic_id: request.epic_id ?? null,
    user_id: request.user_id ?? null,
  });
  return data;
}
