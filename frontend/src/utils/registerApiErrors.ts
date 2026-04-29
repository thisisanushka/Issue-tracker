import axios, { type AxiosError } from "axios";
import { ApiError, getApiErrorMessage, normalizeFastApiDetail } from "../lib/api";

export type RegisterFieldErrors = {
  email?: string;
  username?: string;
  password?: string;
};

export type ParsedRegisterErrors = {
  fields: RegisterFieldErrors;
  /** Form-level message when nothing mapped to a field. */
  form?: string;
};

function underlyingAxios(error: unknown): AxiosError<{ detail?: unknown }> | null {
  if (axios.isAxiosError(error)) {
    return error;
  }
  if (error instanceof ApiError && axios.isAxiosError(error.cause)) {
    return error.cause;
  }
  return null;
}

function lastLocSegment(loc: unknown): string | null {
  if (!Array.isArray(loc) || loc.length === 0) {
    return null;
  }
  const last = loc[loc.length - 1];
  return typeof last === "string" ? last : null;
}

/**
 * Maps signup API failures to field-level or form-level messages (400 / 422 / other).
 */
export function parseRegisterApiErrors(error: unknown): ParsedRegisterErrors {
  const ax = underlyingAxios(error);
  const fields: RegisterFieldErrors = {};

  if (!ax?.response) {
    return { fields, form: getApiErrorMessage(error) };
  }

  const status = ax.response.status;
  const data = ax.response.data;

  if (status === 400 && data !== null && typeof data === "object" && "detail" in data) {
    const detail = (data as { detail: unknown }).detail;
    if (typeof detail === "string" && detail.trim() !== "") {
      const lower = detail.toLowerCase();
      if (lower.includes("email") && lower.includes("registered")) {
        fields.email = detail;
        return { fields };
      }
    }
  }

  if (status === 422 && data !== null && typeof data === "object" && "detail" in data) {
    const detail = (data as { detail: unknown }).detail;
    if (Array.isArray(detail)) {
      for (const item of detail) {
        if (item === null || typeof item !== "object" || !("msg" in item)) {
          continue;
        }
        const msg = (item as { msg?: unknown }).msg;
        if (typeof msg !== "string" || msg.trim() === "") {
          continue;
        }
        const segment = lastLocSegment((item as { loc?: unknown }).loc);
        if (segment === "email") {
          fields.email = msg.trim();
        } else if (segment === "username") {
          fields.username = msg.trim();
        } else if (segment === "password") {
          fields.password = msg.trim();
        }
      }
      if (Object.keys(fields).length > 0) {
        return { fields };
      }
    }
    const joined = normalizeFastApiDetail(detail);
    if (joined) {
      return { fields, form: joined };
    }
  }

  return { fields, form: getApiErrorMessage(error) };
}
