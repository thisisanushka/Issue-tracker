import { projectApi } from "../lib/projectApi";
import type {
  CreateIssueRequest,
  IssueComment,
  IssueDetail,
  UpdateIssueRequest,
} from "../types/issue";

/** GET /projects/{project_id}/issues */
export async function listIssues(projectId: string): Promise<IssueDetail[]> {
  const { data } = await projectApi.get<IssueDetail[]>(
    `/projects/${encodeURIComponent(projectId)}/issues`,
  );
  return data;
}

/** POST /projects/{project_id}/issues/create */
export async function createIssue(
  projectId: string,
  body: CreateIssueRequest,
): Promise<IssueDetail> {
  const { data } = await projectApi.post<IssueDetail>(
    `/projects/${encodeURIComponent(projectId)}/issues/create`,
    body,
  );
  return data;
}

/** GET /projects/{project_id}/issues/{issue_id} */
export async function getIssue(projectId: string, issueId: string): Promise<IssueDetail> {
  const { data } = await projectApi.get<IssueDetail>(
    `/projects/${encodeURIComponent(projectId)}/issues/${encodeURIComponent(issueId)}`,
  );
  return data;
}

/** PATCH /projects/{project_id}/issues/{issue_id} */
export async function patchIssue(
  projectId: string,
  issueId: string,
  body: UpdateIssueRequest,
): Promise<IssueDetail> {
  const { data } = await projectApi.patch<IssueDetail>(
    `/projects/${encodeURIComponent(projectId)}/issues/${encodeURIComponent(issueId)}`,
    body,
  );
  return data;
}

/** POST /projects/{project_id}/issues/{issue_id}/comment */
export async function postComment(
  projectId: string,
  issueId: string,
  body: string,
): Promise<IssueComment> {
  const { data } = await projectApi.post<IssueComment>(
    `/projects/${encodeURIComponent(projectId)}/issues/${encodeURIComponent(issueId)}/comment`,
    { body },
  );
  return data;
}
