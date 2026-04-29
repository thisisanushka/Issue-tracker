import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { useAuthStore } from "../store/authStore";

/**
 * Loads the current session from cookies via GET /auth/me.
 * When authenticated, navigates to the dashboard (OAuth return to root or /auth/success).
 */
export function useSessionBootstrap() {
  const navigate = useNavigate();
  const fetchCurrentUser = useAuthStore((s) => s.fetchCurrentUser);
  const [bootstrapping, setBootstrapping] = useState(true);

  useEffect(() => {
    void (async () => {
      await fetchCurrentUser();
      setBootstrapping(false);
      if (useAuthStore.getState().user !== null) {
        navigate("/dashboard", { replace: true });
      }
    })();
  }, [fetchCurrentUser, navigate]);

  return { bootstrapping };
}
