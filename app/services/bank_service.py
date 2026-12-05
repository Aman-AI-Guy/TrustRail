from app.config import settings
from app.bank.obp_client import OBPClient
from app.bank.mock_client import MockBankClient

if settings.BANK_MODE == "obp":
    bank = OBPClient()
else:
    bank = MockBankClient()

def initialize_bank():
    if settings.BANK_MODE == "obp":
        bank.login_both()

def list_payees():
    return bank.list_payees()

def pay_payee(payee_id, amount, reference):
    return bank.pay_payee(payee_id, amount, reference)

def add_payee(name, iban, as_user="manager"):
    return bank.create_payee(name, iban, as_user=as_user)

def list_transactions():
    return bank.list_transaction_requests()
