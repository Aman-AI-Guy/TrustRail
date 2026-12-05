import json
from pathlib import Path
from threading import RLock
from app.models import Invoice, Supplier

DATA = Path(__file__).resolve().parents[1] / "data"
_lock = RLock()

def _load(name):
    with open(DATA / name, encoding="utf-8") as f:
        return json.load(f)

invoices = {x["id"]: Invoice(**x) for x in _load("invoices.json")}
suppliers = [Supplier(**x) for x in _load("suppliers.json")]
run_lock = RLock()

def get_invoices():
    with _lock:
        return list(invoices.values())

def get_invoice(invoice_id):
    return invoices.get(invoice_id)

def get_suppliers():
    return suppliers

def save_invoice(invoice):
    with _lock:
        invoices[invoice.id] = invoice
        return invoice
