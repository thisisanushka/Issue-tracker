import { api } from "../lib/api";
import type { AuthUser } from "./auth";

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
  avatar: string | null;
  projects_assigned: number;
  issues_metrics: IssueMetrics;
};

export async function getUserProfile(): Promise<UserProfile> {
  const { data } = await api.get<UserProfile>("/user/me");
  return data;
}

export type UserSearchResult = {
  id: string;
  username: string;
  email: string;
};

export async function searchUsers(query: string): Promise<UserSearchResult[]> {
  const { data } = await api.get<UserSearchResult[]>("/user/search", {
    params: { q: query },
  });
  return data;
}
