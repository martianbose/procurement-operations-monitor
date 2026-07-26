import os, sqlite3
from contextlib import asynccontextmanager
from datetime import date, datetime, timezone
from pathlib import Path
from uuid import uuid4
from fastapi import Depends, FastAPI, HTTPException
from fastapi.responses import FileResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from .analysis import order_insight, supplier_scores
from .database import ProcurementRepository
from .demo import seed_demo
from .models import PurchaseOrder


class OrderInput(BaseModel):
    supplier_id: str = Field(min_length=1, max_length=40)
    department: str = Field(min_length=1, max_length=80)
    description: str = Field(min_length=3, max_length=200)
    amount: float = Field(gt=0)
    expected_delivery: date


def repository() -> ProcurementRepository:
    store = ProcurementRepository(Path(os.environ.get("PROCUREMENT_DB", "procurement.db")))
    store.initialize()
    return store


def payload(order: PurchaseOrder) -> dict[str, object]:
    return {**{"order_id": order.order_id, "supplier_id": order.supplier_id, "department": order.department, "description": order.description, "amount": order.amount, "status": order.status, "ordered_on": order.ordered_on, "expected_delivery": order.expected_delivery, "delivered_on": order.delivered_on, "received_quality": order.received_quality}, **order_insight(order)}


@asynccontextmanager
async def lifespan(_: FastAPI):
    seed_demo(repository())
    yield


app = FastAPI(title="Procurement Operations Monitor API", version="0.1.0", description="Manage suppliers, purchase orders, deliveries, and supplier performance.", lifespan=lifespan)
web = Path(__file__).with_name("web")
app.mount("/assets", StaticFiles(directory=web), name="assets")


@app.get("/", response_class=FileResponse)
def dashboard(): return FileResponse(web / "index.html")
@app.get("/health")
def health(): return {"status": "ok"}
@app.get("/orders")
def orders(store=Depends(repository)): return {"orders": [payload(x) for x in store.orders()]}
@app.get("/suppliers")
def suppliers(store=Depends(repository)): return {"suppliers": supplier_scores(store.suppliers(), store.orders())}
@app.get("/summary")
def summary(store=Depends(repository)):
    orders = store.orders(); insights = [order_insight(x) for x in orders]; active = [x for x in orders if x.status not in {"delivered", "cancelled"}]
    return {"total_orders": len(orders), "active_orders": len(active), "outstanding_value": round(sum(x.amount for x in active), 2), "overdue_orders": sum(x["delivery_status"] == "overdue" for x in insights), "pending_approvals": sum(x.status == "pending-approval" for x in orders), "delivered_orders": sum(x.status == "delivered" for x in orders), "total_spend": round(sum(x.amount for x in orders), 2)}
@app.post("/orders", status_code=201)
def create_order(data: OrderInput, store=Depends(repository)):
    if data.supplier_id not in {x.supplier_id for x in store.suppliers()}: raise HTTPException(404, "Supplier not found.")
    now = datetime.now(timezone.utc); item = PurchaseOrder(f"PO-{uuid4().hex[:6].upper()}", data.supplier_id, data.department, data.description, data.amount, "pending-approval", date.today(), data.expected_delivery, None, None, now)
    try: store.add_order(item)
    except sqlite3.IntegrityError as error: raise HTTPException(409, "Order identifier conflict.") from error
    return payload(item)
@app.get("/orders/export.csv")
def export(store=Depends(repository)):
    rows = ["order_id,supplier_id,department,description,amount,status,expected_delivery,delivery_status"]
    for order in store.orders():
        x = payload(order); rows.append(",".join(f'"{x[k]}"' if "," in str(x[k]) else str(x[k]) for k in ("order_id", "supplier_id", "department", "description", "amount", "status", "expected_delivery", "delivery_status")))
    return Response("\n".join(rows), media_type="text/csv")
