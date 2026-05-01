import { projectApi } from "../lib/projectApi";
import type { ProjectDetail, ProjectListItem, ProjectMember } from "../types/project";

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

/** POST /project/{project_id}/members — add a user to a project */
export async function addProjectMember(
  projectId: string,
  body: { user_id: string; username: string; user_email: string },
): Promise<ProjectMember> {
  const { data } = await projectApi.post<ProjectMember>(
    `/project/${encodeURIComponent(projectId)}/members`,
    body,
  );
  return data;
}
