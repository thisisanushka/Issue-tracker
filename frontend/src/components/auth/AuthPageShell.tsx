import type { ReactNode } from "react";
import { getBrandWordmark } from "../../lib/env";
import { AppLogo } from "../AppLogo";

type AuthPageShellProps = {
  /** One line under the app name, e.g. "Sign in to continue". */
  subtitle: string;
  children: ReactNode;
};

export function AuthPageShell({ subtitle, children }: AuthPageShellProps) {
  const wordmark = getBrandWordmark();

  return (
    <div className="flex min-h-screen flex-col bg-background md:flex-row">
      {/* Mobile brand strip */}
      <header className="border-b border-border bg-card px-6 py-5 md:hidden">
        <div className="mx-auto flex max-w-sm items-center gap-2.5 text-foreground">
          <AppLogo className="h-9 w-9 shrink-0" />
          <div className="min-w-0">
            <p className="truncate text-sm font-medium tracking-tight">{wordmark}</p>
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
        <div className="relative flex flex-col items-center gap-5 px-12 text-center text-foreground">
          <div className="flex items-center gap-2.5">
            <AppLogo className="h-9 w-9 shrink-0" />
            <span className="text-sm font-medium tracking-tight">{wordmark}</span>
          </div>
          <p className="max-w-sm text-sm leading-relaxed text-muted-foreground">{subtitle}</p>
        </div>
      </aside>

      {/* Form half */}
      <main className="flex w-full flex-1 flex-col justify-center px-6 py-10 md:w-1/2 md:py-12">
        <div className="mx-auto w-full max-w-sm">{children}</div>
      </main>
    </div>
  );
}
