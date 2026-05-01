import type { IssueFilters } from "../../hooks/useHomePage";
import { ISSUE_PRIORITIES, ISSUE_STATUSES, ISSUE_TYPES } from "../../lib/issueFieldOptions";

// EPIC is surfaced as its own top-level filter — exclude from the Type dropdown
const NON_EPIC_TYPES = ISSUE_TYPES.filter((t) => t !== "EPIC");

type EpicOption = { id: string; title: string };

type IssueFiltersProps = {
  filters: IssueFilters;
  assigneeOptions: string[];
  epicOptions: EpicOption[];
  isFiltersActive: boolean;
  onSetFilter: (key: keyof IssueFilters, value: string) => void;
  onClearFilters: () => void;
};

export function IssueFiltersBar({
  filters,
  assigneeOptions,
  epicOptions,
  isFiltersActive,
  onSetFilter,
  onClearFilters,
}: Readonly<IssueFiltersProps>) {
  return (
    <div className="flex flex-wrap items-center gap-2 border-b border-zinc-200 bg-white px-4 py-2 dark:border-zinc-800 dark:bg-zinc-950">
      {/* Epic — Jira-style top-level filter */}
      <EpicSelect
        value={filters.epicId}
        options={epicOptions}
        onChange={(v) => onSetFilter("epicId", v)}
      />

      <Select
        value={filters.status}
        placeholder="Status"
        options={ISSUE_STATUSES}
        onChange={(v) => onSetFilter("status", v)}
      />
      <Select
        value={filters.priority}
        placeholder="Priority"
        options={ISSUE_PRIORITIES}
        onChange={(v) => onSetFilter("priority", v)}
      />
      <Select
        value={filters.issue_type}
        placeholder="Type"
        options={NON_EPIC_TYPES}
        onChange={(v) => onSetFilter("issue_type", v)}
      />

      {assigneeOptions.length > 0 && (
        <Select
          value={filters.assignee}
          placeholder="Assignee"
          options={assigneeOptions}
          onChange={(v) => onSetFilter("assignee", v)}
        />
      )}

      {/* Date sort */}
      <div className="flex items-center gap-1 rounded-md border border-zinc-200 bg-zinc-50 px-0.5 dark:border-zinc-700 dark:bg-zinc-900">
        <SortButton
          label="↑ Oldest"
          active={filters.sortDate === "asc"}
          onClick={() => onSetFilter("sortDate", filters.sortDate === "asc" ? "" : "asc")}
        />
        <SortButton
          label="↓ Newest"
          active={filters.sortDate === "desc"}
          onClick={() => onSetFilter("sortDate", filters.sortDate === "desc" ? "" : "desc")}
        />
      </div>

      {isFiltersActive && (
        <button
          type="button"
          onClick={onClearFilters}
          className="rounded-md px-2.5 py-1 text-xs font-medium text-red-600 transition-colors hover:bg-red-50 dark:text-red-400 dark:hover:bg-red-950/30"
        >
          Clear
        </button>
      )}
    </div>
  );
}

function Select({
  value,
  placeholder,
  options,
  onChange,
}: Readonly<{
  value: string;
  placeholder: string;
  options: readonly string[];
  onChange: (v: string) => void;
}>) {
  return (
    <select
      value={value}
      onChange={(e) => onChange(e.target.value)}
      className="rounded-md border border-zinc-200 bg-zinc-50 px-2.5 py-1 text-xs font-medium text-zinc-700 outline-none transition-colors hover:border-zinc-300 focus:border-sky-400 focus:ring-1 focus:ring-sky-400 dark:border-zinc-700 dark:bg-zinc-900 dark:text-zinc-300"
    >
      <option value="">{placeholder}</option>
      {options.map((opt) => (
        <option key={opt} value={opt}>
          {opt.replaceAll("_", " ")}
        </option>
      ))}
    </select>
  );
}

function EpicSelect({
  value,
  options,
  onChange,
}: Readonly<{
  value: string;
  options: EpicOption[];
  onChange: (v: string) => void;
}>) {
  return (
    <select
      value={value}
      onChange={(e) => onChange(e.target.value)}
      className="rounded-md border border-violet-300 bg-violet-50 px-2.5 py-1 text-xs font-semibold text-violet-700 outline-none transition-colors hover:border-violet-400 focus:border-violet-500 focus:ring-1 focus:ring-violet-400 dark:border-violet-700 dark:bg-violet-950/30 dark:text-violet-300"
    >
      <option value="">Epic</option>
      {options.map((e) => (
        <option key={e.id} value={e.id}>
          {e.id} — {e.title}
        </option>
      ))}
    </select>
  );
}

function SortButton({
  label,
  active,
  onClick,
}: Readonly<{ label: string; active: boolean; onClick: () => void }>) {
  return (
    <button
      type="button"
      onClick={onClick}
      className={`rounded px-2 py-0.5 text-xs font-medium transition-colors ${
        active
          ? "bg-sky-600 text-white"
          : "text-zinc-500 hover:bg-zinc-100 dark:text-zinc-400 dark:hover:bg-zinc-800"
      }`}
    >
      {label}
    </button>
  );
}
