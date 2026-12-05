import uuid
from datetime import datetime, timezone

class MockBankClient:
    """Local demo bank. This is not a real bank and must never be presented as an OBP response."""
    def __init__(self):
        self.payees = [
            {"id":"MOCK-PAYEE-001","name":"Alpine Office Supplies","iban":"IT60X0542811101000000123456","past_payments":4},
            {"id":"MOCK-PAYEE-002","name":"Milano Tech Components","iban":"IT60X0542811101000000654321","past_payments":4},
            {"id":"MOCK-PAYEE-003","name":"Forniture Bianchi","iban":"DE8937040044053201300199","past_payments":4}
        ]
        self.transactions = []

    def list_payees(self, as_user="agent"):
        return [dict(p) for p in self.payees]

    def pay_payee(self, payee_id, amount, reference):
        payee = next((p for p in self.payees if p["id"] == payee_id), None)
        if not payee:
            raise PermissionError("Mock bank: unknown approved payee")
        txid = "MOCK-TX-" + uuid.uuid4().hex[:12].upper()
        self.transactions.append({
            "id": txid, "payee_id": payee_id, "amount": str(amount),
            "reference": reference, "created_at": datetime.now(timezone.utc).isoformat()
        })
        return {"transaction_id": txid, "status": "completed"}

    def create_payee(self, name, iban, as_user="manager"):
        if as_user == "agent":
            raise PermissionError(
                "MOCK BANK PERMISSION DENIED: agent is not allowed to add a payee"
            )
        payee = {"id":"MOCK-PAYEE-" + uuid.uuid4().hex[:8], "name":name, "iban":iban, "past_payments":0}
        self.payees.append(payee)
        return payee

    def list_transaction_requests(self):
        return self.transactions
