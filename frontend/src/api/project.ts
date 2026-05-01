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
