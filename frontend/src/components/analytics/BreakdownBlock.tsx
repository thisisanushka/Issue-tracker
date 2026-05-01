import { useMemo } from "react";
import type { BreakdownItem } from "../../api/analytics";

type BreakdownBlockProps = {
  title: string;
  items: BreakdownItem[];
};

// Colour map for well-known status/priority/type names
const ITEM_COLORS: Record<string, string> = {
  TODO: "from-zinc-400 to-zinc-300",
  IN_PROGRESS: "from-blue-500 to-blue-400",
  IN_REVIEW: "from-purple-500 to-purple-400",
  BLOCKED: "from-red-500 to-rose-400",
  FAILED: "from-red-600 to-red-500",
  OVERDUE: "from-orange-500 to-amber-400",
  SUCCESS: "from-green-500 to-emerald-400",
  OBSOLETE: "from-zinc-400 to-zinc-300",
  LOW: "from-green-500 to-emerald-400",
  MEDIUM: "from-yellow-500 to-amber-400",
  HIGH: "from-orange-500 to-orange-400",
  CRITICAL: "from-red-600 to-red-500",
  TASK: "from-sky-500 to-cyan-400",
  BUG: "from-red-500 to-rose-400",
  STORY: "from-indigo-500 to-violet-400",
  EPIC: "from-purple-600 to-purple-400",
  TEST: "from-teal-500 to-teal-400",
  INCIDENT: "from-orange-600 to-orange-400",
};

const DEFAULT_GRADIENT = "from-sky-500 to-cyan-400";

export function BreakdownBlock({ title, items }: Readonly<BreakdownBlockProps>) {
  const total = useMemo(() => items.reduce((s, i) => s + i.count, 0), [items]);
  const maxCount = useMemo(() => {
    if (items.length === 0) return 1;
    return Math.max(...items.map((i) => i.count), 1);
  }, [items]);

  return (
    <div className="rounded-xl border border-zinc-100 bg-white p-4 dark:border-zinc-800 dark:bg-zinc-900/80">
      <div className="mb-3 flex items-center justify-between">
        <h3 className="text-xs font-bold uppercase tracking-wider text-zinc-500 dark:text-zinc-400">
          {title}
        </h3>
        <span className="rounded-full bg-zinc-100 px-2 py-0.5 text-[10px] font-bold text-zinc-500 dark:bg-zinc-800 dark:text-zinc-400">
          {total}
        </span>
      </div>
      {items.length === 0 ? (
        <p className="text-sm text-zinc-400 dark:text-zinc-600">No data.</p>
      ) : (
        <ul className="space-y-2.5">
          {items.map((item) => {
            const pct = Math.max((item.count / maxCount) * 100, 6);
            const gradient = ITEM_COLORS[item.name] ?? DEFAULT_GRADIENT;
            return (
              <li key={item.name}>
                <div className="mb-1 flex items-center justify-between gap-2">
                  <span className="truncate text-xs font-medium text-zinc-700 dark:text-zinc-300">
                    {item.name.replaceAll("_", " ")}
                  </span>
                  <span className="shrink-0 text-[11px] font-bold text-zinc-500 dark:text-zinc-400">
                    {item.count}
                  </span>
                </div>
                <div className="h-1.5 overflow-hidden rounded-full bg-zinc-100 dark:bg-zinc-800">
                  <div
                    className={`h-1.5 rounded-full bg-gradient-to-r ${gradient} transition-all`}
                    style={{ width: `${pct}%` }}
                  />
                </div>
              </li>
            );
          })}
        </ul>
      )}
    </div>
  );
}
