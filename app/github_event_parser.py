from datetime import datetime, timezone
from typing import Optional, Union
from domain.events import (
    PushEvent,
    TeamCreatedEvent,
    RepositoryCreatedEvent,
    RepositoryDeletedEvent
)


# GitHub webhook event types
EVENT_TYPE_PUSH = "push"
EVENT_TYPE_TEAM = "team"
EVENT_TYPE_REPOSITORY = "repository"

# GitHub action types
ACTION_CREATED = "created"
ACTION_DELETED = "deleted"


from typing import Union

def parse_github_event(event_type: str, payload: dict) -> Optional[
    Union[PushEvent, TeamCreatedEvent, RepositoryCreatedEvent, RepositoryDeletedEvent]
]:
    """
    Convert a GitHub webhook payload into a domain event object.
    
    This function acts as an adapter between GitHub's webhook format and
    our domain model, following the Adapter pattern. It handles validation
    and transformation of GitHub-specific data structures.
    
    To support new GitHub event types:
    1. Add the new event type constant
    2. Add a new if block to parse the payload
    3. Return the appropriate domain event class
    
    Args:
        event_type: GitHub event type (e.g., "push", "team", "repository")
        payload: GitHub webhook payload dictionary
        
    Returns:
        Domain event object if parsing succeeds, None if event is unsupported
        
    Raises:
        KeyError: If required fields are missing from payload
        ValueError: If timestamp parsing fails
    """
    
    # Push Events
    if event_type == EVENT_TYPE_PUSH:
        return _parse_push_event(payload)
    
    # Team Created Event
    if event_type == EVENT_TYPE_TEAM:
        return _parse_team_event(payload)
    
    # Repository Created or Deleted
    if event_type == EVENT_TYPE_REPOSITORY:
        return _parse_repository_event(payload)
    
    # Unsupported event
    return None


def _parse_push_event(payload: dict) -> Optional[PushEvent]:
    """
    Parse a GitHub push event payload into a PushEvent domain object.
    
    Args:
        payload: GitHub push event payload
        
    Returns:
        PushEvent if parsing succeeds, None otherwise
    """
    try:
        # Extract timestamp from head_commit if available
        timestamp = datetime.now(timezone.utc)
        if payload.get("head_commit") and payload["head_commit"].get("timestamp"):
            timestamp_str = payload["head_commit"]["timestamp"].replace("Z", "+00:00")
            timestamp = datetime.fromisoformat(timestamp_str)
        
        return PushEvent(
            pusher=payload["pusher"]["name"],
            repo_name=payload["repository"]["full_name"],
            pushed_at=timestamp,
        )
    except (KeyError, ValueError) as e:
        # Log error in production, return None for graceful degradation
        return None


def _parse_team_event(payload: dict) -> Optional[TeamCreatedEvent]:
    """
    Parse a GitHub team event payload into a TeamCreatedEvent domain object.
    
    Args:
        payload: GitHub team event payload
        
    Returns:
        TeamCreatedEvent if action is "created", None otherwise
    """
    if payload.get("action") != ACTION_CREATED:
        return None
    
    try:
        return TeamCreatedEvent(
            team_name=payload["team"]["name"],
            created_at=datetime.now(timezone.utc),
        )
    except (KeyError, ValueError):
        return None


def _parse_repository_event(payload: dict) -> Optional[
    Union[RepositoryCreatedEvent, RepositoryDeletedEvent]
]:
    """
    Parse a GitHub repository event payload into a domain event object.
    
    Args:
        payload: GitHub repository event payload
        
    Returns:
        RepositoryCreatedEvent or RepositoryDeletedEvent based on action,
        None if action is unsupported or required fields are missing
    """
    try:
        repo_id = payload["repository"]["id"]
        repo_name = payload["repository"]["full_name"]
        action = payload.get("action")
        timestamp = datetime.now(timezone.utc)
        
        if action == ACTION_CREATED:
            return RepositoryCreatedEvent(
                repo_id=repo_id,
                repo_name=repo_name,
                created_at=timestamp,
            )
        
        if action == ACTION_DELETED:
            return RepositoryDeletedEvent(
                repo_id=repo_id,
                repo_name=repo_name,
                deleted_at=timestamp,
            )
        
        return None
    except (KeyError, ValueError):
        return None

