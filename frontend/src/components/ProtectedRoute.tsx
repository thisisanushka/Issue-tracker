import { useEffect, useState } from "react";
import { Navigate, Outlet } from "react-router-dom";
import { useAuthStore } from "../store/authStore";

export function ProtectedRoute() {
  const user = useAuthStore((s) => s.user);
  const fetchCurrentUser = useAuthStore((s) => s.fetchCurrentUser);
  const [checked, setChecked] = useState(false);

  useEffect(() => {
    void fetchCurrentUser({ silent: true }).finally(() => {
      setChecked(true);
    });
  }, [fetchCurrentUser]);

  if (!checked) {
    return (
      <div
        className="flex min-h-[50vh] flex-col items-center justify-center gap-2"
        role="status"
        aria-live="polite"
      >
        <span className="sr-only">Loading</span>
        <div
          className="size-10 animate-spin rounded-full border-2 border-sky-600 border-t-transparent dark:border-sky-400"
          aria-hidden
        />
      </div>
    );
  }

  if (!user) {
    return <Navigate to="/login" replace />;
  }

  return <Outlet />;
}
