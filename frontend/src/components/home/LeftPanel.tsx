import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { addProjectMember } from "../../api/project";
import { searchUsers, type UserSearchResult } from "../../api/user";
import { getApiErrorMessage } from "../../lib/api";
import type { ProjectListItem } from "../../types/project";

type LeftPanelProps = {
  projects: ProjectListItem[];
  selectedProjectId: string | null;
  onSelectProject: (id: string) => void;
  loadingProjects: boolean;
  canAddMembers: boolean;
};

export function LeftPanel({
  projects,
  selectedProjectId,
  onSelectProject,
  loadingProjects,
  canAddMembers,
}: Readonly<LeftPanelProps>) {
  const navigate = useNavigate();

  // ── Add Member modal state ──────────────────────────────────────────────
  const [modalOpen, setModalOpen] = useState(false);
  const [searchQuery, setSearchQuery] = useState("");
  const [searchResults, setSearchResults] = useState<UserSearchResult[]>([]);
  const [searching, setSearching] = useState(false);
  const [addingId, setAddingId] = useState<string | null>(null);
  const [addError, setAddError] = useState<string | null>(null);
  const [addSuccess, setAddSuccess] = useState<string | null>(null);

  async function handleSearchInput(q: string) {
    setSearchQuery(q);
    setAddError(null);
    setAddSuccess(null);
    if (!q.trim()) {
      setSearchResults([]);
      return;
    }
    setSearching(true);
    try {
      const results = await searchUsers(q.trim());
      setSearchResults(results);
    } catch {
      setSearchResults([]);
    } finally {
      setSearching(false);
    }
  }

  async function handleAddMember(user: UserSearchResult) {
    if (!selectedProjectId || !canAddMembers) return;
    setAddingId(user.id);
    setAddError(null);
    setAddSuccess(null);
    try {
      await addProjectMember(selectedProjectId, {
        user_id: user.id,
        username: user.username,
        user_email: user.email,
      });
      setAddSuccess(`${user.username} added to project.`);
      setSearchResults((prev) => prev.filter((r) => r.id !== user.id));
    } catch (e) {
      setAddError(getApiErrorMessage(e));
    } finally {
      setAddingId(null);
    }
  }

  function closeModal() {
    setModalOpen(false);
    setSearchQuery("");
    setSearchResults([]);
    setAddError(null);
    setAddSuccess(null);
  }

  return (
    <aside className="flex h-full w-full flex-col bg-zinc-50 dark:bg-zinc-900 overflow-hidden">
      {/* Projects header */}
      <div className="flex items-center justify-between px-4 py-3 text-xs font-semibold uppercase tracking-wider text-zinc-500 dark:text-zinc-400">
        <span>Projects</span>
        {loadingProjects && (
          <span className="h-3 w-3 animate-spin rounded-full border border-zinc-400 border-t-transparent" />
        )}
      </div>

      {/* Project list */}
      <nav className="flex-1 overflow-y-auto px-2 pb-2">
        {!loadingProjects && projects.length === 0 && (
          <p className="px-2 py-3 text-xs text-zinc-500 dark:text-zinc-500">No projects yet.</p>
        )}
        {projects.map((project) => {
          const isActive = project.project_id === selectedProjectId;
          // Derive short code: first segment before the dash, e.g. "LIN" from "LIN-1"
          const code =
            project.project_id.split("-")[0] ?? project.project_id.slice(0, 3).toUpperCase();
          return (
            <button
              key={project.project_id}
              type="button"
              onClick={() => onSelectProject(project.project_id)}
              className={[
                "group flex w-full items-center gap-2.5 rounded-lg px-2.5 py-2 text-left text-sm transition-colors",
                isActive
                  ? "bg-sky-50 dark:bg-sky-900/30"
                  : "hover:bg-zinc-100 dark:hover:bg-zinc-800",
              ].join(" ")}
            >
              {/* Project code badge */}
              <span
                className={[
                  "shrink-0 rounded-md px-1.5 py-0.5 font-mono text-[10px] font-bold tracking-wide",
                  isActive
                    ? "bg-sky-600 text-white"
                    : "bg-zinc-200 text-zinc-500 group-hover:bg-zinc-300 dark:bg-zinc-700 dark:text-zinc-400 dark:group-hover:bg-zinc-600",
                ].join(" ")}
              >
                {code}
              </span>
              {/* Title */}
              <span
                className={[
                  "min-w-0 flex-1 truncate font-medium",
                  isActive
                    ? "font-semibold text-sky-700 dark:text-sky-300"
                    : "text-zinc-700 dark:text-zinc-300",
                ].join(" ")}
              >
                {project.title}
              </span>
              {/* Issue count */}
              <span
                className={[
                  "shrink-0 rounded-full px-1.5 py-0.5 text-[10px] font-semibold",
                  isActive
                    ? "bg-sky-200 text-sky-700 dark:bg-sky-800 dark:text-sky-300"
                    : "bg-zinc-200 text-zinc-500 dark:bg-zinc-700 dark:text-zinc-400",
                ].join(" ")}
              >
                {project.total_issues}
              </span>
            </button>
          );
        })}
      </nav>

      {/* Action buttons */}
      <div className="border-t border-zinc-200 px-3 py-3 dark:border-zinc-800">
        <button
          type="button"
          onClick={() => navigate("/projects/create")}
          className="mb-2 flex w-full items-center gap-2 rounded-lg px-3 py-2 text-sm font-medium text-zinc-700 transition-colors hover:bg-zinc-100 dark:text-zinc-300 dark:hover:bg-zinc-800"
        >
          <svg
            className="h-4 w-4 shrink-0"
            fill="none"
            stroke="currentColor"
            strokeWidth={2}
            viewBox="0 0 24 24"
          >
            <title>New project</title>
            <path strokeLinecap="round" strokeLinejoin="round" d="M12 4v16m8-8H4" />
          </svg>
          New Project
        </button>
        <button
          type="button"
          onClick={() => {
            if (selectedProjectId) {
              navigate(`/projects/${encodeURIComponent(selectedProjectId)}/issues/create`);
            } else {
              navigate("/issues/create");
            }
          }}
          className="flex w-full items-center gap-2 rounded-lg px-3 py-2 text-sm font-medium text-zinc-700 transition-colors hover:bg-zinc-100 dark:text-zinc-300 dark:hover:bg-zinc-800"
        >
          <svg
            className="h-4 w-4 shrink-0"
            fill="none"
            stroke="currentColor"
            strokeWidth={2}
            viewBox="0 0 24 24"
          >
            <title>New issue</title>
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              d="M9 12h6m-3-3v6M5 12a7 7 0 1114 0A7 7 0 015 12z"
            />
          </svg>
          New Issue
        </button>
        {selectedProjectId && canAddMembers && (
          <button
            type="button"
            onClick={() => setModalOpen(true)}
            className="flex w-full items-center gap-2 rounded-lg px-3 py-2 text-sm font-medium text-zinc-700 transition-colors hover:bg-zinc-100 dark:text-zinc-300 dark:hover:bg-zinc-800"
          >
            <svg
              className="h-4 w-4 shrink-0"
              fill="none"
              stroke="currentColor"
              strokeWidth={2}
              viewBox="0 0 24 24"
            >
              <title>Add member</title>
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                d="M18 9v3m0 0v3m0-3h3m-3 0h-3m-2-5a4 4 0 11-8 0 4 4 0 018 0zM3 20a6 6 0 0112 0v1H3v-1z"
              />
            </svg>
            Add Member
          </button>
        )}
      </div>

      {/* ── Add Member modal ─────────────────────────────────────────────── */}
      {modalOpen && (
        <dialog
          open
          aria-label="Add Member"
          className="fixed inset-0 z-50 m-0 flex h-full w-full items-center justify-center bg-transparent p-0"
        >
          {/* Backdrop */}
          <button
            type="button"
            className="absolute inset-0 cursor-default bg-black/40"
            onClick={closeModal}
            aria-label="Close modal"
            tabIndex={-1}
          />
          {/* Modal content */}
          <div className="relative z-10 w-80 rounded-xl bg-white p-4 shadow-xl dark:bg-zinc-900">
            <div className="mb-3 flex items-center justify-between">
              <h2 className="text-sm font-semibold text-zinc-800 dark:text-zinc-100">Add Member</h2>
              <button
                type="button"
                onClick={closeModal}
                className="text-zinc-400 hover:text-zinc-600 dark:hover:text-zinc-200"
                aria-label="Close"
              >
                <svg
                  className="h-4 w-4"
                  fill="none"
                  stroke="currentColor"
                  strokeWidth={2}
                  viewBox="0 0 24 24"
                >
                  <title>Close</title>
                  <path strokeLinecap="round" strokeLinejoin="round" d="M6 18L18 6M6 6l12 12" />
                </svg>
              </button>
            </div>

            <input
              type="text"
              value={searchQuery}
              onChange={(e) => handleSearchInput(e.target.value)}
              placeholder="Search by username…"
              className="w-full rounded-lg border border-zinc-200 px-3 py-2 text-sm outline-none focus:border-sky-400 focus:ring-1 focus:ring-sky-400 dark:border-zinc-700 dark:bg-zinc-800 dark:text-zinc-100 dark:placeholder-zinc-500"
              // eslint-disable-next-line jsx-a11y/no-autofocus
              autoFocus
            />

            {searching && <p className="mt-2 text-xs text-zinc-400">Searching…</p>}
            {addError && <p className="mt-2 text-xs text-red-500 dark:text-red-400">{addError}</p>}
            {addSuccess && (
              <p className="mt-2 text-xs text-green-600 dark:text-green-400">{addSuccess}</p>
            )}

            {searchResults.length > 0 && (
              <ul className="mt-2 max-h-48 divide-y divide-zinc-100 overflow-y-auto dark:divide-zinc-800">
                {searchResults.map((user) => (
                  <li key={user.id} className="flex items-center justify-between py-2">
                    <div className="min-w-0">
                      <p className="truncate text-sm font-medium text-zinc-800 dark:text-zinc-200">
                        {user.username}
                      </p>
                      <p className="truncate text-xs text-zinc-400">{user.email}</p>
                    </div>
                    <button
                      type="button"
                      disabled={addingId === user.id}
                      onClick={() => handleAddMember(user)}
                      className="ml-3 shrink-0 rounded-md bg-sky-600 px-2.5 py-1 text-xs font-semibold text-white transition-colors hover:bg-sky-700 disabled:opacity-50"
                    >
                      {addingId === user.id ? "Adding…" : "Add"}
                    </button>
                  </li>
                ))}
              </ul>
            )}

            {!searching && searchQuery.trim() !== "" && searchResults.length === 0 && !addError && (
              <p className="mt-2 text-xs text-zinc-400">No users found.</p>
            )}
          </div>
        </dialog>
      )}
    </aside>
  );
}
