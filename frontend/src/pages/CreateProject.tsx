import clsx from "clsx";
import { type FormEvent, useId, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { Button } from "../components/Button";
import { FormError } from "../components/FormError";
import { PageHeader } from "../components/ui/PageHeader";
import { PageWrapper } from "../components/ui/PageWrapper";
import { useProjects } from "../hooks/useProjects";
import { getAppName } from "../lib/env";

export function CreateProject() {
  const navigate = useNavigate();
  const { createProject, clearError, error: apiError } = useProjects();
  const [title, setTitle] = useState("");
  const [description, setDescription] = useState("");
  const [titleError, setTitleError] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);

  const titleId = useId();
  const descId = useId();
  const titleErrId = `${titleId}-error`;

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();
    clearError();
    setTitleError(null);

    const trimmed = title.trim();
    if (trimmed === "") {
      setTitleError("Project name is required.");
      return;
    }

    setSubmitting(true);
    try {
      const created = await createProject({
        title: trimmed,
        description: description.trim() === "" ? undefined : description.trim(),
      });
      navigate(`/projects/${encodeURIComponent(created.project_id)}`, { replace: true });
    } catch {
      /* `apiError` updated in store */
    } finally {
      setSubmitting(false);
    }
  }

  const titleTrimmed = title.trim();
  const canSubmit = titleTrimmed.length > 0 && !submitting;

  return (
    <PageWrapper className="flex min-h-[calc(100vh-4rem)] flex-col justify-center py-12">
      <div className="mx-auto w-full max-w-2xl space-y-6">
        <div className="rounded-xl border border-border bg-card p-6 text-card-foreground shadow-sm sm:p-8">
          <PageHeader
            title="Create project"
            description={`Add a new project to ${getAppName()}. You will be the owner.`}
            className="mb-8"
          />

          <FormError message={apiError} />

          <form className="space-y-4" onSubmit={handleSubmit} noValidate>
            <div className="space-y-2">
              <label htmlFor={titleId} className="text-sm font-medium text-foreground">
                Project name <span className="text-destructive">*</span>
              </label>
              <input
                id={titleId}
                name="title"
                type="text"
                autoComplete="organization"
                aria-invalid={Boolean(titleError)}
                aria-describedby={titleError ? titleErrId : undefined}
                value={title}
                onChange={(ev) => {
                  setTitle(ev.target.value);
                  if (titleError) {
                    setTitleError(null);
                  }
                  clearError();
                }}
                className={clsx(
                  "w-full rounded-lg border bg-card px-3 py-2.5 text-foreground shadow-sm outline-none transition",
                  "placeholder:text-muted-foreground",
                  "focus-visible:border-primary focus-visible:ring-2 focus-visible:ring-ring/25",
                  titleError
                    ? "border-destructive focus-visible:border-destructive focus-visible:ring-destructive/20"
                    : "border-border",
                )}
                placeholder="e.g. Payment System"
              />
              {titleError ? (
                <p id={titleErrId} className="text-sm text-destructive" role="alert">
                  {titleError}
                </p>
              ) : null}
            </div>

            <div className="space-y-2">
              <label htmlFor={descId} className="text-sm font-medium text-foreground">
                Description <span className="font-normal text-muted-foreground">(optional)</span>
              </label>
              <textarea
                id={descId}
                name="description"
                rows={4}
                value={description}
                onChange={(ev) => {
                  setDescription(ev.target.value);
                  clearError();
                }}
                className={clsx(
                  "w-full resize-y rounded-lg border border-border bg-card px-3 py-2.5 text-foreground shadow-sm outline-none transition",
                  "placeholder:text-muted-foreground",
                  "focus-visible:border-primary focus-visible:ring-2 focus-visible:ring-ring/25",
                )}
                placeholder="What is this project about?"
              />
            </div>

            <div className="flex justify-end pt-2">
              <Button type="submit" loading={submitting} disabled={!canSubmit}>
                Create project
              </Button>
            </div>
          </form>
        </div>

        <p className="text-center text-sm text-muted-foreground">
          <Link to="/dashboard" className="font-medium text-primary hover:underline">
            Back to dashboard
          </Link>
        </p>
      </div>
    </PageWrapper>
  );
}
