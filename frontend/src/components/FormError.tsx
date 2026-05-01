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
        "rounded-lg border border-destructive/25 bg-destructive/10 px-3 py-2 text-sm text-destructive"
      }
    >
      {message}
    </p>
  );
}
