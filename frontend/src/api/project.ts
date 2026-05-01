import { projectApi } from "../lib/projectApi";
import type { ProjectDetail, ProjectListItem, ProjectMember } from "../types/project";
import type { AnalyticsRequest, AnalyticsResponse } from "./analytics";

export type { ProjectDetail, ProjectListItem, ProjectMember } from "../types/project";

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

/** GET /project/{project_id}/members */
export async function getProjectMembers(projectId: string): Promise<ProjectMember[]> {
  const { data } = await projectApi.get<ProjectMember[]>(
    `/project/${encodeURIComponent(projectId)}/members`,
  );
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
