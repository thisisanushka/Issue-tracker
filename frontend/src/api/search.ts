import axios from "axios";
import { getSearchApiBaseUrl } from "../lib/env";

function normalizeBaseUrl(url: string): string {
  return url.replace(/\/$/, "");
}

const searchApi = axios.create({
  baseURL: normalizeBaseUrl(getSearchApiBaseUrl()),
  headers: { "Content-Type": "application/json" },
});

export type SearchResult = {
  id: string;
  title: string | null;
  description: string | null;
  type: string | null;
  /** Set on issue hits so the UI can open the issue in the correct project. */
  project_id?: string | null;
};

function normalizeSearchHit(raw: unknown): SearchResult {
  if (!raw || typeof raw !== "object") {
    return { id: "", title: null, description: null, type: null, project_id: null };
  }
  const o = raw as Record<string, unknown>;
  const projectRaw = o.project_id ?? o.projectId;
  const project_id =
    typeof projectRaw === "string" && projectRaw.trim() !== "" ? projectRaw.trim() : null;
  const rawType = typeof o.type === "string" ? o.type.toLowerCase() : null;
  return {
    id: String(o.id ?? ""),
    title: typeof o.title === "string" ? o.title : null,
    description: typeof o.description === "string" ? o.description : null,
    type: rawType,
    project_id,
  };
}

export async function searchAll(query: string): Promise<SearchResult[]> {
  const { data } = await searchApi.get<{ results: unknown[] }>("/search/", {
    params: { q: query },
  });
  return (data.results ?? []).map(normalizeSearchHit);
}
