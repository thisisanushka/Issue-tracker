import { BrowserRouter, Navigate, Route, Routes } from "react-router-dom";
import { ProtectedRoute } from "../components/ProtectedRoute";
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
          {/* Public Routes */}
          <Route index element={<Navigate to="/login" replace />} />
          <Route path="login" element={<Login />} />
          <Route path="register" element={<Register />} />
          <Route path="reister" element={<Navigate to="/register" replace />} />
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
            <Route path="projects/:projectId" element={<Navigate to="/home" replace />} />
            <Route
              path="projects/:projectId/issues/:issueId"
              element={<Navigate to="/home" replace />}
            />
            {/* Still-active pages */}
            <Route path="projects/create" element={<CreateProject />} />
            <Route path="issues/create" element={<CreateIssue />} />
            <Route path="projects/:projectId/issues/create" element={<CreateIssue />} />
          </Route>

          {/* 404 */}
          <Route path="*" element={<NotFound />} />
        </Route>
      </Routes>
    </BrowserRouter>
  );
}
