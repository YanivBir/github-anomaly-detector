from abc import ABC, abstractmethod
from typing import Any, Iterable
from domain.anomalies import Anomaly


class BaseRule(ABC):
    """
    Abstract base class for all anomaly detection rules.
    
    This class defines the interface that all rules must implement,
    following the Strategy pattern for extensibility. To create a new rule:
    
    1. Inherit from BaseRule
    2. Implement name() to return a unique rule identifier
    3. Implement evaluate() to check events and return anomalies
    
    The evaluate method should return an empty iterable if no anomalies
    are detected, or an iterable of Anomaly objects if suspicious behavior
    is found.
    """
    
    @abstractmethod
    def name(self) -> str:
        """
        Return a unique identifier for this rule.
        
        Returns:
            String identifier for the rule (e.g., "push_between_14_16")
        """
        ...
    
    @abstractmethod
    def evaluate(self, event: Any) -> Iterable[Anomaly]:
        """
        Evaluate an event and return any detected anomalies.
        
        This method should check if the event matches the rule's criteria
        and return Anomaly objects for any suspicious behavior detected.
        
        Args:
            event: Domain event to evaluate (PushEvent, TeamCreatedEvent, etc.)
            
        Returns:
            Iterable of Anomaly objects (empty if no anomalies detected)
        """
        ...

