from datetime import date
from .models import PurchaseOrder, Supplier


def order_insight(order: PurchaseOrder, today: date | None = None) -> dict[str, object]:
    current = today or date.today()
    closed = order.status in {"delivered", "cancelled"}
    days = (order.expected_delivery - current).days
    if order.status == "delivered":
        delivery_status = "late" if order.delivered_on and order.delivered_on > order.expected_delivery else "on-time"
    elif order.status == "cancelled":
        delivery_status = "cancelled"
    elif days < 0:
        delivery_status = "overdue"
    elif days <= 2:
        delivery_status = "due-soon"
    else:
        delivery_status = "scheduled"
    return {"delivery_status": delivery_status, "days_until_delivery": days, "outstanding_value": 0 if closed else order.amount}


def supplier_scores(suppliers: list[Supplier], orders: list[PurchaseOrder]) -> list[dict[str, object]]:
    results = []
    for supplier in suppliers:
        delivered = [x for x in orders if x.supplier_id == supplier.supplier_id and x.status == "delivered"]
        on_time = sum(x.delivered_on and x.delivered_on <= x.expected_delivery for x in delivered)
        reliability = round(on_time / len(delivered) * 100, 1) if delivered else 100.0
        quality_values = [x.received_quality for x in delivered if x.received_quality is not None]
        quality = round(sum(quality_values) / len(quality_values), 1) if quality_values else supplier.quality_score
        overall = round(reliability * .6 + quality * 10 * .4, 1)
        results.append({"supplier_id": supplier.supplier_id, "name": supplier.name, "category": supplier.category, "reliability_score": reliability, "quality_score": quality, "overall_score": overall, "order_count": sum(x.supplier_id == supplier.supplier_id for x in orders)})
    return sorted(results, key=lambda x: x["overall_score"], reverse=True)
