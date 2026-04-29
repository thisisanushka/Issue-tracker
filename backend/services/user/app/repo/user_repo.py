"""Database operations for user records in auth flows.

These helpers keep query logic separate from route and service layers.
"""

from uuid import UUID

from app.db.schemas.user import Role, User
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession


async def get_user_by_email(db: AsyncSession, email: str) -> User | None:
    """Fetch a user by email address.

    Returns None when no matching row exists.
    """
    result = await db.execute(select(User).where(User.email == email))
    return result.scalar_one_or_none()


async def get_user_by_username(db: AsyncSession, username: str) -> User | None:
    """Fetch a user by username.

    Returns None when no matching row exists.
    """
    result = await db.execute(select(User).where(User.username == username))
    return result.scalar_one_or_none()


async def get_user_by_id(db: AsyncSession, user_id: UUID) -> User | None:
    """Fetch a user by primary key UUID.

    Returns None when no matching row exists.
    """
    result = await db.execute(select(User).where(User.id == user_id))
    return result.scalar_one_or_none()


async def create_google_user(
    db: AsyncSession,
    *,
    email: str,
    google_sub: str,
    username: str,
    avatar: str | None,
) -> User:
    """Create a new user initialized from Google identity claims.

    The new account is assigned the default developer role.
    """
    user = User(
        email=email,
        google_sub=google_sub,
        username=username,
        avatar=avatar,
        role=Role.DEVELOPER,
    )
    db.add(user)
    await db.flush()
    await db.refresh(user)
    return user


async def update_google_profile(
    db: AsyncSession,
    *,
    user: User,
    google_sub: str,
    avatar: str | None,
) -> User:
    """Update Google-specific profile fields for an existing user.

    Keeps linked subject id and avatar synchronized with provider data.
    """
    user.google_sub = google_sub
    user.avatar = avatar
    await db.flush()
    await db.refresh(user)
    return user


async def create_email_user(
    db: AsyncSession,
    *,
    email: str,
    password_hash: str,
    username: str,
) -> User:
    """Create a new user registered via email and password.

    The new account is assigned the default developer role.
    """
    user = User(
        email=email,
        password=password_hash,
        username=username,
        role=Role.DEVELOPER,
    )
    db.add(user)
    await db.flush()
    await db.refresh(user)
    return user
