import { useNavigate } from "react-router-dom";
import { Button } from "../components/Button";
import { useAuth } from "../hooks/useAuth";
import { getAppName } from "../lib/env";

export function Dashboard() {
  const { user, logout, loading } = useAuth();
  const navigate = useNavigate();

  async function handleLogout() {
    await logout();
    navigate("/login", { replace: true });
  }

  return (
    <div className="mx-auto max-w-2xl py-12">
      <div className="flex flex-col gap-2 border-b border-zinc-200 pb-6 dark:border-zinc-700">
        <h1 className="text-2xl font-bold text-zinc-900 dark:text-zinc-50">{getAppName()}</h1>
        <p className="text-sm text-zinc-600 dark:text-zinc-400">Dashboard</p>
      </div>
      <div className="mt-8 rounded-xl border border-zinc-200 bg-white p-6 shadow-sm dark:border-zinc-700 dark:bg-zinc-900">
        <p className="text-sm font-medium text-zinc-500 dark:text-zinc-400">Signed in as</p>
        <p className="mt-1 text-lg font-semibold text-zinc-900 dark:text-zinc-50">
          {user?.username}
        </p>
        <p className="text-sm text-zinc-600 dark:text-zinc-400">{user?.email}</p>
        <p className="mt-2 text-xs uppercase tracking-wide text-zinc-500 dark:text-zinc-400">
          Role: {user?.role}
        </p>
        <div className="mt-8">
          <Button type="button" variant="secondary" loading={loading} onClick={handleLogout}>
            Sign out
          </Button>
        </div>
      </div>
    </div>
  );
}
