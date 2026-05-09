import axios, { type AxiosError, type AxiosResponse } from "axios";
import { ApiError, getApiErrorMessage, refreshSession } from "./api";
import { getProjectApiBaseUrl } from "./env";

function normalizeBaseUrl(url: string): string {
  return url.replace(/\/$/, "");
}

/**
 * Optional Bearer token (e.g. mobile or non-HttpOnly flows).
 * HttpOnly `access_token` cookies are sent via `withCredentials` and are not readable here.
 */
let bearerTokenGetter: (() => string | null | undefined) | null = null;

export function setProjectApiBearerTokenGetter(
  getter: (() => string | null | undefined) | null,
): void {
  bearerTokenGetter = getter;
}

function readAccessTokenFromReadableCookie(): string | null {
  if (typeof document === "undefined") {
    return null;
  }
  const match = document.cookie.match(/(?:^|; )access_token=([^;]*)/);
  if (!match?.[1]) {
    return null;
  }
  try {
    return decodeURIComponent(match[1].trim());
  } catch {
    return null;
  }
}

export const projectApi = axios.create({
  baseURL: normalizeBaseUrl(getProjectApiBaseUrl()),
  withCredentials: true,
  headers: {
    "Content-Type": "application/json",
  },
});

projectApi.interceptors.request.use((config) => {
  if (typeof crypto !== "undefined" && typeof crypto.randomUUID === "function") {
    config.headers.set("X-Request-Id", crypto.randomUUID());
  }

  const fromGetter = bearerTokenGetter?.();
  const token =
    typeof fromGetter === "string" && fromGetter.trim() !== ""
      ? fromGetter.trim()
      : readAccessTokenFromReadableCookie();
  if (token) {
    config.headers.set("Authorization", `Bearer ${token}`);
  }

  return config;
});

function getRequestPath(config: { url?: string; baseURL?: string }): string {
  let path = config.url ?? "";
  const q = path.indexOf("?");
  if (q !== -1) {
    path = path.slice(0, q);
  }
  if (path.startsWith("http")) {
    try {
      path = new URL(path).pathname;
    } catch {
      /* keep path */
    }
  }
  if (path.length > 0 && !path.startsWith("/")) {
    path = `/${path}`;
  }
  return path;
}

projectApi.interceptors.response.use(
  (response: AxiosResponse) => response,
  async (error: unknown) => {
    if (!axios.isAxiosError(error)) {
      return Promise.reject(
        new ApiError("Something went wrong. Please try again.", { cause: error }),
      );
    }

    const ax = error as AxiosError;
    const config = ax.config;
    if (!config) {
      return Promise.reject(
        new ApiError(getApiErrorMessage(ax), { statusCode: ax.response?.status, cause: ax }),
      );
    }

    const status = ax.response?.status;
    if (status !== 401) {
      return Promise.reject(
        new ApiError(getApiErrorMessage(ax), { statusCode: status, cause: ax }),
      );
    }

    if (config.__retry === true) {
      return Promise.reject(new ApiError(getApiErrorMessage(ax), { statusCode: 401, cause: ax }));
    }

    const path = getRequestPath(config);
    if (path === "/auth/refresh" || path.endsWith("/auth/refresh")) {
      return Promise.reject(new ApiError(getApiErrorMessage(ax), { statusCode: 401, cause: ax }));
    }

    try {
      await refreshSession();
    } catch {
      const { useAuthStore } = await import("../store/authStore");
      useAuthStore.getState().clearAuth();
      const path = window.location.pathname;
      if (path !== "/login" && path !== "/register") {
        window.location.assign("/login");
      }
      return Promise.reject(new ApiError(getApiErrorMessage(ax), { statusCode: 401, cause: ax }));
    }

    config.__retry = true;
    return projectApi(config);
  },
);
