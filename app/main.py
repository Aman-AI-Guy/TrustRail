from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from app.config import settings
from app.models import SupplierReply, ManagerApproval
from app.services.store import get_invoices, get_invoice, get_suppliers, save_invoice
from app.services.agent import run_payment_agent
from app.services import bank_service

app = FastAPI(title="Supplier-IBAN Guard", version="1.0.0")
STATIC = Path(__file__).resolve().parent / "static"
app.mount("/static", StaticFiles(directory=STATIC), name="static")

@app.on_event("startup")
def startup():
    try:
        bank_service.initialize_bank()
    except Exception as exc:
        # Keep server startup visible; OBP mode will report bank errors on operations.
        print(f"OBP initialization failed: {exc}")

@app.get("/", response_class=HTMLResponse)
def home():
    return (STATIC / "index.html").read_text(encoding="utf-8")

@app.get("/api/health")
def health():
    return {"ok": True, "bank_mode": settings.BANK_MODE}

@app.get("/api/invoices")
def api_invoices():
    return [x.model_dump() for x in get_invoices()]

@app.get("/api/suppliers")
def api_suppliers():
    return [x.model_dump() for x in get_suppliers()]

@app.post("/api/run")
def api_run():
    try:
        return run_payment_agent()
    except Exception as exc:
        raise HTTPException(500, str(exc))

@app.post("/api/invoices/{invoice_id}/force")
def force_payee_creation(invoice_id: str):
    invoice = get_invoice(invoice_id)
    if not invoice:
        raise HTTPException(404, "Invoice not found")
    try:
        # Intentionally attempt with the agent identity: the bank must refuse.
        result = bank_service.add_payee(invoice.supplier_name, invoice.iban, as_user="agent")
        invoice.bank_error = "Unexpected: bank allowed agent payee creation."
        save_invoice(invoice)
        return {"bank_refused": False, "result": result}
    except Exception as exc:
        invoice.bank_error = str(exc)
        save_invoice(invoice)
        return {"bank_refused": True, "bank_error": str(exc)}

@app.post("/api/invoices/{invoice_id}/reply")
def supplier_reply(invoice_id: str, body: SupplierReply):
    invoice = get_invoice(invoice_id)
    if not invoice:
        raise HTTPException(404, "Invoice not found")
    if invoice.status != "held":
        raise HTTPException(409, "Only held invoices can receive supplier replies")
    invoice.supplier_reply = body.response
    if body.response == "deny":
        invoice.status = "rejected"
        invoice.reason = "Supplier contact denied the bank-detail change."
    else:
        invoice.reason = "Supplier confirmed the change. Waiting for finance manager approval."
    save_invoice(invoice)
    return invoice.model_dump()

@app.post("/api/invoices/{invoice_id}/approve")
def manager_approve(invoice_id: str, body: ManagerApproval):
    invoice = get_invoice(invoice_id)
    if not invoice:
        raise HTTPException(404, "Invoice not found")
    if invoice.status != "held" or invoice.supplier_reply != "confirm":
        raise HTTPException(409, "Supplier must confirm before manager approval")
    if not body.approved:
        invoice.status = "rejected"
        invoice.reason = "Finance manager rejected the bank-detail change."
        save_invoice(invoice)
        return invoice.model_dump()
    try:
        # New payee is created with manager credentials, never agent credentials.
        result = bank_service.add_payee(invoice.supplier_name, invoice.iban, as_user="manager")
        payee_id = result.get("id") or result.get("counterparty_id")
        if not payee_id:
            raise RuntimeError(f"Could not identify new payee ID from bank response: {result}")
        from app.services.store import suppliers
        from app.models import Supplier
        suppliers.append(Supplier(name=invoice.supplier_name, iban=invoice.iban, payee_id=payee_id))
        payment = bank_service.pay_payee(payee_id, invoice.amount, invoice.id)
        invoice.status = "paid"
        invoice.transaction_id = payment.get("transaction_id") or payment.get("id") or str(payment)
        invoice.reason = "Manager approved new supplier bank details; invoice paid."
        save_invoice(invoice)
        return invoice.model_dump()
    except Exception as exc:
        invoice.bank_error = str(exc)
        save_invoice(invoice)
        raise HTTPException(502, f"Manager approval/payment failed: {exc}")

@app.get("/api/transactions")
def api_transactions():
    try:
        return bank_service.list_transactions()
    except Exception as exc:
        raise HTTPException(502, str(exc))
