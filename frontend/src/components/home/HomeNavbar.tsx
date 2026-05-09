import { useEffect, useRef, useState } from "react";
import { useNavigate } from "react-router-dom";
import { useShallow } from "zustand/shallow";
import { resolveIssueProjectLocation } from "../../api/issue";
import {
  fetchLatestNotifications,
  formatNotificationEvent,
  type NotificationItem,
  notificationTitle,
} from "../../api/notifications";
import { useSearch } from "../../hooks/useSearch";
import { getBrandWordmark } from "../../lib/env";
import { useAuthStore } from "../../store/authStore";
import { useProjectStore } from "../../store/projectStore";
import { AppLogo } from "../AppLogo";

type HomeNavbarProps = {
  onProfileClick: () => void;
  /** Select this project on the home dashboard (issue list for that project). */
  onOpenProject?: (projectId: string) => void;
  /** Open split view: list + issue detail for this project/issue. */
  onOpenIssue?: (projectId: string, issueId: string) => void;
};

function normalizeIssueKey(issueKey: string): string {
  let normalized = issueKey.trim();
  for (const dash of ["\u2011", "\u2010", "\u2212"]) {
    normalized = normalized.replaceAll(dash, "-");
  }
  return normalized;
}

function deriveProjectIdFromIssueKey(issueKey: string): string {
  const normalized = normalizeIssueKey(issueKey);
  const lastDash = normalized.lastIndexOf("-");
  if (lastDash <= 0) return "";
  const suffix = normalized.slice(lastDash + 1);
  if (!/^\d+$/.test(suffix)) return "";
  return normalized.slice(0, lastDash);
}

export function HomeNavbar({
  onProfileClick,
  onOpenProject,
  onOpenIssue,
}: Readonly<HomeNavbarProps>) {
  const navigate = useNavigate();
  const { user, logout } = useAuthStore(useShallow((s) => ({ user: s.user, logout: s.logout })));

  const [dropdownOpen, setDropdownOpen] = useState(false);
  const [notifOpen, setNotifOpen] = useState(false);
  const [notifLoading, setNotifLoading] = useState(false);
  const [notifications, setNotifications] = useState<NotificationItem[]>([]);
  const [notifError, setNotifError] = useState<string | null>(null);
  const { query, setQuery, results, loading, clear } = useSearch();
  const [mineOnly, setMineOnly] = useState(false);
  const projects = useProjectStore((s) => s.projects);
  const searchRef = useRef<HTMLDivElement>(null);
  const initials = user?.username ? user.username.slice(0, 2).toUpperCase() : "??";

  const filteredResults = mineOnly
    ? results.filter((r) => {
        if (r.type === "project") return r.id in projects;
        if (r.type === "issue") {
          if (!r.project_id) return false;
          return r.project_id in projects;
        }
        return false;
      })
    : results;

  const [resolvingSearchIssueId, setResolvingSearchIssueId] = useState<string | null>(null);
  /** Avoid duplicate concurrent `/project/issue/.../location` calls (Strict Mode / rapid clicks). */
  const searchResolveInFlight = useRef<Set<string>>(new Set());

  useEffect(() => {
    if (!notifOpen) {
      return;
    }
    let cancelled = false;
    setNotifLoading(true);
    setNotifError(null);
    void fetchLatestNotifications(40)
      .then((list) => {
        if (!cancelled) {
          setNotifications(list);
        }
      })
      .catch(() => {
        if (!cancelled) {
          setNotifError("Could not load notifications.");
          setNotifications([]);
        }
      })
      .finally(() => {
        if (!cancelled) {
          setNotifLoading(false);
        }
      });
    return () => {
      cancelled = true;
    };
  }, [notifOpen]);

  async function handleLogout() {
    setDropdownOpen(false);
    setNotifOpen(false);
    await logout();
    navigate("/login", { replace: true });
  }

  function handleProfile() {
    setDropdownOpen(false);
    setNotifOpen(false);
    onProfileClick();
  }

  function toggleNotifications() {
    setDropdownOpen(false);
    setNotifOpen((o) => !o);
  }

  function handleClear() {
    clear();
    setMineOnly(false);
  }

  function handleNotificationNavigate(n: NotificationItem) {
    setNotifOpen(false);
    if (n.project_id && n.issue_id && onOpenIssue) {
      onOpenIssue(n.project_id, n.issue_id);
      return;
    }
    if (n.project_id && onOpenProject) {
      onOpenProject(n.project_id);
      return;
    }
    if (n.project_id) {
      navigate(`/home?project=${encodeURIComponent(n.project_id)}`, { replace: true });
    }
  }

  return (
    <header className="flex h-14 shrink-0 items-center gap-3 border-b border-zinc-200 bg-white px-4 dark:border-zinc-800 dark:bg-zinc-950">
      {/* Brand */}
      <div className="mr-2 flex shrink-0 items-center gap-2.5 text-zinc-900 dark:text-zinc-100">
        <AppLogo className="h-9 w-9 shrink-0" />
        <span className="text-sm font-medium tracking-tight">{getBrandWordmark()}</span>
      </div>

      {/* Search bar */}
      <div className="flex flex-1 items-center">
        <div ref={searchRef} className="relative w-full max-w-xs">
          <svg
            className="pointer-events-none absolute left-3 top-1/2 h-3.5 w-3.5 -translate-y-1/2 text-zinc-400"
            fill="none"
            stroke="currentColor"
            strokeWidth={2}
            viewBox="0 0 24 24"
          >
            <title>Search</title>
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              d="M21 21l-4.35-4.35M17 11A6 6 0 115 11a6 6 0 0112 0z"
            />
          </svg>
          <input
            type="search"
            placeholder="Search issues…"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            onKeyDown={(e) => {
              if (e.key === "Escape") handleClear();
            }}
            className="w-full rounded-md border border-zinc-200 bg-zinc-50 py-1.5 pl-8 pr-14 text-sm text-zinc-700 placeholder-zinc-400 outline-none transition focus:border-sky-400 focus:ring-1 focus:ring-sky-400 dark:border-zinc-700 dark:bg-zinc-900 dark:text-zinc-300 dark:placeholder-zinc-600"
          />
          <button
            type="button"
            onClick={() => setMineOnly((v) => !v)}
            className={`absolute right-2 top-1/2 -translate-y-1/2 rounded-full px-2 py-0.5 text-[10px] font-semibold uppercase tracking-wide transition-colors ${
              mineOnly
                ? "bg-sky-100 text-sky-700 dark:bg-sky-900/40 dark:text-sky-300"
                : "bg-zinc-100 text-zinc-400 hover:bg-zinc-200 dark:bg-zinc-800 dark:text-zinc-500 dark:hover:bg-zinc-700"
            }`}
          >
            Mine
          </button>

          {/* Results dropdown */}
          {query.trim() && (
            <>
              <button
                type="button"
                className="fixed inset-0 z-10 cursor-default border-0 bg-transparent p-0"
                onClick={handleClear}
                aria-label="Close search"
              />
              <div className="absolute left-0 z-20 mt-1 w-80 rounded-xl border border-zinc-200 bg-white shadow-lg dark:border-zinc-700 dark:bg-zinc-900">
                {mineOnly && (
                  <div className="border-b border-zinc-100 px-3 py-1.5 dark:border-zinc-800">
                    <span className="text-[10px] font-medium text-sky-600 dark:text-sky-400">
                      Showing your projects only
                    </span>
                  </div>
                )}
                {loading && (
                  <p className="px-4 py-3 text-xs text-zinc-500 dark:text-zinc-400">Searching…</p>
                )}
                {!loading && filteredResults.length === 0 && (
                  <p className="px-4 py-3 text-xs text-zinc-500 dark:text-zinc-400">No results</p>
                )}
                <div className="max-h-[22rem] overflow-y-auto py-1">
                  {!loading &&
                    filteredResults.map((result) => (
                      <button
                        key={`${result.type ?? "item"}-${result.id}`}
                        type="button"
                        disabled={
                          result.type === "issue" &&
                          resolvingSearchIssueId === normalizeIssueKey(result.id)
                        }
                        onClick={() => {
                          if (result.type === "project") {
                            handleClear();
                            if (onOpenProject) {
                              onOpenProject(result.id);
                            } else {
                              navigate(`/home?project=${encodeURIComponent(result.id)}`, {
                                replace: true,
                              });
                            }
                            return;
                          }
                          if (result.type !== "issue" || !result.id) {
                            handleClear();
                            navigate("/home", { replace: true });
                            return;
                          }

                          void (async () => {
                            const issueKey = normalizeIssueKey(result.id);
                            if (searchResolveInFlight.current.has(issueKey)) {
                              return;
                            }

                            let projectId = result.project_id?.trim() ?? "";
                            let openedIssueId = issueKey;
                            if (!projectId) {
                              searchResolveInFlight.current.add(issueKey);
                              setResolvingSearchIssueId(issueKey);
                              try {
                                const loc = await resolveIssueProjectLocation(issueKey);
                                projectId = loc.project_id.trim();
                                openedIssueId = normalizeIssueKey(loc.issue_id);
                              } catch {
                                projectId = deriveProjectIdFromIssueKey(issueKey);
                              } finally {
                                searchResolveInFlight.current.delete(issueKey);
                                setResolvingSearchIssueId(null);
                              }
                            }
                            if (!projectId) return;
                            handleClear();
                            if (onOpenIssue) {
                              onOpenIssue(projectId, openedIssueId);
                            } else {
                              navigate(
                                `/home?project=${encodeURIComponent(projectId)}&issue=${encodeURIComponent(openedIssueId)}`,
                                { replace: true },
                              );
                            }
                          })();
                        }}
                        className="flex w-full items-start gap-3 px-4 py-2.5 text-left transition-colors hover:bg-zinc-50 disabled:cursor-wait disabled:opacity-60 dark:hover:bg-zinc-800"
                      >
                        <span
                          className={`mt-0.5 shrink-0 rounded px-1.5 py-0.5 text-[10px] font-semibold uppercase tracking-wide ${
                            result.type === "project"
                              ? "bg-sky-100 text-sky-700 dark:bg-sky-900/40 dark:text-sky-300"
                              : "bg-amber-100 text-amber-700 dark:bg-amber-900/40 dark:text-amber-300"
                          }`}
                        >
                          {result.type ?? "item"}
                        </span>
                        <div className="min-w-0">
                          <p className="truncate text-sm font-medium text-zinc-800 dark:text-zinc-100">
                            {result.title ?? result.id}
                          </p>
                          {result.description && (
                            <p className="truncate text-xs text-zinc-500 dark:text-zinc-400">
                              {result.description}
                            </p>
                          )}
                        </div>
                      </button>
                    ))}
                </div>
              </div>
            </>
          )}
        </div>
      </div>

      {/* Right nav */}
      <nav className="flex items-center gap-2">
        {/* Notifications */}
        <div className="relative">
          <button
            type="button"
            onClick={toggleNotifications}
            className="flex h-8 w-8 items-center justify-center rounded-full border border-zinc-200 bg-white text-zinc-600 transition-colors hover:bg-zinc-50 dark:border-zinc-700 dark:bg-zinc-900 dark:text-zinc-300 dark:hover:bg-zinc-800"
            title="Notifications"
            aria-expanded={notifOpen}
          >
            <svg
              className="h-4 w-4"
              fill="none"
              stroke="currentColor"
              strokeWidth={2}
              viewBox="0 0 24 24"
            >
              <title>Notifications</title>
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                d="M15 17h5l-1.405-1.405A2.032 2.032 0 0118 14.158V11a6.002 6.002 0 00-4-5.659V5a2 2 0 10-4 0v.341C7.67 6.165 6 8.388 6 11v3.159c0 .538-.214 1.055-.595 1.436L4 17h5m6 0v1a3 3 0 11-6 0v-1m6 0H9"
              />
            </svg>
          </button>

          {notifOpen && (
            <>
              <button
                type="button"
                className="fixed inset-0 z-10 cursor-default border-0 bg-transparent p-0"
                onClick={() => setNotifOpen(false)}
                aria-label="Close notifications"
              />
              <div className="absolute right-0 z-20 mt-2 max-h-96 w-80 overflow-y-auto rounded-xl border border-zinc-200 bg-white shadow-lg dark:border-zinc-700 dark:bg-zinc-900">
                <div className="border-b border-zinc-100 px-4 py-2.5 dark:border-zinc-800">
                  <p className="text-xs font-semibold text-zinc-800 dark:text-zinc-100">
                    Notifications
                  </p>
                </div>
                {notifLoading && (
                  <p className="px-4 py-6 text-center text-xs text-zinc-500 dark:text-zinc-400">
                    Loading…
                  </p>
                )}
                {!notifLoading && notifError && (
                  <p className="px-4 py-6 text-center text-xs text-red-600 dark:text-red-400">
                    {notifError}
                  </p>
                )}
                {!notifLoading && !notifError && notifications.length === 0 && (
                  <p className="px-4 py-6 text-center text-xs text-zinc-500 dark:text-zinc-400">
                    No notifications yet.
                  </p>
                )}
                {!notifLoading &&
                  !notifError &&
                  notifications.map((n) => (
                    <button
                      key={n.id}
                      type="button"
                      onClick={() => handleNotificationNavigate(n)}
                      className="flex w-full flex-col gap-0.5 border-b border-zinc-50 px-4 py-3 text-left transition-colors last:border-b-0 hover:bg-zinc-50 dark:border-zinc-800 dark:hover:bg-zinc-800"
                    >
                      <span className="text-[10px] font-semibold uppercase tracking-wide text-zinc-400 dark:text-zinc-500">
                        {formatNotificationEvent(n.event_type)}
                      </span>
                      <span className="line-clamp-2 text-sm font-medium text-zinc-800 dark:text-zinc-100">
                        {notificationTitle(n)}
                      </span>
                      <span className="text-[11px] text-zinc-500 dark:text-zinc-400">
                        {new Date(n.created_at).toLocaleString(undefined, {
                          dateStyle: "medium",
                          timeStyle: "short",
                        })}
                        {n.delivery_status ? ` · ${n.delivery_status}` : ""}
                      </span>
                    </button>
                  ))}
              </div>
            </>
          )}
        </div>

        {/* Profile dropdown */}
        <div className="relative">
          <button
            type="button"
            onClick={() => {
              setNotifOpen(false);
              setDropdownOpen((o) => !o);
            }}
            className="flex h-8 w-8 items-center justify-center rounded-full bg-sky-100 text-xs font-bold text-sky-700 transition-colors hover:bg-sky-200 dark:bg-sky-900/40 dark:text-sky-300 dark:hover:bg-sky-900/60"
            title={user?.username ?? "Profile"}
          >
            {initials}
          </button>

          {dropdownOpen && (
            <>
              <button
                type="button"
                className="fixed inset-0 z-10 cursor-default border-0 bg-transparent p-0"
                onClick={() => setDropdownOpen(false)}
                aria-label="Close menu"
              />
              <div className="absolute right-0 z-20 mt-2 w-44 rounded-xl border border-zinc-200 bg-white py-1 shadow-lg dark:border-zinc-700 dark:bg-zinc-900">
                {user && (
                  <div className="border-b border-zinc-100 px-4 py-2.5 dark:border-zinc-800">
                    <p className="truncate text-xs font-semibold text-zinc-800 dark:text-zinc-100">
                      {user.username}
                    </p>
                    <p className="truncate text-[11px] text-zinc-500 dark:text-zinc-400">
                      {user.email}
                    </p>
                  </div>
                )}
                <button
                  type="button"
                  onClick={handleProfile}
                  className="flex w-full items-center gap-2 px-4 py-2 text-sm text-zinc-700 transition-colors hover:bg-zinc-50 dark:text-zinc-300 dark:hover:bg-zinc-800"
                >
                  <svg
                    className="h-4 w-4"
                    fill="none"
                    stroke="currentColor"
                    strokeWidth={2}
                    viewBox="0 0 24 24"
                  >
                    <title>Profile</title>
                    <path
                      strokeLinecap="round"
                      strokeLinejoin="round"
                      d="M5.121 17.804A9 9 0 1118.88 6.196M15 10a3 3 0 11-6 0 3 3 0 016 0z"
                    />
                  </svg>
                  View profile
                </button>
                <button
                  type="button"
                  onClick={() => {
                    void handleLogout();
                  }}
                  className="flex w-full items-center gap-2 px-4 py-2 text-sm text-red-600 transition-colors hover:bg-red-50 dark:text-red-400 dark:hover:bg-red-950/30"
                >
                  <svg
                    className="h-4 w-4"
                    fill="none"
                    stroke="currentColor"
                    strokeWidth={2}
                    viewBox="0 0 24 24"
                  >
                    <title>Sign out</title>
                    <path
                      strokeLinecap="round"
                      strokeLinejoin="round"
                      d="M17 16l4-4m0 0l-4-4m4 4H7m6 4v1a2 2 0 01-2 2H5a2 2 0 01-2-2V7a2 2 0 012-2h6a2 2 0 012 2v1"
                    />
                  </svg>
                  Sign out
                </button>
              </div>
            </>
          )}
        </div>
      </nav>
    </header>
  );
}
