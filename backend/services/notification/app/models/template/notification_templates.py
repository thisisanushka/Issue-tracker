"""HTML email templates for Kafka notification events."""

import html


def _wrap_html(title: str, inner: str) -> str:
    return f"""<!DOCTYPE html>
<html lang="en">
<head><meta charset="UTF-8"></head>
<body style="margin:0;padding:0;background:#f4f4f5;font-family:Arial,sans-serif;">
  <table width="100%" cellpadding="0" cellspacing="0">
    <tr>
      <td align="center" style="padding:32px 16px;">
        <table width="560" cellpadding="0" cellspacing="0"
               style="background:#ffffff;border-radius:8px;border:1px solid #e4e4e7;">
          <tr>
            <td style="background:#18181b;padding:20px 28px;">
              <span
                style="color:#ffffff;font-size:16px;font-weight:bold;"
              >Notification Service</span>
            </td>
          </tr>
          <tr><td style="padding:28px;">{inner}</td></tr>
          <tr>
            <td style="padding:16px 28px;border-top:1px solid #e4e4e7;">
              <p style="margin:0;color:#a1a1aa;font-size:12px;">
                This is an automated notification.
              </p>
            </td>
          </tr>
        </table>
      </td>
    </tr>
  </table>
</body>
</html>"""


def render_member_added(
    *, project_title: str, actor_name: str, member_name: str, role: str
) -> tuple[str, str]:
    pt, an, mn, rl = (
        html.escape(project_title),
        html.escape(actor_name),
        html.escape(member_name),
        html.escape(role),
    )
    subject = f"You were added to {project_title}"
    inner = f"""
      <p style="margin:0 0 8px;color:#71717a;font-size:13px;">PROJECT</p>
      <h2 style="margin:0 0 16px;color:#18181b;font-size:20px;">{pt}</h2>
      <p style="color:#3f3f46;font-size:14px;line-height:1.6;">
        <strong>{an}</strong> added <strong>{mn}</strong> to the project
        (role: {rl}).
      </p>
    """
    return subject, _wrap_html(subject, inner)


def render_issue_assigned(
    *,
    issue_title: str,
    project_title: str,
    assignee_name: str,
    actor_name: str,
) -> tuple[str, str]:
    it, pt, asn, an = (
        html.escape(issue_title),
        html.escape(project_title),
        html.escape(assignee_name),
        html.escape(actor_name),
    )
    subject = f"[Assigned] {issue_title}"
    inner = f"""
      <p style="margin:0 0 8px;color:#71717a;font-size:13px;">ISSUE ASSIGNED</p>
      <h2 style="margin:0 0 16px;color:#18181b;font-size:20px;">{it}</h2>
      <p style="color:#3f3f46;font-size:14px;">Project: <strong>{pt}</strong></p>
      <p style="color:#3f3f46;font-size:14px;">Assigned to
        <strong>{asn}</strong> by <strong>{an}</strong>.</p>
    """
    return subject, _wrap_html(subject, inner)


def render_status_changed(
    *,
    issue_title: str,
    project_title: str,
    old_status: str,
    new_status: str,
    actor_name: str,
) -> tuple[str, str]:
    it, pt, os_, ns, an = (
        html.escape(issue_title),
        html.escape(project_title),
        html.escape(old_status),
        html.escape(new_status),
        html.escape(actor_name),
    )
    subject = f"[Status] {issue_title}: {new_status}"
    inner = f"""
      <p style="margin:0 0 8px;color:#71717a;font-size:13px;">STATUS CHANGED</p>
      <h2 style="margin:0 0 16px;color:#18181b;font-size:20px;">{it}</h2>
      <p style="color:#3f3f46;font-size:14px;">Project: <strong>{pt}</strong></p>
      <p style="color:#3f3f46;font-size:14px;">{os_} → <strong>{ns}</strong></p>
      <p style="color:#3f3f46;font-size:14px;">Changed by <strong>{an}</strong>.</p>
    """
    return subject, _wrap_html(subject, inner)


def render_priority_changed(
    *,
    issue_title: str,
    project_title: str,
    old_priority: str,
    new_priority: str,
    actor_name: str,
) -> tuple[str, str]:
    it, pt, op, np, an = (
        html.escape(issue_title),
        html.escape(project_title),
        html.escape(old_priority),
        html.escape(new_priority),
        html.escape(actor_name),
    )
    subject = f"[Priority] {issue_title}: {new_priority}"
    inner = f"""
      <p style="margin:0 0 8px;color:#71717a;font-size:13px;">PRIORITY CHANGED</p>
      <h2 style="margin:0 0 16px;color:#18181b;font-size:20px;">{it}</h2>
      <p style="color:#3f3f46;font-size:14px;">Project: <strong>{pt}</strong></p>
      <p style="color:#3f3f46;font-size:14px;">{op} → <strong>{np}</strong></p>
      <p style="color:#3f3f46;font-size:14px;">Changed by <strong>{an}</strong>.</p>
    """
    return subject, _wrap_html(subject, inner)


def render_password_reset(
    *, username: str, reset_url: str, expires_in_minutes: int
) -> tuple[str, str]:
    un = html.escape(username)
    url = html.escape(reset_url)
    subject = "Reset your password"
    inner = f"""
      <p style="margin:0 0 8px;color:#71717a;font-size:13px;">PASSWORD RESET</p>
      <h2 style="margin:0 0 16px;color:#18181b;font-size:20px;">Hi {un},</h2>
      <p style="color:#3f3f46;font-size:14px;line-height:1.6;">
        Click the button below to reset your password. This link expires in
        <strong>{expires_in_minutes} minutes</strong>.
      </p>
      <p style="margin:24px 0;">
        <a href="{url}"
           style="background:#18181b;color:#ffffff;text-decoration:none;
                  padding:10px 20px;border-radius:6px;font-size:14px;font-weight:bold;">
          Reset Password
        </a>
      </p>
      <p style="color:#71717a;font-size:13px;">
        If you did not request this, you can safely ignore this email.
      </p>
    """
    return subject, _wrap_html(subject, inner)


def render_mention(
    *,
    issue_title: str,
    project_title: str,
    actor_name: str,
    mentioned_name: str,
    snippet: str,
) -> tuple[str, str]:
    it, pt, an, mn = (
        html.escape(issue_title),
        html.escape(project_title),
        html.escape(actor_name),
        html.escape(mentioned_name),
    )
    safe_snippet = html.escape(snippet)
    subject = f"{actor_name} mentioned you in {issue_title}"
    bq_style = (
        "border-left:3px solid #e4e4e7;padding-left:12px;color:#52525b;font-size:14px"
    )
    inner = f"""
      <p style="margin:0 0 8px;color:#71717a;font-size:13px;">MENTION</p>
      <h2 style="margin:0 0 16px;color:#18181b;font-size:20px;">{it}</h2>
      <p style="color:#3f3f46;font-size:14px;">Project: <strong>{pt}</strong></p>
      <p style="color:#3f3f46;font-size:14px;">
        <strong>{an}</strong> mentioned <strong>{mn}</strong>.
      </p>
      <blockquote style="{bq_style}">
        {safe_snippet}
      </blockquote>
    """
    return subject, _wrap_html(subject, inner)
