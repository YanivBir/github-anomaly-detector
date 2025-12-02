from datetime import datetime
from typing import Dict, Optional


class RepoStateStore:
    """
    State store for tracking repository creation timestamps.
    
    This class maintains an in-memory cache of when repositories were created,
    allowing rules to correlate creation and deletion events. In a production
    system, this could be replaced with a persistent storage solution (database,
    Redis, etc.) for distributed systems.
    
    The store uses a dictionary keyed by repository ID for O(1) lookups.
    """
    
    def __init__(self) -> None:
        """Initialize an empty state store."""
        self._created_at: Dict[int, datetime] = {}
    
    def mark_created(self, repo_id: int, created_at: datetime) -> None:
        """
        Record when a repository was created.
        
        Args:
            repo_id: Unique identifier for the repository
            created_at: Timestamp when the repository was created
        """
        self._created_at[repo_id] = created_at
    
    def pop_created_at(self, repo_id: int) -> Optional[datetime]:
        """
        Retrieve and remove the creation timestamp for a repository.
        
        Args:
            repo_id: Unique identifier for the repository
            
        Returns:
            Creation timestamp if found, None otherwise
        """
        return self._created_at.pop(repo_id, None)

