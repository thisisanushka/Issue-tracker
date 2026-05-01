import { BrowserRouter, Navigate, Route, Routes } from "react-router-dom";
import { ProtectedRoute } from "../components/ProtectedRoute";
import { Analytics } from "../pages/Analytics";
import { AuthError } from "../pages/AuthError";
import { AuthSuccess } from "../pages/AuthSuccess";
import { CreateIssue } from "../pages/CreateIssue";
import { CreateProject } from "../pages/CreateProject";
import { Dashboard } from "../pages/Dashboard";
import { IssueDetail } from "../pages/IssueDetail";
import { Login } from "../pages/Login";
import { MyIssues } from "../pages/MyIssues";
import { ProfileDashboard } from "../pages/ProfileDashboard";
import { ProjectDetail } from "../pages/ProjectDetail";
import { ProjectsList } from "../pages/ProjectsList";
import { Register } from "../pages/Register";
import { RootLayout } from "./RootLayout";

/**
 * AppRouter
 *
 * Defines all application routes including:
 * - Public routes (login, register)
 * - Auth callback routes
 * - Protected routes (dashboard, profile, projects, issues)
 */
export function AppRouter() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<RootLayout />}>
          {/* Public Routes */}
          <Route index element={<Navigate to="/login" replace />} />
          <Route path="login" element={<Login />} />
          <Route path="register" element={<Register />} />
          <Route path="reister" element={<Navigate to="/register" replace />} />
          <Route path="auth/success" element={<AuthSuccess />} />
          <Route path="auth/error" element={<AuthError />} />

          {/* Protected Routes */}
          <Route element={<ProtectedRoute />}>
            <Route path="dashboard" element={<Dashboard />} />
            <Route path="analytics" element={<Analytics />} />
            <Route path="profile" element={<ProfileDashboard />} />
            <Route path="projects/create" element={<CreateProject />} />
            <Route path="issues/create" element={<CreateIssue />} />
            <Route path="my-issues" element={<MyIssues />} />
            <Route path="projects" element={<ProjectsList />} />
            <Route path="projects/:projectId/issues/:issueId" element={<IssueDetail />} />
            <Route path="projects/:projectId/issues/create" element={<CreateIssue />} />
            <Route path="projects/:projectId" element={<ProjectDetail />} />
          </Route>

          {/* Fallback */}
          <Route path="*" element={<Navigate to="/login" replace />} />
        </Route>
      </Routes>
    </BrowserRouter>
  );
}
