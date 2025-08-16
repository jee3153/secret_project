from dataclasses import dataclass
import datetime


@dataclass
class JourneyData:
    station: str
    direction: str
    timestamp: datetime.datetime
