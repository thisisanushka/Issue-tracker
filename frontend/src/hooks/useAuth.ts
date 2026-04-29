import { useShallow } from "zustand/shallow";
import { useAuthStore } from "../store/authStore";

export function useAuth() {
  return useAuthStore(
    useShallow((s) => ({
      user: s.user,
      loading: s.loading,
      error: s.error,
      isAuthenticated: s.isAuthenticated,
      login: s.login,
      register: s.register,
      fetchCurrentUser: s.fetchCurrentUser,
      logout: s.logout,
      clearAuth: s.clearAuth,
      clearError: s.clearError,
    })),
  );
}
