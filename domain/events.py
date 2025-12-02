from dataclasses import dataclass
from datetime import datetime

@dataclass
class PushEvent:
    pusher: str
    repo_name: str
    pushed_at: datetime

@dataclass
class TeamCreatedEvent:
    team_name: str
    created_at: datetime

@dataclass
class RepositoryCreatedEvent:
    repo_id: int
    repo_name: str
    created_at: datetime

@dataclass
class RepositoryDeletedEvent:
    repo_id: int
    repo_name: str
    deleted_at: datetime

