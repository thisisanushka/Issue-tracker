/** Row from GET /project/list — no fabricated fields. */
export type ProjectListItem = {
  project_id: string;
  title: string;
  owner_username: string;
  total_issues: number;
  created_at: string;
};

/** Full row from POST /project/create or GET /project/{id}. */
export type ProjectDetail = {
  project_id: string;
  title: string;
  description: string | null;
  owner_id: string;
  owner_username: string;
  total_issues: number;
  created_at: string;
  updated_at: string;
};
