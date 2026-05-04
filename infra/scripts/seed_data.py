"""
Shared seed constants: team users, projects, and volume settings.

Imported by seed_users.py and seed_projects.py (infra/scripts must be on sys.path).
"""

from __future__ import annotations

from uuid import UUID

ISSUES_PER_PROJECT = 20
COMMENTS_PER_ISSUE = 10
SEED_PASSWORD = "password123"
FAKER_SEED = 42_001


def _seed_user_id(n: int) -> UUID:
    """Fixed UUID for user n (1..10); stable across user_db and project_db."""
    return UUID(f"00000000-0000-4000-8000-{n:012x}")


# User-entered style fields only; ids are system-assigned constants for
# reproducibility.
# Use example.com (not .local / .test): special-use TLDs fail EmailStr /
# email-validator.
SEED_TEAM: tuple[dict, ...] = (
    {
        "id": _seed_user_id(1),
        "name": "Harsh",
        "username": "harsh",
        "email": "harsh@example.com",
    },
    {
        "id": _seed_user_id(2),
        "name": "Yash",
        "username": "yash",
        "email": "yash@example.com",
    },
    {
        "id": _seed_user_id(3),
        "name": "Karan",
        "username": "karan",
        "email": "karan@example.com",
    },
    {
        "id": _seed_user_id(4),
        "name": "Shashank",
        "username": "shashank",
        "email": "shashank@example.com",
    },
    {
        "id": _seed_user_id(5),
        "name": "Anushka",
        "username": "anushka",
        "email": "anushka@example.com",
    },
    {
        "id": _seed_user_id(6),
        "name": "Priya",
        "username": "priya",
        "email": "priya@example.com",
    },
    {
        "id": _seed_user_id(7),
        "name": "Rahul",
        "username": "rahul",
        "email": "rahul@example.com",
    },
    {
        "id": _seed_user_id(8),
        "name": "Neha",
        "username": "neha",
        "email": "neha@example.com",
    },
    {
        "id": _seed_user_id(9),
        "name": "Amit",
        "username": "amit",
        "email": "amit@example.com",
    },
    {
        "id": _seed_user_id(10),
        "name": "Sneha",
        "username": "sneha",
        "email": "sneha@example.com",
    },
)

SEED_PROJECTS: tuple[dict, ...] = (
    {
        "title": "Media Review System",
        "description": (
            "Review, approve, and publish media assets with clear reviewer roles."
        ),
    },
    {
        "title": "Real Time Discussion Forum",
        "description": (
            "Live threads, moderation tools, and escalation for community discussions."
        ),
    },
    {
        "title": "Issue Tracker",
        "description": (
            "Backlog, sprints, and delivery tracking for engineering and product."
        ),
    },
    {
        "title": "Customer Support Portal",
        "description": (
            "Tickets, SLAs, and knowledge base articles for support engineers."
        ),
    },
    {
        "title": "Mobile Release Train",
        "description": (
            "Coordinate store submissions, QA sign-off, and rollout milestones."
        ),
    },
)

ISSUE_TYPES_CYCLE = ("TASK", "BUG", "STORY", "TASK", "INCIDENT", "TEST", "EPIC")
STATUS_CYCLE = ("TODO", "IN_PROGRESS", "IN_REVIEW", "BLOCKED", "TODO", "SUCCESS")
PRIORITY_CYCLE = ("LOW", "MEDIUM", "HIGH", "CRITICAL", "MEDIUM", "LOW")
