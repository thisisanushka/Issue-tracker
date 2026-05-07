import { notificationApi } from "../lib/notificationApi";

export type NotificationItem = {
  id: string;
  event_type: string;
  sender_username: string | null;
  receiver_username: string | null;
  project_id: string | null;
  issue_id: string | null;
  comment_id: string | null;
  delivery_status: string;
  body: string | null;
  created_at: string;
};

const EVENT_LABELS: Record<string, string> = {
  "project.member_added": "Member added to project",
  "issue.assigned": "Issue assigned",
  "issue.status_changed": "Issue status changed",
  "issue.priority_changed": "Issue priority changed",
  "comment.user_mentioned": "You were mentioned",
};

export function formatNotificationEvent(eventType: string): string {
  return EVENT_LABELS[eventType] ?? eventType;
}

/** First line of stored body is usually the email subject / title. */
export function notificationTitle(n: NotificationItem): string {
  const line = n.body?.split("\n")[0]?.trim();
  if (line) {
    return line;
  }
  return formatNotificationEvent(n.event_type);
}

export async function fetchLatestNotifications(limit = 40): Promise<NotificationItem[]> {
  const { data } = await notificationApi.get<NotificationItem[]>("/notification", {
    params: { limit },
  });
  return data;
}
