import sqlite3
from datetime import date, datetime
from pathlib import Path
from .models import PurchaseOrder, Supplier


class ProcurementRepository:
    def __init__(self, path: str | Path = "procurement.db") -> None:
        self.path = str(path)

    def connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.path)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        return connection

    def initialize(self) -> None:
        with self.connect() as connection:
            connection.executescript(
                """
                CREATE TABLE IF NOT EXISTS suppliers (
                    supplier_id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    category TEXT NOT NULL,
                    contact_email TEXT NOT NULL,
                    quality_score REAL NOT NULL CHECK (quality_score BETWEEN 0 AND 10)
                );
                CREATE TABLE IF NOT EXISTS purchase_orders (
                    order_id TEXT PRIMARY KEY,
                    supplier_id TEXT NOT NULL REFERENCES suppliers(supplier_id),
                    department TEXT NOT NULL,
                    description TEXT NOT NULL,
                    amount REAL NOT NULL CHECK (amount > 0),
                    status TEXT NOT NULL CHECK (status IN ('draft','pending-approval','approved','shipped','delivered','cancelled')),
                    ordered_on TEXT NOT NULL,
                    expected_delivery TEXT NOT NULL,
                    delivered_on TEXT,
                    received_quality REAL,
                    created_at TEXT NOT NULL
                );
                CREATE INDEX IF NOT EXISTS order_status_delivery
                    ON purchase_orders (status, expected_delivery);
                """
            )

    def add_supplier(self, item: Supplier) -> None:
        with self.connect() as connection:
            connection.execute("INSERT INTO suppliers VALUES (?, ?, ?, ?, ?)", (item.supplier_id, item.name, item.category, item.contact_email, item.quality_score))

    def add_order(self, item: PurchaseOrder) -> None:
        with self.connect() as connection:
            connection.execute(
                "INSERT INTO purchase_orders VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (item.order_id, item.supplier_id, item.department, item.description, item.amount, item.status, item.ordered_on.isoformat(), item.expected_delivery.isoformat(), item.delivered_on.isoformat() if item.delivered_on else None, item.received_quality, item.created_at.isoformat()),
            )

    def suppliers(self) -> list[Supplier]:
        with self.connect() as connection:
            rows = connection.execute("SELECT * FROM suppliers ORDER BY name").fetchall()
        return [Supplier(row["supplier_id"], row["name"], row["category"], row["contact_email"], float(row["quality_score"])) for row in rows]

    def orders(self) -> list[PurchaseOrder]:
        with self.connect() as connection:
            rows = connection.execute("SELECT * FROM purchase_orders ORDER BY expected_delivery").fetchall()
        return [PurchaseOrder(row["order_id"], row["supplier_id"], row["department"], row["description"], float(row["amount"]), row["status"], date.fromisoformat(row["ordered_on"]), date.fromisoformat(row["expected_delivery"]), date.fromisoformat(row["delivered_on"]) if row["delivered_on"] else None, float(row["received_quality"]) if row["received_quality"] is not None else None, datetime.fromisoformat(row["created_at"])) for row in rows]
