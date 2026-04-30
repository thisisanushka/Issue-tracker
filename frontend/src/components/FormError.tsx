type FormErrorProps = {
  message: string | null | undefined;
  className?: string;
};

export function FormError({ message, className }: FormErrorProps) {
  if (!message) {
    return null;
  }
  return (
    <p
      role="alert"
      className={
        className ??
        "rounded-lg border border-red-200 bg-red-50 px-3 py-2 text-sm text-red-800 dark:border-red-900 dark:bg-red-950/40 dark:text-red-200"
      }
    >
      {message}
    </p>
  );
}
