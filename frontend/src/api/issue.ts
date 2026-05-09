import { projectApi } from "../lib/projectApi";
import type {
  CreateIssueRequest,
  IssueComment,
  IssueDetail,
  UpdateIssueRequest,
} from "../types/issue";

/** GET /project/issue/{issue_id}/location — parent project for global issue key */
export async function resolveIssueProjectLocation(
  issueId: string,
): Promise<{ project_id: string; issue_id: string }> {
  const { data } = await projectApi.get<{ project_id: string; issue_id: string }>(
    `/project/issue/${encodeURIComponent(issueId)}/location`,
  );
  return data;
}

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

/** Shape returned by GET .../comment/{query} */
export type MentionResult = {
  username: string;
  user_id: string;
};

/**
 * Update the body of an existing comment.
 */
export async function patchComment(
  projectId: string,
  issueId: string,
  commentId: string,
  body: string,
): Promise<IssueComment> {
  const { data } = await projectApi.patch<IssueComment>(
    `/projects/${encodeURIComponent(projectId)}/issues/${encodeURIComponent(issueId)}/comment`,
    { body },
    { params: { comment_id: commentId } },
  );
  return data;
}

/**
 * Soft-delete a comment.
 */
export async function deleteComment(
  projectId: string,
  issueId: string,
  commentId: string,
): Promise<void> {
  await projectApi.patch(
    `/projects/${encodeURIComponent(projectId)}/issues/${encodeURIComponent(issueId)}/comment/del`,
    { comment_id: commentId },
  );
}

/**
 * Search project members for mentions.
 */
export async function searchMentions(
  projectId: string,
  issueId: string,
  query: string,
): Promise<MentionResult[]> {
  const { data } = await projectApi.get<MentionResult[]>(
    `/projects/${encodeURIComponent(projectId)}/issues/${encodeURIComponent(issueId)}/comment/${encodeURIComponent(query)}`,
  );
  return data;
}
