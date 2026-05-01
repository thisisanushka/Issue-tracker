/** Mirrors project-service `Status` enum strings. */
export const ISSUE_STATUSES = [
  "TODO",
  "IN_PROGRESS",
  "IN_REVIEW",
  "BLOCKED",
  "FAILED",
  "OVERDUE",
  "SUCCESS",
  "OBSOLETE",
] as const;

/** Mirrors project-service `Priority` enum strings. */
export const ISSUE_PRIORITIES = ["LOW", "MEDIUM", "HIGH", "CRITICAL"] as const;

/** Mirrors project-service `IssueType` enum strings. */
export const ISSUE_TYPES = ["TASK", "BUG", "STORY", "EPIC", "TEST", "INCIDENT"] as const;
