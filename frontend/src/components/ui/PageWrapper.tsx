import clsx from "clsx";
import type { ReactNode } from "react";

export type PageWrapperProps = {
  children: ReactNode;
  className?: string;
};

/**
 * Centered page shell: max width, horizontal padding, vertical rhythm.
 */
export function PageWrapper({ children, className }: PageWrapperProps) {
  return (
    <div className={clsx("mx-auto w-full max-w-3xl px-4 py-10 sm:px-6 sm:py-12", className)}>
      {children}
    </div>
  );
}
