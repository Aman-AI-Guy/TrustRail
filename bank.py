"""Bank client: every bank call goes through here.

OBPBank talks to the OBP sandbox with two logins: the agent (restricted `_agent` view)
and the finance manager (`owner` view). FakeBank has the same contract and runs offline,
so the screen and agent work before the sandbox is set up.

Contract (Technical Design, "Bank client contract"):
    list_payees()                          -> [{id, name, iban, past_payments}]
    pay_payee(payee_id, amount, reference) -> {ok, status, tx_id | challenge | error}
    add_payee(name, iban, as_user)         -> {ok, id | error}
    answer_challenge(tr_id, challenge_id, answer) -> {ok, status, tx_id | error}
"""
import os
import uuid
from decimal import Decimal
from pathlib import Path

import httpx


def load_env(path=".env"):
    """Minimal .env reader: KEY=VALUE lines, existing env wins."""
    p = Path(path)
    if not p.exists():
        return
    for line in p.read_text().splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


def norm_iban(s):
    return "".join(s.split()).upper()


def _cp_id(tr):
    """Counterparty id of a transaction request; OBP puts it in a few places."""
    d = tr.get("details") or {}
    for src in (d.get("to_counterparty"), d.get("to"), tr):
        if isinstance(src, dict) and src.get("counterparty_id"):
            return src["counterparty_id"]
    return None


def _payment_result(body):
    status = body.get("status")
    if status == "COMPLETED":
        txs = body.get("transaction_ids") or [body.get("id")]
        return {"ok": True, "status": status, "tr_id": body.get("id"),
                "tx_id": txs if isinstance(txs, str) else txs[0]}
    if status == "INITIATED":
        ch = (body.get("challenges") or [body.get("challenge") or {}])[0]
        return {"ok": True, "status": status, "tr_id": body.get("id"), "challenge_id": ch.get("id")}
    return {"ok": False, "status": status, "error": f"Bank returned status {status}"}


class OBPBank:
    mode = "obp"

    def __init__(self):
        e = os.environ
        self.base = e.get("OBP_BASE_URL", "https://apisandbox.openbankproject.com").rstrip("/")
        self.consumer_key = e["OBP_CONSUMER_KEY"]
        self.bank_id = e["OBP_BANK_ID"]
        self.account_id = e["OBP_ACCOUNT_ID"]
        self.currency = e.get("OBP_CURRENCY", "EUR").upper()
        self.agent_view = e.get("OBP_AGENT_VIEW", "_agent")
        self.creds = {
            "agent": (e["OBP_AGENT_USERNAME"], e["OBP_AGENT_PASSWORD"]),
            "manager": (e["OBP_MANAGER_USERNAME"], e["OBP_MANAGER_PASSWORD"]),
        }
        self.tokens = {}  # kept in memory only, never logged
        self.http = httpx.Client(timeout=30)

    @property
    def label(self):
        return f"OBP sandbox · {self.bank_id}"

    def login(self, user):
        username, password = self.creds[user]
        r = self.http.post(f"{self.base}/my/logins/direct", headers={
            "Content-Type": "application/json",
            "DirectLogin": f'username="{username}",password="{password}",consumer_key="{self.consumer_key}"',
        })
        if r.status_code >= 400 or "token" not in r.json():
            raise RuntimeError(f"OBP login failed for {user}: {_error_text(r)}")
        self.tokens[user] = r.json()["token"]

    def call(self, user, method, path, body=None):
        """Returns (ok, json_or_error_text). Error text is the bank's own message, unchanged."""
        for attempt in (1, 2):
            if user not in self.tokens:
                self.login(user)
            r = self.http.request(method, self.base + path, json=body, headers={
                "Content-Type": "application/json",
                "DirectLogin": f'token="{self.tokens[user]}"',
            })
            if attempt == 1 and (r.status_code == 401 or "OBP-20001" in r.text):
                del self.tokens[user]  # token expired: log in again once
                continue
            break
        if r.status_code >= 400:
            return False, _error_text(r)
        return True, (r.json() if r.content else {})

    def _acct(self, version="v4.0.0"):
        return f"/obp/{version}/banks/{self.bank_id}/accounts/{self.account_id}"

    def _view(self, user):
        return self.agent_view if user == "agent" else "owner"

    def list_payees(self):
        ok, body = self.call("agent", "GET", f"{self._acct()}/{self.agent_view}/counterparties")
        if not ok or not body.get("counterparties"):
            # Test checklist: if the agent's view can't list (or doesn't see) the payees, list them as manager.
            ok, body = self.call("manager", "GET", f"{self._acct()}/owner/counterparties")
            if not ok:
                raise RuntimeError(body)
        counts = {}
        # The catalogue says this endpoint only takes the owner view, so history is read as the manager.
        okh, hist = self.call("manager", "GET", f"{self._acct('v5.1.0')}/owner/transaction-requests")
        if not okh:
            raise RuntimeError(hist)
        # The live sandbox says "transaction_requests"; the catalogue example says "..._with_charges".
        for tr in hist.get("transaction_requests") or hist.get("transaction_requests_with_charges", []):
            if tr.get("status") == "COMPLETED" and _cp_id(tr):
                counts[_cp_id(tr)] = counts.get(_cp_id(tr), 0) + 1
        return [{
            "id": c["counterparty_id"],
            "name": c["name"],
            "iban": norm_iban(c.get("other_account_routing_address", "")),
            "past_payments": counts.get(c["counterparty_id"], 0),
        } for c in body.get("counterparties", []) if c.get("is_beneficiary") is True]

    def pay_payee(self, payee_id, amount, reference, as_user="agent"):
        path = (f"{self._acct()}/{self._view(as_user)}/transaction-request-types/"
                f"COUNTERPARTY/transaction-requests")
        ok, body = self.call(as_user, "POST", path, {
            "to": {"counterparty_id": payee_id},
            "value": {"currency": self.currency, "amount": str(amount)},
            "description": reference,
            "charge_policy": "SHARED",
        })
        return _payment_result(body) if ok else {"ok": False, "error": body}

    def answer_challenge(self, tr_id, challenge_id, answer):
        path = (f"{self._acct()}/owner/transaction-request-types/COUNTERPARTY/"
                f"transaction-requests/{tr_id}/challenge")
        ok, body = self.call("manager", "POST", path, {"id": challenge_id, "answer": answer})
        return _payment_result(body) if ok else {"ok": False, "error": body}

    def add_payee(self, name, iban, as_user):
        ok, body = self.call(as_user, "POST", f"{self._acct()}/{self._view(as_user)}/counterparties", {
            "name": name,
            "description": name,
            "currency": self.currency,
            "other_account_routing_scheme": "IBAN",
            "other_account_routing_address": norm_iban(iban),
            "other_account_secondary_routing_scheme": "",
            "other_account_secondary_routing_address": "",
            "other_bank_routing_scheme": "OBP",
            "other_bank_routing_address": self.bank_id,
            "other_branch_routing_scheme": "",
            "other_branch_routing_address": "",
            "is_beneficiary": True,
            "bespoke": [],
        })
        return {"ok": True, "id": body["counterparty_id"]} if ok else {"ok": False, "error": body}


def _error_text(r):
    try:
        j = r.json()
        return j.get("message") or j.get("error") or r.text
    except ValueError:
        return f"HTTP {r.status_code}: {r.text[:300]}"


class FakeBank:
    """Offline stand-in. Its errors are prefixed FAKE so nobody mistakes them for the bank's."""
    mode = "fake"
    label = "Fake bank (offline)"
    currency = "EUR"
    challenge_threshold = Decimal("10000")

    def __init__(self, suppliers):
        self.payees = {}
        self.history = []  # payee ids of completed payments
        self.pending = {}  # tr_id -> (payee_id, challenge_id)
        for name, s in suppliers.items():
            pid = self.add_payee(name, s["iban"], "manager")["id"]
            self.history += [pid] * 4

    def list_payees(self):
        return [{**p, "past_payments": self.history.count(p["id"])} for p in list(self.payees.values())]

    def pay_payee(self, payee_id, amount, reference, as_user="agent"):
        if payee_id not in self.payees:
            return {"ok": False, "error": "FAKE OBP-30017: Counterparty not found."}
        tr_id = str(uuid.uuid4())
        if Decimal(amount) > self.challenge_threshold:
            self.pending[tr_id] = (payee_id, str(uuid.uuid4()))
            return {"ok": True, "status": "INITIATED", "tr_id": tr_id, "challenge_id": self.pending[tr_id][1]}
        self.history.append(payee_id)
        return {"ok": True, "status": "COMPLETED", "tr_id": tr_id, "tx_id": str(uuid.uuid4())}

    def answer_challenge(self, tr_id, challenge_id, answer):
        if self.pending.get(tr_id, (None, None))[1] != challenge_id:
            return {"ok": False, "error": "FAKE OBP-40004: Transaction Request Id not found."}
        if answer != "123":
            return {"ok": False, "error": "FAKE: wrong challenge answer."}
        self.history.append(self.pending.pop(tr_id)[0])
        return {"ok": True, "status": "COMPLETED", "tr_id": tr_id, "tx_id": str(uuid.uuid4())}

    def add_payee(self, name, iban, as_user):
        if as_user != "manager":
            return {"ok": False, "error": "FAKE: view _agent does not have permission can_add_counterparty. "
                                          "Run seed.py against the sandbox to record the real error."}
        if any(p["name"] == name for p in self.payees.values()):
            return {"ok": False, "error": "FAKE OBP-30014: Counterparty already exists."}
        pid = str(uuid.uuid4())
        self.payees[pid] = {"id": pid, "name": name, "iban": norm_iban(iban)}
        return {"ok": True, "id": pid}
