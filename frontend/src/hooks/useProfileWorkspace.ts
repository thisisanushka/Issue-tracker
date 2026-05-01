import { useCallback, useEffect, useState } from "react";
import { getUserProfile, type UserProfile } from "../api/user";
import { getApiErrorMessage } from "../lib/api";
import { useAuthStore } from "../store/authStore";
import { useProfileWorkspaceStore } from "../store/profileWorkspaceStore";

export function useProfileWorkspace() {
  const userId = useAuthStore((s) => s.user?.id ?? null);

  const projects = useProfileWorkspaceStore((s) => s.projects);
  const issuesMetrics = useProfileWorkspaceStore((s) => s.issuesMetrics);
  const workspaceLoading = useProfileWorkspaceStore((s) => s.loading);
  const workspaceError = useProfileWorkspaceStore((s) => s.error);
  const loadWorkspace = useProfileWorkspaceStore((s) => s.loadWorkspace);

  const [profile, setProfile] = useState<UserProfile | null>(null);
  const [profileError, setProfileError] = useState<string | null>(null);
  const [profileLoading, setProfileLoading] = useState(true);

  const refetch = useCallback(async () => {
    if (!userId) {
      setProfile(null);
      setProfileError(null);
      setProfileLoading(false);
      return;
    }

    setProfileLoading(true);
    setProfileError(null);

    const profileTask = getUserProfile()
      .then((data) => {
        setProfile(data);
      })
      .catch((err) => {
        setProfile(null);
        setProfileError(getApiErrorMessage(err));
      })
      .finally(() => {
        setProfileLoading(false);
      });

    await Promise.all([profileTask, loadWorkspace(userId)]);
  }, [userId, loadWorkspace]);

  useEffect(() => {
    void refetch();
  }, [refetch]);

  return {
    userId,
    profile,
    profileError,
    profileLoading,
    projects,
    issuesMetrics,
    workspaceLoading,
    workspaceError,
    refetch,
  };
}
