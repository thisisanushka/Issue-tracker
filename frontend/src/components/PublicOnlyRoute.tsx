import { Navigate, Outlet } from "react-router-dom";
import { useAuthStore } from "../store/authStore";

export function PublicOnlyRoute() {
  const user = useAuthStore((s) => s.user);

  if (user) {
    return <Navigate to="/home" replace />;
  }

  return <Outlet />;
}
