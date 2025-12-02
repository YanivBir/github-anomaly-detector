from dataclasses import dataclass
from datetime import datetime

@dataclass
class Anomaly:
    rule_name: str
    description: str
    actor: str | None = None
    repository: str | None = None
    timestamp: datetime | None = None

