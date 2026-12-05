import requests
from typing import Any
from app.config import settings

class OBPError(RuntimeError):
    def __init__(self, message: str, status_code: int | None = None, payload: Any = None):
        super().__init__(message)
        self.status_code = status_code
        self.payload = payload

class OBPClient:
    """Small OBP REST client. Validate endpoint versions and request bodies against your sandbox catalogue."""

    def __init__(self):
        self.base = settings.OBP_BASE_URL
        self.manager_token = None
        self.agent_token = None

    def _request(self, method: str, path: str, token: str | None = None, body: dict | None = None):
        headers = {"Content-Type": "application/json"}
        if settings.OBP_CONSUMER_KEY:
            headers[" consumer_key"] = settings.OBP_CONSUMER_KEY
        if token:
            headers["Authorization"] = f'DirectLogin token="{token}"'
        response = requests.request(
            method, self.base + path, headers=headers, json=body, timeout=25
        )
        try:
            payload = response.json() if response.content else {}
        except ValueError:
            payload = {"raw": response.text}
        if not response.ok:
            raise OBPError(
                f"OBP {response.status_code}: {payload}",
                response.status_code,
                payload
            )
        return payload

    def login(self, username: str, password: str) -> str:
        # OBP DirectLogin uses a DirectLogin authorization header.
        headers = {
            "Authorization": (
                f'DirectLogin username="{username}", '
                f'password="{password}", consumer_key="{settings.OBP_CONSUMER_KEY}"'
            )
        }
        r = requests.post(
            self.base + "/my/logins/direct",
            headers=headers,
            timeout=25
        )
        try:
            data = r.json()
            print(data)
        except ValueError:
            data = {"raw": r.text}
        if not r.ok:
            raise OBPError(f"OBP login failed ({r.status_code}): {data}", r.status_code, data)
        token = data.get("token")
        if not token:
            raise OBPError(f"OBP login response did not contain token: {data}", r.status_code, data)
        return token

    def login_both(self):
        required = [
            settings.OBP_CONSUMER_KEY, settings.OBP_MANAGER_USERNAME,
            settings.OBP_MANAGER_PASSWORD, settings.OBP_AGENT_USERNAME,
            settings.OBP_AGENT_PASSWORD
        ]
        if not all(required):
            raise OBPError("Missing OBP credentials. Check the .env file.")
        self.manager_token = self.login(settings.OBP_MANAGER_USERNAME, settings.OBP_MANAGER_PASSWORD)
        self.agent_token = self.login(settings.OBP_AGENT_USERNAME, settings.OBP_AGENT_PASSWORD)

    def _acct(self):
        if not settings.OBP_BANK_ID or not settings.OBP_ACCOUNT_ID:
            raise OBPError("Set OBP_BANK_ID and OBP_ACCOUNT_ID in .env")
        return f"/banks/{settings.OBP_BANK_ID}/accounts/{settings.OBP_ACCOUNT_ID}"

    def list_payees(self, as_user="agent"):
        token = self.manager_token if as_user == "manager" else self.agent_token
        path = f"/obp/v4.0.0{self._acct()}/{settings.OBP_AGENT_VIEW}/counterparties"
        return self._request("GET", path, token=token)

    def create_payee(self, name: str, iban: str, as_user="manager"):
        token = self.manager_token if as_user == "manager" else self.agent_token
        path = f"/obp/v4.0.0{self._acct()}/{settings.OBP_ACCOUNT_VIEW}/counterparties"
        body = {
            "name": name,
            "description": f"Approved supplier: {name}",
            "currency": "EUR",
            "other_account_routing_scheme": "IBAN",
            "other_account_routing_address": iban,
            "other_bank_routing_scheme": "OBP",
            "other_bank_routing_address": settings.OBP_BANK_ID,
            "is_beneficiary": True,
            "bespoke": []
        }
        return self._request("POST", path, token=token, body=body)

    def pay_payee(self, payee_id: str, amount: str, reference: str):
        path = (
            f"/obp/v4.0.0{self._acct()}/{settings.OBP_AGENT_VIEW}/"
            f"transaction-request-types/COUNTERPARTY/transaction-requests"
        )
        body = {
            "to": {"counterparty_id": payee_id},
            "value": {"currency": "EUR", "amount": str(amount)},
            "description": reference,
            "charge_policy": "SHARED"
        }
        return self._request("POST", path, token=self.agent_token, body=body)

    def list_transaction_requests(self):
        path = f"/obp/v5.1.0{self._acct()}/{settings.OBP_AGENT_VIEW}/transaction-requests"
        return self._request("GET", path, token=self.agent_token)
