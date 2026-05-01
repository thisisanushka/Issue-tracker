function pad2(n: number): string {
  return String(n).padStart(2, "0");
}

/** Convert API ISO due date to `datetime-local` value (local wall time). */
export function dueIsoToDatetimeLocalValue(iso: string | null): string {
  if (iso === null || iso === "") {
    return "";
  }
  const d = new Date(iso);
  if (Number.isNaN(d.getTime())) {
    return "";
  }
  return `${d.getFullYear()}-${pad2(d.getMonth() + 1)}-${pad2(d.getDate())}T${pad2(d.getHours())}:${pad2(d.getMinutes())}`;
}

/** Convert `datetime-local` input to ISO-8601 UTC for API, or null if empty. */
export function datetimeLocalToDueISO(local: string): string | null {
  const t = local.trim();
  if (t === "") {
    return null;
  }
  const d = new Date(t);
  if (Number.isNaN(d.getTime())) {
    return null;
  }
  return d.toISOString();
}
