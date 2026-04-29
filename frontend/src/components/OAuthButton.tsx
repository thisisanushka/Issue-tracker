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
        "inline-flex w-full items-center justify-center gap-2 rounded-lg border border-zinc-300 bg-white px-4 py-2.5 text-sm font-semibold text-zinc-800 shadow-sm transition",
        "hover:bg-zinc-50 focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-sky-500",
        "dark:border-zinc-600 dark:bg-zinc-800 dark:text-zinc-100 dark:hover:bg-zinc-700",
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
