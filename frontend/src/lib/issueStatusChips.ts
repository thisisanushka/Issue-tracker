/** Tailwind class bundles for issue status pills (shared list + detail UI). */
export const STATUS_CHIP: Record<string, string> = {
  TODO: "bg-zinc-100 text-zinc-600 dark:bg-zinc-800 dark:text-zinc-400",
  IN_PROGRESS: "bg-blue-100 text-blue-700 dark:bg-blue-900/40 dark:text-blue-300",
  IN_REVIEW: "bg-purple-100 text-purple-700 dark:bg-purple-900/40 dark:text-purple-300",
  BLOCKED: "bg-red-100 text-red-700 dark:bg-red-900/40 dark:text-red-300",
  FAILED: "bg-red-100 text-red-700 dark:bg-red-900/40 dark:text-red-300",
  OVERDUE: "bg-orange-100 text-orange-700 dark:bg-orange-900/40 dark:text-orange-300",
  SUCCESS: "bg-green-100 text-green-700 dark:bg-green-900/40 dark:text-green-300",
  OBSOLETE: "bg-zinc-100 text-zinc-500 dark:bg-zinc-800 dark:text-zinc-500",
};
