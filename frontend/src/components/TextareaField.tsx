import clsx from "clsx";
import { type TextareaHTMLAttributes, useId } from "react";

export type TextareaFieldProps = {
  label: string;
  error?: string | null;
} & TextareaHTMLAttributes<HTMLTextAreaElement>;

/**
 * TextareaField Component
 *
 * A reusable textarea input with:
 * - Label
 * - Error handling
 * - Minimum height
 * - Consistent styling
 */
export function TextareaField({
  label,
  error,
  id: idProp,
  className,
  ...props
}: TextareaFieldProps) {
  const genId = useId();
  const id = idProp ?? genId;
  const errorId = `${id}-error`;

  return (
    <div className="flex flex-col gap-1.5">
      <label htmlFor={id} className="text-sm font-medium text-zinc-700">
        {label}
      </label>

      <textarea
        id={id}
        className={clsx(
          "min-h-[120px] rounded-lg border px-3 py-2",
          error ? "border-red-500" : "border-gray-300",
          className,
        )}
        {...props}
      />

      {error && (
        <p id={errorId} className="text-sm text-red-600">
          {error}
        </p>
      )}
    </div>
  );
}
