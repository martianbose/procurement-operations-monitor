from datetime import date, datetime, timezone
from procurement_monitor.analysis import order_insight, supplier_scores
from procurement_monitor.models import PurchaseOrder, Supplier


def order(status="shipped", expected=date(2026,7,25), delivered=None):
    return PurchaseOrder("PO-1","SUP-1","Ops","Parts",1000,status,date(2026,7,20),expected,delivered,9.0,datetime.now(timezone.utc))


def test_overdue_active_order():
    insight=order_insight(order(),date(2026,7,26))
    assert insight["delivery_status"]=="overdue"
    assert insight["outstanding_value"]==1000


def test_supplier_score_uses_delivery_and_quality():
    supplier=Supplier("SUP-1","Supplier","Parts","s@example.com",8)
    scores=supplier_scores([supplier],[order("delivered",date(2026,7,25),date(2026,7,24))])
    assert scores[0]["reliability_score"]==100
    assert scores[0]["overall_score"]==96
