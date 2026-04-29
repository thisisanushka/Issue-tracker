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
      <label htmlFor={id} className="text-sm font-medium text-zinc-700 dark:text-zinc-300">
        {label}
      </label>
      <input
        id={id}
        aria-invalid={Boolean(error)}
        aria-describedby={error ? errorId : undefined}
        className={clsx(
          "rounded-lg border bg-white px-3 py-2 text-zinc-900 shadow-sm outline-none transition",
          "placeholder:text-zinc-400",
          "focus:border-sky-500 focus:ring-2 focus:ring-sky-500/20",
          "dark:border-zinc-600 dark:bg-zinc-900 dark:text-zinc-100",
          error
            ? "border-red-500 focus:border-red-500 focus:ring-red-500/20"
            : "border-zinc-300 dark:border-zinc-600",
          "disabled:cursor-not-allowed disabled:opacity-60",
          className,
        )}
        {...props}
      />
      {error ? (
        <p id={errorId} className="text-sm text-red-600 dark:text-red-400" role="alert">
          {error}
        </p>
      ) : null}
    </div>
  );
}
