import { Link } from "react-router-dom";
import { useSessionBootstrap } from "../hooks/useSessionBootstrap";
import { getAppName } from "../lib/env";

export function Home() {
  const { bootstrapping } = useSessionBootstrap();

  if (bootstrapping) {
    return (
      <div
        className="flex min-h-[60vh] flex-col items-center justify-center gap-4"
        role="status"
        aria-live="polite"
      >
        <span className="sr-only">Checking your session</span>
        <div
          className="size-10 animate-spin rounded-full border-2 border-sky-600 border-t-transparent dark:border-sky-400"
          aria-hidden
        />
        <p className="text-sm text-zinc-600 dark:text-zinc-400">Checking your session…</p>
      </div>
    );
  }

  return (
    <div className="mx-auto flex max-w-lg flex-col gap-6 py-16 text-center">
      <h1 className="text-3xl font-bold tracking-tight text-zinc-900 dark:text-zinc-50">
        {getAppName()}
      </h1>
      <p className="text-zinc-600 dark:text-zinc-400">
        Track issues with your team. Sign in to open your workspace.
      </p>
      <div className="flex flex-wrap justify-center gap-3">
        <Link
          to="/login"
          className="rounded-lg bg-sky-600 px-5 py-2.5 text-sm font-semibold text-white hover:bg-sky-700 focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-sky-500 dark:bg-sky-500 dark:hover:bg-sky-600"
        >
          Sign in
        </Link>
      </div>
    </div>
  );
}
