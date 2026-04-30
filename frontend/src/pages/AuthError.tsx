import { Link, useSearchParams } from "react-router-dom";
import { getAppName } from "../lib/env";

function humanizeError(raw: string): string {
  const trimmed = raw.trim();
  if (!trimmed) {
    return "Sign-in could not be completed. Please try again.";
  }
  if (trimmed.length > 240) {
    return `${trimmed.slice(0, 240)}…`;
  }
  return trimmed;
}

export function AuthError() {
  const [params] = useSearchParams();
  const raw = params.get("error") ?? "";
  let decoded = raw;
  try {
    decoded = decodeURIComponent(raw);
  } catch {
    decoded = raw;
  }
  const message = humanizeError(decoded);

  return (
    <div className="mx-auto flex max-w-md flex-col gap-6 py-16">
      <div>
        <h1 className="text-2xl font-bold text-zinc-900 dark:text-zinc-50">{getAppName()}</h1>
        <p className="mt-1 text-sm text-zinc-500 dark:text-zinc-400">Sign-in error</p>
      </div>
      <div
        role="alert"
        className="rounded-lg border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-900 dark:border-red-900 dark:bg-red-950/40 dark:text-red-100"
      >
        {message}
      </div>
      <Link
        to="/login"
        className="text-center text-sm font-semibold text-sky-700 hover:text-sky-800 dark:text-sky-300 dark:hover:text-sky-200"
      >
        Back to sign in
      </Link>
    </div>
  );
}
