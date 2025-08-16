from dataclasses import dataclass


@dataclass
class BillingData:
    user: str
    total: float
