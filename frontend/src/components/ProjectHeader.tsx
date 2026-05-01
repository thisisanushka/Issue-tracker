import { type ChangeEvent, useMemo } from "react";
import type { MockProjectOption } from "../store/analyticsStore";

type ProjectHeaderProps = {
  projectOptions: MockProjectOption[];
  selectedProjectId: string;
  showCurrentUserOnly: boolean;
  isExpanded: boolean;
  loading?: boolean;
  onProjectChange: (projectId: string) => void;
  onToggleCurrentUserOnly: (enabled: boolean) => void;
  onToggleExpanded: () => void;
};

export function ProjectHeader({
  projectOptions,
  selectedProjectId,
  showCurrentUserOnly,
  isExpanded,
  loading = false,
  onProjectChange,
  onToggleCurrentUserOnly,
  onToggleExpanded,
}: Readonly<ProjectHeaderProps>) {
  const selectedProject = useMemo(
    () => projectOptions.find((project) => project.id === selectedProjectId) ?? null,
    [projectOptions, selectedProjectId],
  );

  function handleProjectChange(event: ChangeEvent<HTMLSelectElement>) {
    onProjectChange(event.target.value);
  }

  function handleToggleChange(event: ChangeEvent<HTMLInputElement>) {
    onToggleCurrentUserOnly(event.target.checked);
  }

  return (
    <header className="relative w-full overflow-hidden rounded-2xl border border-zinc-200/80 bg-white/95 px-4 py-5 shadow-[0_18px_40px_-28px_rgba(15,23,42,0.45)] backdrop-blur dark:border-zinc-700/80 dark:bg-zinc-900/95 md:px-6 md:py-6">
      <div className="pointer-events-none absolute inset-x-0 top-0 h-24 bg-gradient-to-r from-sky-100/70 via-white/0 to-amber-100/60 dark:from-sky-500/10 dark:via-transparent dark:to-amber-400/10" />
      <div className="relative flex w-full flex-col gap-4 md:flex-row md:items-start md:justify-between">
        <div className="min-w-0 flex-1">
          <p className="text-[11px] font-semibold uppercase tracking-[0.22em] text-zinc-500 dark:text-zinc-400">
            Project
          </p>
          <div className="mt-3 flex flex-wrap items-center gap-3">
            <span className="rounded-full border border-zinc-200 bg-zinc-100/90 px-3 py-1 text-[11px] font-bold tracking-[0.18em] text-zinc-700 dark:border-zinc-700 dark:bg-zinc-800 dark:text-zinc-200">
              {selectedProject?.code ?? "N/A"}
            </span>
            <h1 className="truncate text-2xl font-bold tracking-tight text-zinc-950 dark:text-zinc-50 md:text-3xl">
              {selectedProject?.name ?? "Select a project"}
            </h1>
          </div>
          <p className="mt-3 max-w-2xl text-sm leading-6 text-zinc-600 dark:text-zinc-300">
            A compact view of project health with issue mix, priority spread, and execution load.
          </p>
        </div>

        <div className="flex items-center justify-between gap-3 md:min-w-[260px] md:flex-col md:items-end">
          <label className="flex items-center gap-3 rounded-2xl border border-zinc-200 bg-zinc-50/80 px-3 py-2 text-sm text-zinc-700 dark:border-zinc-700 dark:bg-zinc-800/60 dark:text-zinc-200">
            <span className="font-medium">My issues only</span>
            <span
              className={`relative inline-flex h-6 w-11 items-center rounded-full transition ${showCurrentUserOnly ? "bg-sky-600" : "bg-zinc-300 dark:bg-zinc-600"}`}
            >
              <input
                type="checkbox"
                className="peer sr-only"
                checked={showCurrentUserOnly}
                onChange={handleToggleChange}
                disabled={loading}
              />
              <span
                className={`ml-0.5 h-5 w-5 rounded-full bg-white shadow-sm transition ${showCurrentUserOnly ? "translate-x-5" : "translate-x-0"}`}
              />
            </span>
          </label>

          <button
            type="button"
            aria-label={isExpanded ? "Collapse analytics" : "Expand analytics"}
            aria-expanded={isExpanded}
            onClick={onToggleExpanded}
            className="inline-flex h-11 w-11 shrink-0 items-center justify-center rounded-2xl border border-zinc-300/90 bg-white/90 text-zinc-700 shadow-sm transition hover:-translate-y-0.5 hover:bg-zinc-50 focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-sky-500 dark:border-zinc-600 dark:bg-zinc-800/90 dark:text-zinc-200 dark:hover:bg-zinc-800"
          >
            <svg
              viewBox="0 0 20 20"
              fill="none"
              className={`h-5 w-5 transition-transform ${isExpanded ? "rotate-90" : "rotate-0"}`}
              role="img"
              aria-label={isExpanded ? "Collapse section" : "Expand section"}
            >
              <path
                d="M7 4L13 10L7 16"
                stroke="currentColor"
                strokeWidth="1.8"
                strokeLinecap="round"
                strokeLinejoin="round"
              />
            </svg>
          </button>
        </div>
      </div>

      <div className="relative mt-5 flex flex-col gap-3 border-t border-zinc-200/90 pt-4 dark:border-zinc-700 md:flex-row md:items-center md:justify-between">
        <label className="flex items-center gap-3 text-sm text-zinc-600 dark:text-zinc-300">
          <span className="whitespace-nowrap font-medium">Project view</span>
          <select
            value={selectedProjectId}
            onChange={handleProjectChange}
            disabled={loading}
            className="min-w-56 rounded-2xl border border-zinc-300 bg-white px-4 py-2.5 text-sm text-zinc-800 shadow-sm focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-sky-500 disabled:opacity-70 dark:border-zinc-600 dark:bg-zinc-800 dark:text-zinc-100"
          >
            {projectOptions.map((project) => (
              <option key={project.id} value={project.id}>
                {project.code} - {project.name}
              </option>
            ))}
          </select>
        </label>
      </div>
    </header>
  );
}
