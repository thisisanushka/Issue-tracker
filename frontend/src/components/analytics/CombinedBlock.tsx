import type { CombinedAnalytics } from "../../api/analytics";

const STATUS_COLOR: Record<string, string> = {
  TODO: "bg-zinc-100 text-zinc-600 dark:bg-zinc-800 dark:text-zinc-400",
  IN_PROGRESS: "bg-blue-100 text-blue-700 dark:bg-blue-900/40 dark:text-blue-300",
  IN_REVIEW: "bg-purple-100 text-purple-700 dark:bg-purple-900/40 dark:text-purple-300",
  BLOCKED: "bg-red-100 text-red-700 dark:bg-red-900/40 dark:text-red-300",
  FAILED: "bg-red-100 text-red-700 dark:bg-red-900/40 dark:text-red-300",
  OVERDUE: "bg-orange-100 text-orange-700 dark:bg-orange-900/40 dark:text-orange-300",
  SUCCESS: "bg-green-100 text-green-700 dark:bg-green-900/40 dark:text-green-300",
  OBSOLETE: "bg-zinc-100 text-zinc-500 dark:bg-zinc-800 dark:text-zinc-500",
};

const PRIORITY_COLOR: Record<string, string> = {
  LOW: "text-green-600 dark:text-green-400",
  MEDIUM: "text-yellow-600 dark:text-yellow-400",
  HIGH: "text-orange-600 dark:text-orange-400",
  CRITICAL: "text-red-600 dark:text-red-400",
};

export function CombinedBlock({ items }: Readonly<{ items: CombinedAnalytics[] }>) {
  return (
    <div className="rounded-xl border border-zinc-100 bg-white dark:border-zinc-800 dark:bg-zinc-900/80">
      <div className="flex items-center justify-between border-b border-zinc-100 px-4 py-3 dark:border-zinc-800">
        <h3 className="text-xs font-bold uppercase tracking-wider text-zinc-500 dark:text-zinc-400">
          Breakdown Matrix
        </h3>
        <span className="rounded-full bg-zinc-100 px-2 py-0.5 text-[10px] font-bold text-zinc-500 dark:bg-zinc-800 dark:text-zinc-400">
          {items.length} rows
        </span>
      </div>
      {items.length === 0 ? (
        <p className="px-4 py-6 text-center text-sm text-zinc-400 dark:text-zinc-600">
          No combined analytics available.
        </p>
      ) : (
        <div className="overflow-x-auto">
          <table className="w-full min-w-[480px] text-left text-sm">
            <thead>
              <tr className="border-b border-zinc-100 dark:border-zinc-800">
                <th className="px-4 py-2.5 text-[11px] font-semibold uppercase tracking-wider text-zinc-400 dark:text-zinc-500">
                  Status
                </th>
                <th className="px-4 py-2.5 text-[11px] font-semibold uppercase tracking-wider text-zinc-400 dark:text-zinc-500">
                  Priority
                </th>
                <th className="px-4 py-2.5 text-[11px] font-semibold uppercase tracking-wider text-zinc-400 dark:text-zinc-500">
                  Type
                </th>
                <th className="px-4 py-2.5 text-right text-[11px] font-semibold uppercase tracking-wider text-zinc-400 dark:text-zinc-500">
                  Count
                </th>
              </tr>
            </thead>
            <tbody className="divide-y divide-zinc-50 dark:divide-zinc-800/60">
              {items.map((item) => (
                <tr
                  key={`${item.status}-${item.priority}-${item.issue_type}`}
                  className="transition-colors hover:bg-zinc-50 dark:hover:bg-zinc-800/40"
                >
                  <td className="px-4 py-2.5">
                    <span
                      className={`inline-flex items-center rounded-full px-2 py-0.5 text-[11px] font-semibold ${STATUS_COLOR[item.status] ?? "bg-zinc-100 text-zinc-600"}`}
                    >
                      {item.status.replaceAll("_", " ")}
                    </span>
                  </td>
                  <td
                    className={`px-4 py-2.5 text-xs font-semibold ${PRIORITY_COLOR[item.priority] ?? "text-zinc-600"}`}
                  >
                    {item.priority}
                  </td>
                  <td className="px-4 py-2.5 text-xs text-zinc-600 dark:text-zinc-400">
                    {item.issue_type}
                  </td>
                  <td className="px-4 py-2.5 text-right font-bold tabular-nums text-zinc-800 dark:text-zinc-200">
                    {item.count}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
