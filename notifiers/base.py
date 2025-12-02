from abc import ABC, abstractmethod
from typing import List
from domain.anomalies import Anomaly


class Notifier(ABC):
    """
    Abstract base class for all notification handlers.
    
    This class defines the interface for sending anomaly notifications,
    following the Strategy pattern for extensibility. To create a new notifier:
    
    1. Inherit from Notifier
    2. Implement notify() to handle anomaly notifications
    
    Example implementations could include:
    - EmailNotifier
    - SlackNotifier
    - WebhookNotifier
    - DatabaseNotifier
    """
    
    @abstractmethod
    def notify(self, anomalies: List[Anomaly]) -> None:
        """
        Send notifications for detected anomalies.
        
        Args:
            anomalies: List of Anomaly objects to notify about
        """
        ...

