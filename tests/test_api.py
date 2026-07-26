from datetime import date,timedelta
from fastapi.testclient import TestClient
from procurement_monitor.api import app,repository
from procurement_monitor.database import ProcurementRepository
from procurement_monitor.models import Supplier


def client_for(tmp_path):
    store=ProcurementRepository(tmp_path/"api.db");store.initialize();store.add_supplier(Supplier("SUP-1","Supplier","Parts","s@example.com",9));app.dependency_overrides[repository]=lambda:store;return TestClient(app)


def test_order_workflow(tmp_path):
    with client_for(tmp_path) as client:
        response=client.post("/orders",json={"supplier_id":"SUP-1","department":"Operations","description":"Replacement parts","amount":2500,"expected_delivery":(date.today()+timedelta(days=7)).isoformat()})
        assert response.status_code==201
        assert response.json()["status"]=="pending-approval"
        assert client.get("/summary").json()["outstanding_value"]==2500


def test_dashboard_health_and_export(tmp_path):
    with client_for(tmp_path) as client:
        assert client.get("/").status_code==200
        assert client.get("/health").json()=={"status":"ok"}
        assert client.get("/orders/export.csv").status_code==200


def test_unknown_supplier_is_rejected(tmp_path):
    with client_for(tmp_path) as client:
        response=client.post("/orders",json={"supplier_id":"NOPE","department":"Operations","description":"Parts","amount":100,"expected_delivery":date.today().isoformat()})
        assert response.status_code==404
