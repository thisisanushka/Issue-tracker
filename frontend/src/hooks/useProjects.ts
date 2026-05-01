import { useMemo } from "react";
import { useShallow } from "zustand/shallow";
import { useProjectStore } from "../store/projectStore";
import { sortProjectsByCreatedDesc } from "../utils/projectList";

export function useProjects() {
  const slice = useProjectStore(
    useShallow((s) => {
      const id = s.currentProjectId;
      return {
        projects: s.projects,
        currentProjectId: id,
        currentProject: id !== null && id !== "" ? (s.projects[id] ?? null) : null,
        loading: s.loading,
        error: s.error,
        listHydrated: s.listHydrated,
        fetchProjects: s.fetchProjects,
        ensureProjectListLoaded: s.ensureProjectListLoaded,
        setCurrentProject: s.setCurrentProject,
        getCurrentProject: s.getCurrentProject,
        createProject: s.createProject,
        clearError: s.clearError,
      };
    }),
  );

  const projectsList = useMemo(
    () => sortProjectsByCreatedDesc(Object.values(slice.projects)),
    [slice.projects],
  );

  return { ...slice, projectsList };
}
