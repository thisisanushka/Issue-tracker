import { STATUS_CHIP } from "../../lib/issueStatusChips";
import type { IssueDetail } from "../../types/issue";

type IssueListItemProps = {
  issue: IssueDetail;
  projectId: string;
  onClick: () => void;
};

const PRIORITY_CHIP: Record<string, string> = {
  LOW: "bg-green-100 text-green-700 dark:bg-green-900/40 dark:text-green-300",
  MEDIUM: "bg-yellow-100 text-yellow-700 dark:bg-yellow-900/40 dark:text-yellow-300",
  HIGH: "bg-orange-100 text-orange-700 dark:bg-orange-900/40 dark:text-orange-300",
  CRITICAL: "bg-red-100 text-red-700 dark:bg-red-900/40 dark:text-red-300",
};

const TYPE_CHIP = "bg-sky-100 text-sky-700 dark:bg-sky-900/40 dark:text-sky-300";
const LABEL_CHIP = "bg-violet-100 text-violet-700 dark:bg-violet-900/40 dark:text-violet-300";
const CHIP_BASE = "inline-flex items-center rounded-full px-2 py-0.5 text-[11px] font-semibold";

function formatSortCheckTime(iso: string | null): string {
  if (!iso) return "--:--:--";
  const ts = Date.parse(iso);
  if (Number.isNaN(ts)) return "--:--:--";
  return new Date(ts).toLocaleTimeString(undefined, {
    hour: "2-digit",
    minute: "2-digit",
    second: "2-digit",
    hour12: false,
  });
}

export function IssueListItem({ issue, onClick }: Readonly<IssueListItemProps>) {
  return (
    <button
      type="button"
      onClick={onClick}
      className="flex w-full items-start gap-3 border-b border-zinc-100 px-4 py-3 text-left transition-colors hover:bg-zinc-50 dark:border-zinc-800/60 dark:hover:bg-zinc-900/60"
    >
      {/* Issue ID */}
      <span className="mt-0.5 shrink-0 font-mono text-[11px] font-semibold text-zinc-400 dark:text-zinc-600">
        {issue.issue_id}
      </span>

      {/* Title + badges */}
      <div className="flex min-w-0 flex-1 flex-col gap-1.5">
        <span className="truncate text-sm font-medium text-zinc-900 dark:text-zinc-100">
          {issue.title}
        </span>

        <div className="flex flex-wrap items-center gap-1.5">
          {issue.status && (
            <span
              className={`${CHIP_BASE} ${STATUS_CHIP[issue.status] ?? "bg-zinc-100 text-zinc-600"}`}
            >
              {issue.status.replaceAll("_", " ")}
            </span>
          )}
          {issue.priority && (
            <span
              className={`${CHIP_BASE} ${PRIORITY_CHIP[issue.priority] ?? "bg-zinc-100 text-zinc-600"}`}
            >
              {issue.priority}
            </span>
          )}
          {issue.issue_type && (
            <span className={`${CHIP_BASE} ${TYPE_CHIP}`}>{issue.issue_type}</span>
          )}
          {issue.labels.map((label) => (
            <span key={label} className={`${CHIP_BASE} ${LABEL_CHIP}`}>
              {label}
            </span>
          ))}
        </div>
      </div>

      {/* Assignee */}
      <div className="mt-0.5 shrink-0 text-right">
        {issue.assignee_name && (
          <span className="block text-xs text-zinc-400 dark:text-zinc-600">
            {issue.assignee_name}
          </span>
        )}
        <span className="block font-mono text-[10px] text-zinc-400 dark:text-zinc-600">
          {formatSortCheckTime(issue.created_at)}
        </span>
      </div>
    </button>
  );
}
