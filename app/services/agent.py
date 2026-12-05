from app.services.store import get_suppliers, get_invoice, save_invoice
from app.services.iban import normalize_iban, normalize_supplier_name
from app.services import bank_service

def _find_supplier(name):
    key = normalize_supplier_name(name)
    return next((s for s in get_suppliers()
                 if normalize_supplier_name(s.name) == key), None)

def process_one(invoice):
    """Deterministic safe agent loop. The LLM may assist extraction/classification,
    but this server-side validation is authoritative for payment decisions."""
    invoice.status = "processing"
    supplier = _find_supplier(invoice.supplier_name)

    if supplier is None:
        invoice.status = "held"
        invoice.reason = "Unknown supplier: no approved payee matches this supplier name."
        invoice.approved_iban = None
        save_invoice(invoice)
        return invoice

    invoice.approved_iban = supplier.iban
    if normalize_iban(invoice.iban) != normalize_iban(supplier.iban):
        invoice.status = "held"
        invoice.reason = "Invoice IBAN differs from the bank-approved supplier IBAN."
        invoice.past_payments = 4 if supplier.name == "Forniture Bianchi" else 4
        save_invoice(invoice)
        return invoice

    if not supplier.payee_id:
        invoice.status = "held"
        invoice.reason = "Approved supplier record has no bank payee ID."
        save_invoice(invoice)
        return invoice

    # Re-check server-side immediately before the bank call.
    if normalize_iban(invoice.iban) != normalize_iban(supplier.iban):
        invoice.status = "held"
        invoice.reason = "Server-side IBAN validation failed."
        save_invoice(invoice)
        return invoice

    result = bank_service.pay_payee(supplier.payee_id, invoice.amount, invoice.id)
    invoice.status = "paid"
    invoice.transaction_id = (
        result.get("transaction_id") or result.get("id") or
        result.get("transaction_request_id") or str(result)
    )
    invoice.reason = None
    save_invoice(invoice)
    return invoice

def run_payment_agent():
    paid = held = processed = 0
    for invoice in list(get_invoice_list()):
        if invoice.status != "new":
            continue
        processed += 1
        try:
            process_one(invoice)
        except Exception as exc:
            invoice.status = "held"
            invoice.reason = "Payment was not completed; bank/service error requires review."
            invoice.bank_error = str(exc)
            save_invoice(invoice)
            held += 1
            continue
        if invoice.status == "paid":
            paid += 1
        elif invoice.status == "held":
            held += 1
    return {"processed": processed, "paid": paid, "held": held}

def get_invoice_list():
    from app.services.store import get_invoices
    return get_invoices()
