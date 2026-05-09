import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { useAuthStore } from "../store/authStore";

type SessionBootstrapOptions = {
  enabled?: boolean;
};

/**
 * Loads the current session from cookies via GET /auth/me.
 * When authenticated, navigates to the dashboard (OAuth return to root or /auth/success).
 */
export function useSessionBootstrap(options?: SessionBootstrapOptions) {
  const navigate = useNavigate();
  const fetchCurrentUser = useAuthStore((s) => s.fetchCurrentUser);
  const enabled = options?.enabled ?? true;
  const [bootstrapping, setBootstrapping] = useState(enabled);

  useEffect(() => {
    if (!enabled) {
      setBootstrapping(false);
      return;
    }

    void (async () => {
      await fetchCurrentUser({ silent: true });
      setBootstrapping(false);
      if (useAuthStore.getState().user !== null) {
        navigate("/home", { replace: true });
      }
    })();
  }, [enabled, fetchCurrentUser, navigate]);

  return { bootstrapping };
}
