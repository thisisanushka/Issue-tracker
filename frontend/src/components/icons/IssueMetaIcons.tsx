import clsx from "clsx";

const iconClass = "size-4 shrink-0 text-muted-foreground";

export function IconCalendar({ className }: { className?: string }) {
  return (
    <svg
      className={clsx(iconClass, className)}
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="2"
      strokeLinecap="round"
      strokeLinejoin="round"
      role="img"
      aria-label="Calendar"
    >
      <title>Calendar</title>
      <rect x="3" y="4" width="18" height="18" rx="2" ry="2" />
      <path d="M16 2v4M8 2v4M3 10h18" />
    </svg>
  );
}

export function IconParentIssue({ className }: { className?: string }) {
  return (
    <svg
      className={clsx(iconClass, className)}
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="2"
      strokeLinecap="round"
      strokeLinejoin="round"
      role="img"
      aria-label="Parent issue"
    >
      <title>Parent issue</title>
      <circle cx="12" cy="5" r="2" />
      <circle cx="5" cy="19" r="2" />
      <circle cx="19" cy="19" r="2" />
      <path d="M12 7v2M7.5 17.5l3-4M16.5 17.5l-3-4" />
    </svg>
  );
}
