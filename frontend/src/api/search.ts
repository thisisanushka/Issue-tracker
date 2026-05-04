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
};

export async function searchAll(query: string): Promise<SearchResult[]> {
  const { data } = await searchApi.get<{ results: SearchResult[] }>("/search/", {
    params: { q: query },
  });
  return data.results;
}
