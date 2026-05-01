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
          className="size-10 animate-spin rounded-full border-2 border-primary border-t-transparent"
          aria-hidden
        />
        <p className="text-sm text-muted-foreground">Checking your session…</p>
      </div>
    );
  }

  return (
    <div className="mx-auto flex max-w-lg flex-col gap-6 py-16 text-center">
      <h1 className="text-3xl font-bold tracking-tight text-foreground">{getAppName()}</h1>
      <p className="text-muted-foreground">
        Track issues with your team. Sign in to open your workspace.
      </p>
      <div className="flex flex-wrap justify-center gap-3">
        <Link
          to="/login"
          className="rounded-lg bg-primary px-5 py-2.5 text-sm font-semibold text-primary-foreground shadow-sm hover:brightness-110 focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-ring"
        >
          Sign in
        </Link>
        <Link
          to="/register"
          className="rounded-lg border border-border bg-secondary px-5 py-2.5 text-sm font-semibold text-secondary-foreground shadow-sm hover:bg-muted focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-ring"
        >
          Create account
        </Link>
      </div>
    </div>
  );
}
