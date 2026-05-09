import { BrowserRouter, Navigate, Route, Routes, useParams } from "react-router-dom";
import { ProtectedRoute } from "../components/ProtectedRoute";
import { PublicOnlyRoute } from "../components/PublicOnlyRoute";
import { AuthError } from "../pages/AuthError";
import { AuthSuccess } from "../pages/AuthSuccess";
import { CreateIssue } from "../pages/CreateIssue";
import { CreateProject } from "../pages/CreateProject";
import { ForgotPassword } from "../pages/ForgotPassword";
import { HomeDashboard } from "../pages/HomeDashboard";
import { Login } from "../pages/Login";
import { NotFound } from "../pages/NotFound";
import { Register } from "../pages/Register";
import { ResetPassword } from "../pages/ResetPassword";
import { RootLayout } from "./RootLayout";

/** Old `/projects/:id` links → home with that project selected. */
function LegacyProjectToHome() {
  const { projectId } = useParams<{ projectId: string }>();
  if (!projectId) return <Navigate to="/home" replace />;
  return <Navigate to={`/home?project=${encodeURIComponent(projectId)}`} replace />;
}

/** Old deep links → home with project + issue split view. */
function LegacyProjectIssueToHome() {
  const { projectId, issueId } = useParams<{ projectId: string; issueId: string }>();
  if (!projectId || !issueId) return <Navigate to="/home" replace />;
  return (
    <Navigate
      to={`/home?project=${encodeURIComponent(projectId)}&issue=${encodeURIComponent(issueId)}`}
      replace
    />
  );
}

/**
 * AppRouter
 *
 * Defines all application routes including:
 * - Public routes (login, register)
 * - Auth callback routes
 * - Protected routes (home, create flows)
 */
export function AppRouter() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<RootLayout />}>
          {/* Public-only routes (redirect authenticated users to /home) */}
          <Route element={<PublicOnlyRoute />}>
            <Route index element={<Navigate to="/login" replace />} />
            <Route path="login" element={<Login />} />
            <Route path="register" element={<Register />} />
            <Route path="reister" element={<Navigate to="/register" replace />} />
          </Route>

          {/* Public Routes */}
          <Route path="forgot-password" element={<ForgotPassword />} />
          <Route path="reset-password" element={<ResetPassword />} />
          <Route path="auth/success" element={<AuthSuccess />} />
          <Route path="auth/error" element={<AuthError />} />

          {/* Protected Routes */}
          <Route element={<ProtectedRoute />}>
            <Route path="home" element={<HomeDashboard />} />
            {/* Redirects for removed pages */}
            <Route path="dashboard" element={<Navigate to="/home" replace />} />
            <Route path="analytics" element={<Navigate to="/home" replace />} />
            <Route path="profile" element={<Navigate to="/home" replace />} />
            <Route path="my-issues" element={<Navigate to="/home" replace />} />
            <Route path="projects" element={<Navigate to="/home" replace />} />
            {/* Literal paths before `:projectId` so e.g. `/projects/create` is not captured as an id */}
            <Route path="projects/create" element={<CreateProject />} />
            <Route path="projects/:projectId/issues/create" element={<CreateIssue />} />
            <Route
              path="projects/:projectId/issues/:issueId"
              element={<LegacyProjectIssueToHome />}
            />
            <Route path="projects/:projectId" element={<LegacyProjectToHome />} />
            <Route path="issues/create" element={<CreateIssue />} />
          </Route>

          {/* 404 */}
          <Route path="*" element={<NotFound />} />
        </Route>
      </Routes>
    </BrowserRouter>
  );
}
