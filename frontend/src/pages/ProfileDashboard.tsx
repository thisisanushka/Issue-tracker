import { useEffect, useMemo, useState } from "react";
import { getApiErrorMessage, getUserProfile, type UserProfile } from "../lib/api";

function initials(name: string): string {
  return name.slice(0, 1).toUpperCase();
}

export function ProfileDashboard() {
  const [profile, setProfile] = useState<UserProfile | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let isMounted = true;

    async function loadProfile() {
      try {
        setLoading(true);
        setError(null);
        const data = await getUserProfile();
        if (isMounted) {
          setProfile(data);
        }
      } catch (err) {
        if (isMounted) {
          setError(getApiErrorMessage(err));
        }
      } finally {
        if (isMounted) {
          setLoading(false);
        }
      }
    }

    loadProfile();

    return () => {
      isMounted = false;
    };
  }, []);

  const totalIssues = useMemo(() => {
    if (!profile) {
      return 0;
    }
    return (
      profile.issues_metrics.open + profile.issues_metrics.in_progress + profile.issues_metrics.done
    );
  }, [profile]);

  return (
    <main className="min-h-screen bg-gradient-to-br from-slate-100 via-zinc-50 to-sky-100 p-6 text-slate-900 md:p-10">
      <section className="mx-auto max-w-5xl rounded-3xl border border-white/70 bg-white/80 p-6 shadow-xl backdrop-blur md:p-10">
        <header className="mb-8 flex items-center justify-between gap-4">
          <div>
            <p className="text-xs font-semibold uppercase tracking-[0.16em] text-sky-700">
              Profile Info
            </p>
            <h1 className="mt-2 text-3xl font-black tracking-tight text-slate-900 md:text-4xl">
              Account Overview
            </h1>
          </div>
        </header>

        {loading ? <p className="text-sm text-slate-500">Loading profile...</p> : null}

        {error ? (
          <div className="rounded-xl border border-rose-200 bg-rose-50 px-4 py-3 text-sm text-rose-700">
            {error}
          </div>
        ) : null}

        {profile ? (
          <div className="grid gap-6 md:grid-cols-3">
            <article className="rounded-2xl border border-slate-200 bg-white p-5 md:col-span-2">
              <div className="mb-5 flex items-center gap-4">
                {profile.avatar ? (
                  <img
                    src={profile.avatar}
                    alt={`${profile.username} avatar`}
                    className="h-16 w-16 rounded-2xl object-cover ring-2 ring-sky-200"
                  />
                ) : (
                  <div className="grid h-16 w-16 place-items-center rounded-2xl bg-slate-900 text-xl font-bold text-white ring-2 ring-sky-200">
                    {initials(profile.username)}
                  </div>
                )}
                <div>
                  <p className="text-xs font-semibold uppercase tracking-widest text-slate-500">
                    Username
                  </p>
                  <p className="text-lg font-bold">{profile.username}</p>
                </div>
              </div>

              <dl className="grid gap-4 sm:grid-cols-2">
                <div className="rounded-xl bg-slate-50 p-4">
                  <dt className="text-xs font-semibold uppercase tracking-wider text-slate-500">
                    Email
                  </dt>
                  <dd className="mt-1 text-sm font-medium text-slate-800">{profile.email}</dd>
                </div>
                <div className="rounded-xl bg-slate-50 p-4">
                  <dt className="text-xs font-semibold uppercase tracking-wider text-slate-500">
                    Role
                  </dt>
                  <dd className="mt-1 text-sm font-medium text-slate-800">{profile.role}</dd>
                </div>
                <div className="rounded-xl bg-slate-50 p-4">
                  <dt className="text-xs font-semibold uppercase tracking-wider text-slate-500">
                    Projects Assigned
                  </dt>
                  <dd className="mt-1 text-sm font-medium text-slate-800">
                    {profile.projects_assigned}
                  </dd>
                </div>
                <div className="rounded-xl bg-slate-50 p-4">
                  <dt className="text-xs font-semibold uppercase tracking-wider text-slate-500">
                    Total Issues
                  </dt>
                  <dd className="mt-1 text-sm font-medium text-slate-800">{totalIssues}</dd>
                </div>
              </dl>
            </article>

            <aside className="rounded-2xl border border-slate-200 bg-white p-5">
              <p className="text-xs font-semibold uppercase tracking-wider text-slate-500">
                Issues Metrics
              </p>
              <div className="mt-4 space-y-3">
                <div className="rounded-lg bg-amber-50 px-3 py-2">
                  <p className="text-xs uppercase tracking-wide text-amber-700">Open</p>
                  <p className="text-xl font-bold text-amber-900">{profile.issues_metrics.open}</p>
                </div>
                <div className="rounded-lg bg-sky-50 px-3 py-2">
                  <p className="text-xs uppercase tracking-wide text-sky-700">In Progress</p>
                  <p className="text-xl font-bold text-sky-900">
                    {profile.issues_metrics.in_progress}
                  </p>
                </div>
                <div className="rounded-lg bg-emerald-50 px-3 py-2">
                  <p className="text-xs uppercase tracking-wide text-emerald-700">Done</p>
                  <p className="text-xl font-bold text-emerald-900">
                    {profile.issues_metrics.done}
                  </p>
                </div>
              </div>
            </aside>
          </div>
        ) : null}
      </section>
    </main>
  );
}
