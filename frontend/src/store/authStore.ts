import { create } from "zustand";
import { type AuthUser, postLogout, postSignIn, postSignUp } from "../api/auth";
import { getMe } from "../api/user";
import { getApiErrorMessage } from "../lib/api";

type AuthState = {
  user: AuthUser | null;
  loading: boolean;
  error: string | null;
  isAuthenticated: boolean;
  login: (email: string, password: string) => Promise<void>;
  register: (email: string, password: string, username: string) => Promise<void>;
  fetchCurrentUser: (opts?: { silent?: boolean }) => Promise<void>;
  logout: () => Promise<void>;
  /** Clears local auth state only (no HTTP). Used when refresh fails. */
  clearAuth: () => void;
  clearError: () => void;
};

export const useAuthStore = create<AuthState>((set) => ({
  user: null,
  loading: false,
  error: null,
  isAuthenticated: false,

  clearError: () => set({ error: null }),

  clearAuth: () =>
    set({
      user: null,
      isAuthenticated: false,
      loading: false,
      error: null,
    }),

  login: async (email: string, password: string) => {
    set({ loading: true, error: null });
    try {
      const user = await postSignIn(email, password);
      set({
        user,
        isAuthenticated: true,
        loading: false,
        error: null,
      });
    } catch (e) {
      set({
        user: null,
        isAuthenticated: false,
        loading: false,
        error: getApiErrorMessage(e),
      });
      throw e;
    }
  },

  register: async (email: string, password: string, username: string) => {
    set({ loading: true, error: null });
    try {
      const user = await postSignUp(email, password, username);
      set({
        user,
        isAuthenticated: true,
        loading: false,
        error: null,
      });
    } catch (e) {
      set({
        user: null,
        isAuthenticated: false,
        loading: false,
        error: getApiErrorMessage(e),
      });
      throw e;
    }
  },

  fetchCurrentUser: async (opts?: { silent?: boolean }) => {
    const silent = opts?.silent === true;
    if (!silent) {
      set({ loading: true, error: null });
    }
    try {
      const user = await getMe();
      set({
        user,
        isAuthenticated: true,
        error: null,
        ...(silent ? {} : { loading: false }),
      });
    } catch {
      set({
        user: null,
        isAuthenticated: false,
        error: null,
        ...(silent ? {} : { loading: false }),
      });
    }
  },

  logout: async () => {
    set({ loading: true, error: null });
    try {
      await postLogout();
    } catch {
      // Still clear local session; cookies may already be invalid.
    } finally {
      set({
        user: null,
        isAuthenticated: false,
        loading: false,
        error: null,
      });
    }
  },
}));
