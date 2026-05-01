import type { ReactNode } from "react";
import { getAppName } from "../../lib/env";

type AuthPageShellProps = {
  /** One line under the app name, e.g. "Sign in to continue". */
  subtitle: string;
  children: ReactNode;
};

export function AuthPageShell({ subtitle, children }: AuthPageShellProps) {
  const appName = getAppName();
  const monogram = appName.trim().slice(0, 1).toUpperCase() || "?";

  return (
    <div className="flex min-h-screen flex-col bg-background md:flex-row">
      {/* Mobile brand strip */}
      <header className="border-b border-border bg-card px-6 py-5 md:hidden">
        <div className="mx-auto flex max-w-sm items-center gap-3">
          <div
            className="flex size-10 shrink-0 items-center justify-center rounded-xl bg-primary/15 text-sm font-bold tracking-tight text-primary"
            aria-hidden
          >
            {monogram}
          </div>
          <div className="min-w-0">
            <p className="truncate text-base font-semibold tracking-tight text-foreground">
              {appName}
            </p>
            <p className="truncate text-sm text-muted-foreground">{subtitle}</p>
          </div>
        </div>
      </header>

      {/* Desktop brand half */}
      <aside
        className="relative hidden w-1/2 flex-col items-center justify-center overflow-hidden border-r border-border bg-card md:flex"
        aria-hidden
      >
        <div className="pointer-events-none absolute inset-0 bg-gradient-to-br from-primary/10 via-transparent to-transparent" />
        <div className="relative flex flex-col items-center gap-6 px-12 text-center">
          <div className="flex size-20 items-center justify-center rounded-2xl bg-primary/15 text-3xl font-bold tracking-tight text-primary shadow-sm">
            {monogram}
          </div>
          <div>
            <h1 className="text-3xl font-semibold tracking-tight text-foreground">{appName}</h1>
            <p className="mt-2 max-w-sm text-sm leading-relaxed text-muted-foreground">
              {subtitle}
            </p>
          </div>
        </div>
      </aside>

      {/* Form half */}
      <main className="flex w-full flex-1 flex-col justify-center px-6 py-10 md:w-1/2 md:py-12">
        <div className="mx-auto w-full max-w-sm">{children}</div>
      </main>
    </div>
  );
}
