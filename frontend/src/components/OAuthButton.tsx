import clsx from "clsx";
import type { ButtonHTMLAttributes } from "react";

export type OAuthButtonProps = {
  /** Full URL to start OAuth (from env). */
  loginUrl: string;
} & Omit<ButtonHTMLAttributes<HTMLButtonElement>, "onClick">;

export function OAuthButton({
  loginUrl,
  className,
  children,
  type = "button",
  ...props
}: OAuthButtonProps) {
  return (
    <button
      type={type}
      className={clsx(
        "inline-flex w-full items-center justify-center gap-2 rounded-lg border border-border bg-background px-4 py-2.5 text-sm font-semibold text-foreground shadow-sm transition",
        "hover:bg-muted focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-ring",
        "disabled:cursor-not-allowed disabled:opacity-60",
        className,
      )}
      onClick={() => {
        window.location.href = loginUrl;
      }}
      {...props}
    >
      {children}
    </button>
  );
}
