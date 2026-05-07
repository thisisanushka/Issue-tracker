/** Matches project service `IssueResponse` JSON. */
export type IssueComment = {
  id: string;
  issue_id: string;
  author_id: string;
  author_name: string | null;
  body: string;
  created_at: string | null;
  updated_at: string | null;
  deleted_at: string | null;
};

export type IssueDetail = {
  issue_id: string;
  project_id: string;
  title: string;
  description: string | null;
  issue_type: string;
  status: string;
  priority: string;
  reporter_id: string | null;
  reporter_name: string | null;
  assignee_id: string | null;
  assignee_name: string | null;
  parent_id: string | null;
  due_date: string | null;
  created_at: string | null;
  updated_at: string | null;
  labels: string[];
  comments: IssueComment[];
};

export type CreateIssueRequest = {
  title: string;
  description?: string | null;
  issue_type: string;
  priority?: string | null;
  reporter_id: string;
  reporter_name: string;
  assignee_id?: string | null;
  assignee_name?: string | null;
  parent_id?: string | null;
  due_date?: string | null;
};

/** PATCH body — matches project service `UpdateIssueRequest` (partial). */
export type UpdateIssueRequest = {
  status?: string;
  priority?: string;
  issue_type?: string;
  assignee_id?: string | null;
  assignee_name?: string | null;
  description?: string | null;
  parent_id?: string | null;
  due_date?: string | null;
};
