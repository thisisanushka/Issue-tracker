import { Navigate } from "react-router-dom";
import { useSessionBootstrap } from "../hooks/useSessionBootstrap";
import { useAuthStore } from "../store/authStore";

/**
 * Optional landing route if the backend redirects to `/auth/success` after OAuth.
 * Same session bootstrap as the home page (fetch `/auth/me`, then go to dashboard).
 */
export function AuthSuccess() {
  const { bootstrapping } = useSessionBootstrap();
  const user = useAuthStore((s) => s.user);

  if (bootstrapping) {
    return (
      <div
        className="flex min-h-[60vh] flex-col items-center justify-center gap-4"
        role="status"
        aria-live="polite"
      >
        <span className="sr-only">Completing sign-in</span>
        <div
          className="size-10 animate-spin rounded-full border-2 border-sky-600 border-t-transparent dark:border-sky-400"
          aria-hidden
        />
        <p className="text-sm text-zinc-600 dark:text-zinc-400">Completing sign-in…</p>
      </div>
    );
  }

  if (!user) {
    return <Navigate to="/login" replace />;
  }

  return null;
}
