"""Route Kafka notification events to email delivery.

Payloads must include ``recipient``: ``{ user_id, username, email }`` with ``email``
resolved by Project Service (Notification Service does not query the project database).
"""

import asyncio
from typing import Any
from uuid import UUID

from app.core.config import settings
from app.core.logger import logger
from app.db.schemas.notification import Notification
from app.models.template import notification_templates as templates
from app.repo.notification_repo import insert_notification_idempotent
from app.service.email_service import send_email
from sqlalchemy import update
from sqlalchemy.ext.asyncio import AsyncSession


def _uuid(s: str, field: str) -> UUID:
    try:
        return UUID(str(s))
    except (ValueError, TypeError) as exc:
        raise ValueError(f"invalid uuid for {field}") from exc


def _actor_name(payload: dict[str, Any]) -> str:
    actor = payload.get("actor") or {}
    return str(actor.get("username") or actor.get("user_id") or "Someone")


def _parse_recipient(payload: dict[str, Any]) -> tuple[UUID, str, str]:
    """Return (user_id, username, email).

    Empty email: consumer marks SKIPPED.
    """
    rec = payload.get("recipient") or {}
    uid_raw = rec.get("user_id")
    if not uid_raw:
        raise ValueError("missing recipient.user_id")
    user_id = _uuid(uid_raw, "recipient.user_id")
    username = str(rec.get("username") or "")
    email = str(rec.get("email") or "").strip()
    return user_id, username, email


async def _send_with_retries(*, to_email: str, subject: str, html: str) -> None:
    last_exc: Exception | None = None
    for attempt in range(1, settings.SMTP_MAX_ATTEMPTS + 1):
        try:
            await asyncio.to_thread(
                send_email,
                to_email=to_email,
                subject=subject,
                body=html,
                is_html=True,
            )
            return
        except Exception as exc:
            last_exc = exc
            logger.warning(
                "SMTP attempt {}/{} failed for {}: {}",
                attempt,
                settings.SMTP_MAX_ATTEMPTS,
                to_email,
                exc,
            )
            if attempt < settings.SMTP_MAX_ATTEMPTS:
                await asyncio.sleep(0.5 * attempt)
    if last_exc:
        raise last_exc


async def handle_notification_event(db: AsyncSession, message: dict[str, Any]) -> None:
    event_name = message.get("event")
    payload = message.get("payload") or {}
    meta = message.get("meta") or {}

    if not event_name:
        raise ValueError("missing event")
    event_id_raw = meta.get("event_id")
    if not event_id_raw:
        raise ValueError("missing meta.event_id")

    kafka_event_id = _uuid(event_id_raw, "meta.event_id")
    actor = payload.get("actor") or {}
    sender_id = (
        _uuid(actor["user_id"], "actor.user_id") if actor.get("user_id") else None
    )
    sender_username = str(actor.get("username") or "")

    receiver_id, receiver_username, receiver_email = _parse_recipient(payload)

    project_id: str | None = None
    issue_id: str | None = None
    comment_id: UUID | None = None
    subject: str = "Notification"
    html: str = "<p>Notification</p>"

    if event_name == settings.KAFKA_EVENT_NOTIFICATION_MEMBER_ADDED:
        project = payload.get("project") or {}
        project_id = str(project.get("project_id") or "")
        if not project_id:
            raise ValueError("missing project.project_id")
        member = payload.get("member") or {}
        role = str(payload.get("role") or "")
        pt = str(project.get("title") or project_id)
        display_name = str(member.get("username") or receiver_username or receiver_id)
        subject, html = templates.render_member_added(
            project_title=pt,
            actor_name=_actor_name(payload),
            member_name=display_name,
            role=role,
        )

    elif event_name == settings.KAFKA_EVENT_NOTIFICATION_ISSUE_ASSIGNED:
        project = payload.get("project") or {}
        project_id = str(project.get("project_id") or "")
        if not project_id:
            raise ValueError("missing project.project_id")
        issue = payload.get("issue") or {}
        assignee = payload.get("assignee") or {}
        issue_id = str(issue.get("issue_id") or "")
        pt = str(project.get("title") or project_id)
        it = str(issue.get("title") or issue_id)
        assignee_name = str(assignee.get("username") or receiver_username)
        subject, html = templates.render_issue_assigned(
            issue_title=it,
            project_title=pt,
            assignee_name=assignee_name,
            actor_name=_actor_name(payload),
        )

    elif event_name == settings.KAFKA_EVENT_NOTIFICATION_ISSUE_STATUS:
        project = payload.get("project") or {}
        project_id = str(project.get("project_id") or "")
        if not project_id:
            raise ValueError("missing project.project_id")
        issue = payload.get("issue") or {}
        issue_id = str(issue.get("issue_id") or "")
        pt = str(project.get("title") or project_id)
        it = str(issue.get("title") or issue_id)
        subject, html = templates.render_status_changed(
            issue_title=it,
            project_title=pt,
            old_status=str(payload.get("previous_status") or ""),
            new_status=str(payload.get("new_status") or ""),
            actor_name=_actor_name(payload),
        )

    elif event_name == settings.KAFKA_EVENT_NOTIFICATION_ISSUE_PRIORITY:
        project = payload.get("project") or {}
        project_id = str(project.get("project_id") or "")
        if not project_id:
            raise ValueError("missing project.project_id")
        issue = payload.get("issue") or {}
        issue_id = str(issue.get("issue_id") or "")
        pt = str(project.get("title") or project_id)
        it = str(issue.get("title") or issue_id)
        subject, html = templates.render_priority_changed(
            issue_title=it,
            project_title=pt,
            old_priority=str(payload.get("previous_priority") or ""),
            new_priority=str(payload.get("new_priority") or ""),
            actor_name=_actor_name(payload),
        )

    elif event_name == settings.KAFKA_EVENT_NOTIFICATION_COMMENT_MENTION:
        project = payload.get("project") or {}
        project_id = str(project.get("project_id") or "")
        if not project_id:
            raise ValueError("missing project.project_id")
        issue = payload.get("issue") or {}
        comment = payload.get("comment") or {}
        mentioned = payload.get("mentioned_user") or {}
        issue_id = str(issue.get("issue_id") or "")
        comment_id = _uuid(comment["comment_id"], "comment.comment_id")
        pt = str(project.get("title") or project_id)
        it = str(issue.get("title") or issue_id)
        snippet = str(comment.get("body_snippet") or "")
        mentioned_name = str(mentioned.get("username") or receiver_username)
        subject, html = templates.render_mention(
            issue_title=it,
            project_title=pt,
            actor_name=_actor_name(payload),
            mentioned_name=mentioned_name,
            snippet=snippet,
        )

    elif event_name == settings.KAFKA_EVENT_AUTH_PASSWORD_RESET:
        reset_url = str(payload.get("reset_url") or "")
        expires_in_minutes = int(payload.get("expires_in_minutes") or 60)
        subject, html = templates.render_password_reset(
            username=receiver_username,
            reset_url=reset_url,
            expires_in_minutes=expires_in_minutes,
        )

    else:
        raise ValueError(f"unknown event: {event_name}")

    body_store = f"{subject}\n{event_name}"

    nid = await insert_notification_idempotent(
        db,
        kafka_event_id=kafka_event_id,
        event_type=event_name,
        sender_id=sender_id,
        sender_username=sender_username or None,
        receiver_id=receiver_id,
        receiver_username=receiver_username or None,
        project_id=project_id,
        issue_id=issue_id,
        comment_id=comment_id,
        body=body_store,
    )
    await db.commit()

    if nid is None:
        logger.info("Duplicate kafka_event_id skipped | {}", kafka_event_id)
        return

    if not receiver_email:
        logger.warning(
            "Empty recipient.email for event {} user {}; marking SKIPPED",
            event_name,
            receiver_id,
        )
        await db.execute(
            update(Notification)
            .where(Notification.id == nid)
            .values(delivery_status="SKIPPED", receiver_email=None)
        )
        await db.commit()
        return

    await db.execute(
        update(Notification)
        .where(Notification.id == nid)
        .values(receiver_email=receiver_email)
    )
    await db.commit()

    try:
        await _send_with_retries(to_email=receiver_email, subject=subject, html=html)
        await db.execute(
            update(Notification)
            .where(Notification.id == nid)
            .values(delivery_status="SENT")
        )
        await db.commit()
    except Exception:
        await db.execute(
            update(Notification)
            .where(Notification.id == nid)
            .values(delivery_status="FAILED")
        )
        await db.commit()
        raise
