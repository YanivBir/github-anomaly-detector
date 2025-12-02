from typing import Any, Iterable
from domain.rules.base import BaseRule
from domain.anomalies import Anomaly
from domain.events import PushEvent


# Constants for suspicious time range (UTC)
SUSPICIOUS_START_HOUR = 14
SUSPICIOUS_END_HOUR = 16


class PushTimeRule(BaseRule):
    """
    Rule that detects pushes made during suspicious hours (14:00-16:00 UTC).
    
    This rule demonstrates time-based anomaly detection. Pushes during
    business hours (14:00-16:00 UTC) are flagged as potentially suspicious,
    as they may indicate unauthorized access or automated attacks.
    """
    
    def name(self) -> str:
        """Return the rule identifier."""
        return "push_between_14_16"
    
    def evaluate(self, event: Any) -> Iterable[Anomaly]:
        """
        Check if a push event occurred during suspicious hours.
        
        Args:
            event: Domain event (only PushEvent is evaluated)
            
        Returns:
            List containing one Anomaly if push is during suspicious hours,
            empty list otherwise.
        """
        if not isinstance(event, PushEvent):
            return []
        
        hour = event.pushed_at.hour
        if SUSPICIOUS_START_HOUR <= hour < SUSPICIOUS_END_HOUR:
            return [
                Anomaly(
                    rule_name=self.name(),
                    description=f"Push performed between {SUSPICIOUS_START_HOUR:02d}:00-{SUSPICIOUS_END_HOUR:02d}:00 UTC",
                    actor=event.pusher,
                    repository=event.repo_name,
                    timestamp=event.pushed_at
                )
            ]
        
        return []

