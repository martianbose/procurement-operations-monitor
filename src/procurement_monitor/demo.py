from datetime import date, datetime, timedelta, timezone
from .database import ProcurementRepository
from .models import PurchaseOrder, Supplier


def seed_demo(store: ProcurementRepository) -> int:
    if store.suppliers():
        return 0
    suppliers = (
        Supplier("SUP-101", "Nexa Supply", "Technology", "orders@nexa.example", 9.2),
        Supplier("SUP-102", "PackWorks", "Packaging", "sales@packworks.example", 8.7),
        Supplier("SUP-103", "Motion Parts", "Maintenance", "service@motion.example", 8.9),
        Supplier("SUP-104", "PureFacility", "Facilities", "care@purefacility.example", 9.4),
    )
    for supplier in suppliers:
        store.add_supplier(supplier)
    today = date.today()
    now = datetime.now(timezone.utc)
    rows = (
        ("PO-4108", "SUP-101", "Technology", "Barcode scanners and charging docks", 18600, "shipped", -10, -1, None, None),
        ("PO-4107", "SUP-102", "Operations", "Shipping cartons and protective fill", 12400, "approved", -5, 2, None, None),
        ("PO-4106", "SUP-103", "Maintenance", "Conveyor drive belts", 8200, "pending-approval", -2, 8, None, None),
        ("PO-4105", "SUP-104", "Facilities", "Cleaning and safety supplies", 6750, "delivered", -14, -3, -4, 9.5),
        ("PO-4104", "SUP-102", "Operations", "Thermal label rolls", 9400, "delivered", -20, -8, -6, 8.1),
        ("PO-4103", "SUP-101", "Technology", "Mobile inventory terminals", 26000, "delivered", -35, -15, -15, 9.3),
        ("PO-4102", "SUP-103", "Maintenance", "Motor bearings and couplings", 14200, "shipped", -18, -4, None, None),
    )
    for identifier, supplier, department, description, amount, status, ordered, expected, delivered, quality in rows:
        store.add_order(PurchaseOrder(identifier, supplier, department, description, amount, status, today + timedelta(days=ordered), today + timedelta(days=expected), today + timedelta(days=delivered) if delivered is not None else None, quality, now))
    return len(rows)
