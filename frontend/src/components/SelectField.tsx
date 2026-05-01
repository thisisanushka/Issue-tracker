import clsx from "clsx";
import { type SelectHTMLAttributes, useId } from "react";

export type SelectFieldProps = {
  label: string;
  error?: string | null;
  children: React.ReactNode;
} & SelectHTMLAttributes<HTMLSelectElement>;

/**
 * SelectField Component
 *
 * A reusable dropdown component with:
 * - Label support
 * - Error handling
 * - Accessibility (aria attributes)
 * - Consistent UI styling
 */
export function SelectField({
  label,
  error,
  id: idProp,
  className,
  children,
  ...props
}: SelectFieldProps) {
  const genId = useId();
  const id = idProp ?? genId;
  const errorId = `${id}-error`;

  return (
    <div className="flex flex-col gap-1.5">
      <label htmlFor={id} className="text-sm font-medium text-zinc-700">
        {label}
      </label>

      <select
        id={id}
        aria-invalid={Boolean(error)}
        aria-describedby={error ? errorId : undefined}
        className={clsx(
          "rounded-lg border px-3 py-2",
          error ? "border-red-500" : "border-gray-300",
          className,
        )}
        {...props}
      >
        {children}
      </select>

      {error && (
        <p id={errorId} className="text-sm text-red-600">
          {error}
        </p>
      )}
    </div>
  );
}
