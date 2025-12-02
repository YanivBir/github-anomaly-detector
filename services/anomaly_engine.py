from typing import Any, List
from domain.rules.base import BaseRule
from domain.anomalies import Anomaly


class AnomalyEngine:
    """
    Core anomaly detection engine that processes events through registered rules.
    
    This class follows the Strategy pattern, allowing easy extension by adding
    new rule implementations. Rules are evaluated independently and can return
    multiple anomalies per event.
    
    Example:
        To add a new rule, simply create a class inheriting from BaseRule
        and add it to the rules list:
        
        engine = AnomalyEngine([
            PushTimeRule(),
            HackerTeamRule(),
            YourNewRule(),
        ])
    """
    
    def __init__(self, rules: List[BaseRule]):
        """
        Initialize the anomaly engine with a list of detection rules.
        
        Args:
            rules: List of rule instances to evaluate events against.
        """
        self.rules = rules
    
    def process_event(self, event: Any) -> List[Anomaly]:
        """
        Process an event through all registered rules and return detected anomalies.
        
        Args:
            event: Domain event to evaluate (PushEvent, TeamCreatedEvent, etc.)
            
        Returns:
            List of detected anomalies from all rules. Empty list if no anomalies found.
        """
        anomalies: List[Anomaly] = []
        for rule in self.rules:
            anomalies.extend(rule.evaluate(event))
        return anomalies

