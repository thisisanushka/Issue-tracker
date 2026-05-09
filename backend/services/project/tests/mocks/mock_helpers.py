"""Reusable mock helpers for project/issue/comment unit tests."""

from dataclasses import dataclass
from unittest.mock import AsyncMock


@dataclass(slots=True)
class ProjectRepoMocks:
    get_project_by_id: AsyncMock
    get_membership: AsyncMock
    create_project_in_db: AsyncMock
    add_member: AsyncMock
    list_project_members: AsyncMock
    get_user_projects: AsyncMock
    get_member_email: AsyncMock


def build_project_repo_mocks() -> ProjectRepoMocks:
    """Purpose: bundle of project repository mocks reused across services tests.

    Usage example:
    repos = build_project_repo_mocks();
            repos.get_project_by_id.return_value = obj
    Dependency isolated: project repository layer.
    Sync/async compatibility: async.
    """
    return ProjectRepoMocks(
        get_project_by_id=AsyncMock(name="get_project_by_id"),
        get_membership=AsyncMock(name="get_membership"),
        create_project_in_db=AsyncMock(name="create_project_in_db"),
        add_member=AsyncMock(name="add_member"),
        list_project_members=AsyncMock(name="list_project_members"),
        get_user_projects=AsyncMock(name="get_user_projects"),
        get_member_email=AsyncMock(name="get_member_email"),
    )


@dataclass(slots=True)
class IssueCommentRepoMocks:
    get_issue_by_id: AsyncMock
    get_issues_by_project: AsyncMock
    create_issue: AsyncMock
    update_issue: AsyncMock
    increment_project_total_issues: AsyncMock
    get_comments_for_issue: AsyncMock
    get_labels_for_issue: AsyncMock
    get_labels_for_issues_batch: AsyncMock
    create_comment: AsyncMock
    get_comment_by_id: AsyncMock
    update_comment: AsyncMock
    soft_delete_comment: AsyncMock
    search_users_for_mentions: AsyncMock
    get_project_members_by_usernames: AsyncMock


def build_issue_comment_repo_mocks() -> IssueCommentRepoMocks:
    """Purpose: centralized async repo mocks for issue/comment tests.

    Usage example: issue_repos = build_issue_comment_repo_mocks()
    Dependency isolated: issue and comment repository dependencies.
    Sync/async compatibility: async.
    """
    return IssueCommentRepoMocks(
        get_issue_by_id=AsyncMock(name="get_issue_by_id"),
        get_issues_by_project=AsyncMock(name="get_issues_by_project"),
        create_issue=AsyncMock(name="create_issue"),
        update_issue=AsyncMock(name="update_issue"),
        increment_project_total_issues=AsyncMock(name="increment_project_total_issues"),
        get_comments_for_issue=AsyncMock(name="get_comments_for_issue"),
        get_labels_for_issue=AsyncMock(name="get_labels_for_issue"),
        get_labels_for_issues_batch=AsyncMock(name="get_labels_for_issues_batch"),
        create_comment=AsyncMock(name="create_comment"),
        get_comment_by_id=AsyncMock(name="get_comment_by_id"),
        update_comment=AsyncMock(name="update_comment"),
        soft_delete_comment=AsyncMock(name="soft_delete_comment"),
        search_users_for_mentions=AsyncMock(name="search_users_for_mentions"),
        get_project_members_by_usernames=AsyncMock(
            name="get_project_members_by_usernames"
        ),
    )


@dataclass(slots=True)
class TransportMocks:
    kafka_send: AsyncMock
    publish_notification: AsyncMock


def build_transport_mocks() -> TransportMocks:
    """Purpose: isolate kafka/event side-effects in service unit tests.

    Usage example: tx = build_transport_mocks(); tx.kafka_send.assert_not_called()
    Dependency isolated: Kafka producer + notification publisher.
    Sync/async compatibility: async.
    """
    return TransportMocks(
        kafka_send=AsyncMock(name="kafka_send"),
        publish_notification=AsyncMock(name="publish_notification"),
    )
