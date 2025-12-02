from typing import List
from notifiers.base import Notifier
from domain.anomalies import Anomaly


class ConsoleNotifier(Notifier):
    """
    Console-based notifier that prints anomalies to stdout.
    
    This is a simple implementation suitable for development and debugging.
    In production, consider using more robust notification channels like
    email, Slack, or a monitoring system.
    """
    
    def notify(self, anomalies: List[Anomaly]) -> None:
        """
        Print detected anomalies to the console.
        
        Args:
            anomalies: List of Anomaly objects to display
        """
        for anomaly in anomalies:
            print("=== ANOMALY DETECTED ===")
            print(f"Rule      : {anomaly.rule_name}")
            print(f"Desc      : {anomaly.description}")
            if anomaly.actor:
                print(f"Actor     : {anomaly.actor}")
            if anomaly.repository:
                print(f"Repository: {anomaly.repository}")
            if anomaly.timestamp:
                print(f"Timestamp : {anomaly.timestamp}")
            print("========================\n")

