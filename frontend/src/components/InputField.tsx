import clsx from "clsx";
import { type InputHTMLAttributes, useId } from "react";

export type InputFieldProps = {
  label: string;
  error?: string | null;
} & InputHTMLAttributes<HTMLInputElement>;

export function InputField({ label, error, id: idProp, className, ...props }: InputFieldProps) {
  const genId = useId();
  const id = idProp ?? genId;
  const errorId = `${id}-error`;

  return (
    <div className="flex flex-col gap-1.5">
      <label htmlFor={id} className="text-sm font-medium text-foreground">
        {label}
      </label>
      <input
        id={id}
        aria-invalid={Boolean(error)}
        aria-describedby={error ? errorId : undefined}
        className={clsx(
          "rounded-lg border bg-card px-3 py-2 text-foreground shadow-sm outline-none transition",
          "placeholder:text-muted-foreground",
          "focus-visible:border-primary focus-visible:ring-2 focus-visible:ring-ring/25",
          error
            ? "border-destructive focus-visible:border-destructive focus-visible:ring-destructive/25"
            : "border-border",
          "disabled:cursor-not-allowed disabled:opacity-60",
          className,
        )}
        {...props}
      />
      {error ? (
        <p id={errorId} className="text-sm text-destructive" role="alert">
          {error}
        </p>
      ) : null}
    </div>
  );
}
