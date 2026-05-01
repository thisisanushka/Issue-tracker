import axios, { type AxiosError, type AxiosResponse, type InternalAxiosRequestConfig } from "axios";
import { getUserApiBaseUrl } from "./env";

export type AuthUser = {
  id: string;
  email: string;
  username: string;
  role: string;
};

/** Normalized API failure for callers and interceptors. */
export class ApiError extends Error {
  readonly statusCode: number | undefined;

  constructor(message: string, options?: { statusCode?: number; cause?: unknown }) {
    super(message, options?.cause !== undefined ? { cause: options.cause } : undefined);
    this.name = "ApiError";
    this.statusCode = options?.statusCode;
  }
}

function normalizeBaseUrl(url: string): string {
  return url.replace(/\/$/, "");
}

export const api = axios.create({
  baseURL: normalizeBaseUrl(getUserApiBaseUrl()),
  withCredentials: true,
  headers: {
    "Content-Type": "application/json",
  },
});

const EXCLUDED_REFRESH_PATHS = new Set([
  "/auth/signin",
  "/auth/signup",
  "/auth/logout",
  "/auth/refresh",
]);

/** Single-flight refresh: all concurrent 401s await the same refresh call. */
let refreshPromise: Promise<void> | null = null;

function getRequestPath(config: Pick<InternalAxiosRequestConfig, "url" | "baseURL">): string {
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

function isExcludedRefreshPath(path: string): boolean {
  return EXCLUDED_REFRESH_PATHS.has(path);
}

function isSignInPath(path: string): boolean {
  return path === "/auth/signin" || path.endsWith("/auth/signin");
}

/**
 * Parse FastAPI `detail`: string, string[], or validation list with `msg`.
 */
export function normalizeFastApiDetail(detail: unknown): string | null {
  if (typeof detail === "string") {
    const t = detail.trim();
    return t.length > 0 ? t : null;
  }
  if (!Array.isArray(detail) || detail.length === 0) {
    return null;
  }
  const parts: string[] = [];
  for (const item of detail) {
    if (typeof item === "string") {
      const t = item.trim();
      if (t.length > 0) {
        parts.push(t);
      }
    } else if (item !== null && typeof item === "object" && "msg" in item) {
      const msg = (item as { msg?: unknown }).msg;
      if (typeof msg === "string" && msg.trim() !== "") {
        parts.push(msg.trim());
      }
    }
  }
  return parts.length > 0 ? parts.join(", ") : null;
}

function normalizeAxiosErrorMessage(error: AxiosError): string {
  const status = error.response?.status;
  const data = error.response?.data;

  const fromDetail =
    data !== null &&
    data !== undefined &&
    typeof data === "object" &&
    "detail" in data &&
    normalizeFastApiDetail((data as { detail: unknown }).detail);

  if (fromDetail) {
    return fromDetail;
  }

  if (status === 401) {
    const path = getRequestPath(error.config ?? {});
    if (isSignInPath(path)) {
      return "Invalid email or password.";
    }
    return "Authentication required. Sign in again.";
  }
  if (status === 403) {
    return "You do not have permission to perform this action.";
  }
  if (status !== undefined && status >= 500) {
    return "The server is unavailable. Please try again later.";
  }
  return "Something went wrong. Please try again.";
}

function toApiError(error: AxiosError): ApiError {
  return new ApiError(normalizeAxiosErrorMessage(error), {
    statusCode: error.response?.status,
    cause: error,
  });
}

export function getApiErrorMessage(error: unknown): string {
  if (error instanceof ApiError) {
    return error.message;
  }
  if (axios.isAxiosError(error)) {
    return normalizeAxiosErrorMessage(error);
  }
  return "Something went wrong. Please try again.";
}

function ensureRefreshSession(): Promise<void> {
  if (!refreshPromise) {
    const p = api.post("/auth/refresh", undefined, { skipAuthRefresh: true }).then(() => undefined);
    refreshPromise = p.finally(() => {
      refreshPromise = null;
    });
  }
  return refreshPromise;
}

/** Refreshes session cookies via the user service. Used by other API clients (e.g. project) after 401. */
export async function refreshSession(): Promise<void> {
  await api.post("/auth/refresh", undefined, { skipAuthRefresh: true });
}

api.interceptors.request.use((config) => {
  if (typeof crypto !== "undefined" && typeof crypto.randomUUID === "function") {
    config.headers.set("X-Request-Id", crypto.randomUUID());
  }
  return config;
});

api.interceptors.response.use(
  (response: AxiosResponse) => response,
  async (error: unknown) => {
    if (!axios.isAxiosError(error)) {
      return Promise.reject(
        new ApiError("Something went wrong. Please try again.", { cause: error }),
      );
    }

    const ax = error;
    const config = ax.config;

    if (!config) {
      return Promise.reject(toApiError(ax));
    }

    const status = ax.response?.status;

    if (status !== 401) {
      return Promise.reject(toApiError(ax));
    }

    const path = getRequestPath(config);

    if (config.skipAuthRefresh === true || config.__retry === true || isExcludedRefreshPath(path)) {
      return Promise.reject(toApiError(ax));
    }

    try {
      await ensureRefreshSession();
    } catch {
      const { useAuthStore } = await import("../store/authStore");
      useAuthStore.getState().clearAuth();
      window.location.assign("/login");
      return Promise.reject(toApiError(ax));
    }

    config.__retry = true;
    return api(config);
  },
);

export async function postSignIn(email: string, password: string): Promise<AuthUser> {
  const { data } = await api.post<AuthUser>("/auth/signin", {
    email,
    password,
  });
  return data;
}

export async function postSignUp(
  email: string,
  password: string,
  username: string,
): Promise<AuthUser> {
  const { data } = await api.post<AuthUser>("/auth/signup", {
    email,
    password,
    username,
  });
  return data;
}

export async function getMe(): Promise<AuthUser> {
  const { data } = await api.get<AuthUser>("/user/me");
  return data;
}

export type IssueMetrics = {
  open: number;
  in_progress: number;
  done: number;
};

export type UserProfile = {
  id: string;
  username: string;
  email: string;
  role: string;
  avatar: string | null;
  projects_assigned: number;
  issues_metrics: IssueMetrics;
};

export async function getUserProfile(): Promise<UserProfile> {
  const { data } = await api.get<UserProfile>("/user/me");
  return data;
}

export async function postLogout(): Promise<void> {
  await api.post("/auth/logout");
}

export type AnalyticsProject = {
  id: number;
  project_id: string | null;
  title: string;
  created_at: string;
};

export type AnalyticsProjectsResponse = {
  projects: AnalyticsProject[];
};

export type AnalyticsRequest = {
  epic_id?: number | null;
  user_id?: string | null;
};

export type BreakdownItem = {
  name: string;
  count: number;
};

export type CombinedAnalytics = {
  status: string;
  priority: string;
  issue_type: string;
  count: number;
};

export type AnalyticsResponse = {
  total_issues: number;
  by_status: BreakdownItem[];
  by_priority: BreakdownItem[];
  by_type: BreakdownItem[];
  combined: CombinedAnalytics[];
};

export async function getAnalyticsProjects(): Promise<AnalyticsProjectsResponse> {
  const { data } = await api.get<AnalyticsProjectsResponse>("/projects/analytics/u");
  return data;
}

export async function postProjectAnalytics(
  projectId: string,
  request: AnalyticsRequest,
): Promise<AnalyticsResponse> {
  const { data } = await api.post<AnalyticsResponse>(`/projects/analytics/${projectId}`, {
    epic_id: request.epic_id ?? null,
    user_id: request.user_id ?? null,
  });
  return data;
}
