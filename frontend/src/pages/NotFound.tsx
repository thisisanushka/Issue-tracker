import { useNavigate } from "react-router-dom";

export function NotFound() {
  const navigate = useNavigate();

  return (
    <div className="flex h-screen flex-col items-center justify-center gap-6 bg-white px-6 text-center dark:bg-zinc-950">
      <p className="font-mono text-7xl font-black tracking-tight text-zinc-200 dark:text-zinc-800">
        404
      </p>
      <div className="space-y-1">
        <h1 className="text-xl font-bold text-zinc-800 dark:text-zinc-100">Page not found</h1>
        <p className="text-sm text-zinc-500 dark:text-zinc-400">
          The page you're looking for doesn't exist or has been moved.
        </p>
      </div>
      <button
        type="button"
        onClick={() => navigate("/home")}
        className="rounded-lg bg-sky-600 px-5 py-2 text-sm font-semibold text-white transition-colors hover:bg-sky-700"
      >
        Go to Home
      </button>
    </div>
  );
}
