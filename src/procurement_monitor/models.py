from dataclasses import dataclass
from datetime import date, datetime


@dataclass(frozen=True, slots=True)
class Supplier:
    supplier_id: str
    name: str
    category: str
    contact_email: str
    quality_score: float


@dataclass(frozen=True, slots=True)
class PurchaseOrder:
    order_id: str
    supplier_id: str
    department: str
    description: str
    amount: float
    status: str
    ordered_on: date
    expected_delivery: date
    delivered_on: date | None
    received_quality: float | None
    created_at: datetime
