import type { AnalyticsResponse } from "../../api/analytics";
import { BreakdownBlock } from "../analytics/BreakdownBlock";
import { CombinedBlock } from "../analytics/CombinedBlock";

type AnalyticsPanelProps = {
  analytics: AnalyticsResponse | null;
  loading: boolean;
  error: string | null;
  isExpanded: boolean;
  onToggle: () => void;
  projectTitle?: string;
};

export function AnalyticsPanel({
  analytics,
  loading,
  error,
  isExpanded,
  onToggle,
  projectTitle,
}: Readonly<AnalyticsPanelProps>) {
  // Quick stat chips for collapsed bar — derived from breakdown data
  const byStatus = analytics?.by_status ?? [];
  const inProgress = byStatus.find((s) => s.name === "IN_PROGRESS")?.count ?? 0;
  const blocked = byStatus.find((s) => s.name === "BLOCKED")?.count ?? 0;
  const done =
    (byStatus.find((s) => s.name === "SUCCESS")?.count ?? 0) +
    (byStatus.find((s) => s.name === "OBSOLETE")?.count ?? 0);

  return (
    <div className="shrink-0 border-b border-zinc-200 bg-white dark:border-zinc-800 dark:bg-zinc-950">
      {/* ── Collapsed header ─────────────────────────────────────────── */}
      <button
        type="button"
        onClick={onToggle}
        className="flex w-full items-center gap-3 px-4 py-2.5 text-left transition-colors hover:bg-zinc-50 dark:hover:bg-zinc-900/60"
      >
        {/* Project name badge */}
        {projectTitle && (
          <span className="shrink-0 rounded-md bg-sky-600 px-3 py-1 text-sm font-bold text-white shadow-sm">
            {projectTitle}
          </span>
        )}

        {/* Stat chips — only when data available */}
        {analytics && !isExpanded && (
          <div className="flex flex-wrap items-center gap-1.5">
            <Chip label="total" value={analytics.total_issues} color="zinc" />
            {inProgress > 0 && <Chip label="in progress" value={inProgress} color="blue" />}
            {blocked > 0 && <Chip label="blocked" value={blocked} color="red" />}
            {done > 0 && <Chip label="done" value={done} color="green" />}
          </div>
        )}

        {/* Loading placeholder */}
        {loading && !analytics && (
          <span className="h-3 w-24 animate-pulse rounded bg-zinc-100 dark:bg-zinc-800" />
        )}

        <span className="ml-auto flex items-center gap-1 text-xs font-medium text-zinc-400 dark:text-zinc-500">
          {isExpanded ? "Hide" : "Analytics"}
          <svg
            className={`h-3.5 w-3.5 transition-transform ${isExpanded ? "rotate-180" : ""}`}
            fill="none"
            stroke="currentColor"
            strokeWidth={2}
            viewBox="0 0 24 24"
          >
            <title>Toggle analytics section</title>
            <path strokeLinecap="round" strokeLinejoin="round" d="M19 9l-7 7-7-7" />
          </svg>
        </span>
      </button>

      {/* ── Expanded panel ───────────────────────────────────────────── */}
      {isExpanded && (
        <div className="border-t border-zinc-100 px-4 pb-5 pt-4 dark:border-zinc-800">
          {loading && (
            <div className="grid gap-3 sm:grid-cols-3">
              {[1, 2, 3].map((i) => (
                <div
                  key={i}
                  className="h-32 animate-pulse rounded-xl bg-zinc-100 dark:bg-zinc-800"
                />
              ))}
            </div>
          )}
          {!loading && error && (
            <p className="rounded-lg border border-rose-200 bg-rose-50 px-4 py-3 text-sm text-rose-700 dark:border-rose-800 dark:bg-rose-950/40 dark:text-rose-300">
              {error}
            </p>
          )}
          {!loading && !error && analytics && (
            <div className="space-y-4">
              {/* Summary row */}
              <div className="grid grid-cols-2 gap-3 sm:grid-cols-4">
                <SummaryCard label="Total" value={analytics.total_issues} accent="sky" />
                <SummaryCard label="In Progress" value={inProgress} accent="blue" />
                <SummaryCard label="Blocked" value={blocked} accent="red" />
                <SummaryCard label="Done" value={done} accent="green" />
              </div>

              {/* Breakdown charts */}
              <div className="grid gap-3 sm:grid-cols-3">
                <BreakdownBlock title="By Status" items={analytics.by_status} />
                <BreakdownBlock title="By Priority" items={analytics.by_priority} />
                <BreakdownBlock title="By Type" items={analytics.by_type} />
              </div>

              <CombinedBlock items={analytics.combined} />
            </div>
          )}
        </div>
      )}
    </div>
  );
}

// ── Internal helpers ────────────────────────────────────────────────────────

const CHIP_COLORS = {
  zinc: "bg-zinc-100 text-zinc-600 dark:bg-zinc-800 dark:text-zinc-300",
  blue: "bg-blue-100 text-blue-700 dark:bg-blue-900/40 dark:text-blue-300",
  red: "bg-red-100 text-red-700 dark:bg-red-900/40 dark:text-red-300",
  green: "bg-green-100 text-green-700 dark:bg-green-900/40 dark:text-green-300",
} as const;

function Chip({
  label,
  value,
  color,
}: Readonly<{ label: string; value: number; color: keyof typeof CHIP_COLORS }>) {
  return (
    <span
      className={`inline-flex items-center gap-1 rounded-full px-2 py-0.5 text-[11px] font-semibold ${CHIP_COLORS[color]}`}
    >
      <span className="font-bold">{value}</span>
      <span className="font-medium opacity-75">{label}</span>
    </span>
  );
}

const SUMMARY_COLORS = {
  sky: {
    bg: "bg-sky-50 dark:bg-sky-950/30",
    num: "text-sky-700 dark:text-sky-300",
    bar: "bg-sky-500",
  },
  blue: {
    bg: "bg-blue-50 dark:bg-blue-950/30",
    num: "text-blue-700 dark:text-blue-300",
    bar: "bg-blue-500",
  },
  red: {
    bg: "bg-red-50 dark:bg-red-950/30",
    num: "text-red-700 dark:text-red-300",
    bar: "bg-red-500",
  },
  green: {
    bg: "bg-green-50 dark:bg-green-950/30",
    num: "text-green-700 dark:text-green-300",
    bar: "bg-green-500",
  },
} as const;

function SummaryCard({
  label,
  value,
  accent,
}: Readonly<{ label: string; value: number; accent: keyof typeof SUMMARY_COLORS }>) {
  const c = SUMMARY_COLORS[accent];
  return (
    <div
      className={`flex flex-col gap-1 rounded-xl border border-zinc-100 px-4 py-3 ${c.bg} dark:border-zinc-800`}
    >
      <p className={`text-2xl font-bold tabular-nums ${c.num}`}>{value}</p>
      <p className="text-[11px] font-semibold uppercase tracking-wider text-zinc-400 dark:text-zinc-500">
        {label}
      </p>
    </div>
  );
}
