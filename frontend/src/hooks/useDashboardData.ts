import { useEffect } from "react";
import { useProjectStore } from "../store/projectStore";

/**
 * Loads the project list once for the “dashboard” area (prefetch / reuse in Zustand).
 * Duplicate HTTP calls are avoided via `ensureProjectListLoaded` + `listHydrated`.
 */
export function useDashboardData() {
  const ensureProjectListLoaded = useProjectStore((s) => s.ensureProjectListLoaded);

  useEffect(() => {
    void ensureProjectListLoaded();
  }, [ensureProjectListLoaded]);
}
