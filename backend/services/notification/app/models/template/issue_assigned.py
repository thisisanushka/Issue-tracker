"""Email template for ISSUE_ASSIGNED notifications."""

from dataclasses import dataclass


@dataclass
class IssueAssignedContext:
    assigned_to: str
    assigned_by: str
    issue_title: str
    issue_body: str


def render(ctx: IssueAssignedContext) -> tuple[str, str]:
    """Return (subject, html_body) for an issue-assigned email."""

    subject = f"[Issue Assigned] {ctx.issue_title}"

    html = f"""
<!DOCTYPE html>
<html lang="en">
<head><meta charset="UTF-8"></head>
<body style="margin:0;padding:0;background:#f4f4f5;font-family:Arial,sans-serif;">
  <table width="100%" cellpadding="0" cellspacing="0">
    <tr>
      <td align="center" style="padding:32px 16px;">
        <table width="560" cellpadding="0" cellspacing="0"
               style="background:#ffffff;border-radius:8px;
                      border:1px solid #e4e4e7;overflow:hidden;">

          <!-- header -->
          <tr>
            <td style="background:#18181b;padding:20px 28px;">
              <span style="color:#ffffff;font-size:16px;font-weight:bold;">
                Notification Service
              </span>
            </td>
          </tr>

          <!-- body -->
          <tr>
            <td style="padding:28px;">
              <p style="margin:0 0 8px;color:#71717a;font-size:13px;">
                ISSUE ASSIGNED
              </p>
              <h2 style="margin:0 0 20px;color:#18181b;font-size:20px;">
                {ctx.issue_title}
              </h2>
              <p style="margin:0 0 20px;color:#3f3f46;font-size:14px;
                        line-height:1.6;">
                {ctx.issue_body}
              </p>
              <table cellpadding="0" cellspacing="0"
                     style="background:#f4f4f5;border-radius:6px;
                            padding:12px 16px;width:100%;">
                <tr>
                  <td style="color:#71717a;font-size:13px;">Assigned to</td>
                  <td style="color:#18181b;font-size:13px;
                             font-weight:bold;text-align:right;">
                    {ctx.assigned_to}
                  </td>
                </tr>
                <tr>
                  <td style="color:#71717a;font-size:13px;
                             padding-top:6px;">Assigned by</td>
                  <td style="color:#18181b;font-size:13px;
                             text-align:right;padding-top:6px;">
                    {ctx.assigned_by}
                  </td>
                </tr>
              </table>
            </td>
          </tr>

          <!-- footer -->
          <tr>
            <td style="padding:16px 28px;border-top:1px solid #e4e4e7;">
              <p style="margin:0;color:#a1a1aa;font-size:12px;">
                This is an automated notification. Please do not reply.
              </p>
            </td>
          </tr>

        </table>
      </td>
    </tr>
  </table>
</body>
</html>
"""

    return subject, html
