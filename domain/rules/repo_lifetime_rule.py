from typing import Any, Iterable
from datetime import timedelta
from domain.rules.base import BaseRule
from domain.anomalies import Anomaly
from domain.events import RepositoryCreatedEvent, RepositoryDeletedEvent
from services.repo_state_store import RepoStateStore


# Threshold for suspicious repository lifetime (in minutes)
SUSPICIOUS_LIFETIME_MINUTES = 10


class RepoLifetimeRule(BaseRule):
    """
    Rule that detects repositories created and deleted within a short time period.
    
    This rule tracks repository creation and deletion events to identify
    suspicious patterns. Repositories that are deleted within a short time
    (default: 10 minutes) of creation may indicate:
    - Data exfiltration attempts
    - Test repositories used for malicious purposes
    - Automated cleanup of evidence
    
    This rule requires a RepoStateStore to track creation timestamps.
    """
    
    def __init__(self, store: RepoStateStore) -> None:
        """
        Initialize the rule with a state store for tracking repository creation.
        
        Args:
            store: RepoStateStore instance for tracking repository lifetimes
        """
        self.store = store
    
    def name(self) -> str:
        """Return the rule identifier."""
        return "repo_created_and_deleted_quickly"
    
    def evaluate(self, event: Any) -> Iterable[Anomaly]:
        """
        Evaluate repository creation/deletion events for suspicious patterns.
        
        This method tracks creation events and checks deletion events against
        the suspicious lifetime threshold.
        
        Args:
            event: Domain event (RepositoryCreatedEvent or RepositoryDeletedEvent)
            
        Returns:
            List containing one Anomaly if repository lifetime is suspicious,
            empty list otherwise.
        """
        # Track creation
        if isinstance(event, RepositoryCreatedEvent):
            self.store.mark_created(event.repo_id, event.created_at)
            return []
        
        # Check deletion
        if isinstance(event, RepositoryDeletedEvent):
            created_at = self.store.pop_created_at(event.repo_id)
            if not created_at:
                # Repository was created before tracking started
                return []
            
            lifetime = event.deleted_at - created_at
            suspicious_threshold = timedelta(minutes=SUSPICIOUS_LIFETIME_MINUTES)
            
            if lifetime < suspicious_threshold:
                lifetime_minutes = lifetime.total_seconds() / 60
                return [
                    Anomaly(
                        rule_name=self.name(),
                        description=(
                            f"Repository '{event.repo_name}' was created and deleted "
                            f"within {lifetime_minutes:.1f} minutes "
                            f"(threshold: {SUSPICIOUS_LIFETIME_MINUTES} minutes)"
                        ),
                        repository=event.repo_name,
                        timestamp=event.deleted_at
                    )
                ]
        return []

