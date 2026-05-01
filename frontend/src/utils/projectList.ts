import type { ProjectDetail, ProjectListItem } from "../types/project";

export function sortProjectsByCreatedDesc(items: ProjectListItem[]): ProjectListItem[] {
  return [...items].sort((a, b) => {
    const ta = Date.parse(a.created_at);
    const tb = Date.parse(b.created_at);
    const na = Number.isNaN(ta) ? 0 : ta;
    const nb = Number.isNaN(tb) ? 0 : tb;
    return nb - na;
  });
}

/** Build list index from API list response (normalized by project_id). */
export function listToRecord(list: ProjectListItem[]): Record<string, ProjectListItem> {
  const record: Record<string, ProjectListItem> = {};
  for (const item of list) {
    record[item.project_id] = item;
  }
  return record;
}

/** Subset of detail fields that exist on list rows — used after create without inventing data. */
export function listItemFromDetail(detail: ProjectDetail): ProjectListItem {
  return {
    project_id: detail.project_id,
    title: detail.title,
    owner_username: detail.owner_username,
    total_issues: detail.total_issues,
    created_at: detail.created_at,
  };
}
