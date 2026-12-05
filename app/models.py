from pydantic import BaseModel, Field
from typing import Optional, Literal

class Supplier(BaseModel):
    name: str
    iban: str
    payee_id: Optional[str] = None
    contact_name: str = "Supplier Contact"
    contact_email: str = "contact@example.test"

class Invoice(BaseModel):
    id: str
    supplier_name: str
    iban: str
    amount: str
    currency: str = "EUR"
    note: str = ""
    status: str = "new"
    reason: Optional[str] = None
    transaction_id: Optional[str] = None
    approved_iban: Optional[str] = None
    past_payments: int = 0
    bank_error: Optional[str] = None
    supplier_reply: Optional[str] = None

class SupplierReply(BaseModel):
    response: Literal["confirm", "deny"]

class ManagerApproval(BaseModel):
    approved: bool = True

class BankPaymentResult(BaseModel):
    transaction_id: str
    status: str = "completed"

class AgentRunResult(BaseModel):
    processed: int
    paid: int
    held: int
