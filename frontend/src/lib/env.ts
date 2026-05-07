function normalizeEnv(value: unknown): string {
  if (typeof value !== "string" || value.trim() === "") {
    return "";
  }
  return value.trim();
}

function requiredEnv(name: string, value: unknown): string {
  const normalized = normalizeEnv(value);
  if (normalized === "" && import.meta.env.DEV) {
    throw new Error(
      `Missing or empty environment variable: ${name}. Copy .env.example to .env and set values.`,
    );
  }
  return normalized;
}

/** User service API root including version prefix, e.g. http://localhost:8003/api/v1 */
export function getUserApiBaseUrl(): string {
  const fromUser = normalizeEnv(import.meta.env.VITE_USER_API_URL);
  if (fromUser !== "") {
    return fromUser;
  }
  const fromBase = requiredEnv("VITE_API_BASE_URL", import.meta.env.VITE_API_BASE_URL);
  return fromBase !== "" ? fromBase : "/user/api/v1";
}

/** @deprecated Use getUserApiBaseUrl — kept for callers that still import this name. */
export function getApiBaseUrl(): string {
  return getUserApiBaseUrl();
}

/** Project service API root including version prefix, e.g. http://localhost:8002/api/v1 */
export function getProjectApiBaseUrl(): string {
  const v = requiredEnv("VITE_PROJECT_API_URL", import.meta.env.VITE_PROJECT_API_URL);
  return v !== "" ? v : "/project/api/v1";
}

/** Search service API root including version prefix, e.g. http://localhost:8004/api/v1 */
export function getSearchApiBaseUrl(): string {
  const v = normalizeEnv(import.meta.env.VITE_SEARCH_API_URL);
  return v !== "" ? v : "/search/api/v1";
}

/** Notification service API root including version prefix, e.g. http://localhost:8001/api/v1 */
export function getNotificationApiBaseUrl(): string {
  const v = normalizeEnv(import.meta.env.VITE_NOTIFICATION_API_URL);
  return v !== "" ? v : "/notification/api/v1";
}

export function getAppName(): string {
  const v = requiredEnv("VITE_APP_NAME", import.meta.env.VITE_APP_NAME);
  return v !== "" ? v : "Project3";
}

/** Lowercase wordmark for header/auth (e.g. `Reporter` → `reporter`). */
export function getBrandWordmark(): string {
  return getAppName().toLowerCase();
}

export function getGoogleLoginUrl(): string {
  const v = requiredEnv("VITE_GOOGLE_LOGIN_URL", import.meta.env.VITE_GOOGLE_LOGIN_URL);
  return v !== "" ? v : "/user/api/v1/auth/google/login";
}

export function getFrontendSuccessRedirectPath(): string {
  const v = import.meta.env.VITE_FRONTEND_SUCCESS_REDIRECT_PATH;
  return typeof v === "string" && v.trim() !== "" ? v.trim() : "/";
}

export function getFrontendErrorRedirectPath(): string {
  const v = import.meta.env.VITE_FRONTEND_ERROR_REDIRECT_PATH;
  return typeof v === "string" && v.trim() !== "" ? v.trim() : "/auth/error";
}

/**
 * Returns project API base URL from environment variables.
 */
