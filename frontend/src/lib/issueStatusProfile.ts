import type { BreakdownItem } from "../api/analytics";

export type ProfileIssueMetrics = {
  open: number;
  in_progress: number;
  done: number;
};

const OPEN_STATUSES = new Set(["TODO", "BLOCKED", "FAILED", "OVERDUE"]);
const IN_PROGRESS_STATUSES = new Set(["IN_PROGRESS", "IN_REVIEW"]);
const DONE_STATUSES = new Set(["SUCCESS", "OBSOLETE"]);

/**
 * Maps project-service issue status enum strings into profile buckets for rollup charts.
 */
export function mergeStatusBreakdownIntoProfileMetrics(
  items: BreakdownItem[],
): ProfileIssueMetrics {
  const out: ProfileIssueMetrics = { open: 0, in_progress: 0, done: 0 };
  for (const { name, count } of items) {
    if (count <= 0) {
      continue;
    }
    if (OPEN_STATUSES.has(name)) {
      out.open += count;
    } else if (IN_PROGRESS_STATUSES.has(name)) {
      out.in_progress += count;
    } else if (DONE_STATUSES.has(name)) {
      out.done += count;
    } else {
      out.open += count;
    }
  }
  return out;
}

export function sumProfileIssueMetrics(
  a: ProfileIssueMetrics,
  b: ProfileIssueMetrics,
): ProfileIssueMetrics {
  return {
    open: a.open + b.open,
    in_progress: a.in_progress + b.in_progress,
    done: a.done + b.done,
  };
}
