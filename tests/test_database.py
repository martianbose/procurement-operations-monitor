from datetime import date,datetime,timezone
from procurement_monitor.database import ProcurementRepository
from procurement_monitor.models import PurchaseOrder,Supplier


def test_repository_stores_supplier_and_order(tmp_path):
    store=ProcurementRepository(tmp_path/"procurement.db");store.initialize()
    store.add_supplier(Supplier("SUP-1","Supplier","Parts","s@example.com",9))
    store.add_order(PurchaseOrder("PO-1","SUP-1","Ops","Parts",1000,"approved",date.today(),date.today(),None,None,datetime.now(timezone.utc)))
    assert store.suppliers()[0].name=="Supplier"
    assert store.orders()[0].amount==1000
