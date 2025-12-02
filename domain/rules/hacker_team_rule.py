from typing import Any, Iterable
from domain.rules.base import BaseRule
from domain.anomalies import Anomaly
from domain.events import TeamCreatedEvent


SUSPICIOUS_PREFIX = "hacker"


class HackerTeamRule(BaseRule):
    """
    Rule that detects team creation with suspicious naming patterns.
    
    Teams with names starting with "hacker" (case-insensitive) are flagged
    as potentially malicious, as this may indicate social engineering attempts
    or unauthorized access attempts.
    """
    
    def name(self) -> str:
        """Return the rule identifier."""
        return "team_name_prefix_hacker"
    
    def evaluate(self, event: Any) -> Iterable[Anomaly]:
        """
        Check if a team was created with a suspicious name prefix.
        
        Args:
            event: Domain event (only TeamCreatedEvent is evaluated)
            
        Returns:
            List containing one Anomaly if team name is suspicious,
            empty list otherwise.
        """
        if not isinstance(event, TeamCreatedEvent):
            return []
        
        team_name_lower = event.team_name.lower()
        if team_name_lower.startswith(SUSPICIOUS_PREFIX):
            return [
                Anomaly(
                    rule_name=self.name(),
                    description=f'Team created with suspicious prefix: "{event.team_name}"',
                    timestamp=event.created_at
                )
            ]
        return []

