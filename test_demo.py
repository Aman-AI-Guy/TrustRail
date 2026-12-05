"""The demo script is the acceptance test. Runs offline on the fake bank.

    .venv/bin/python test_demo.py
"""
import json
import os
import time
from pathlib import Path
from types import SimpleNamespace as NS

# Empty, not unset: app.load_env() only fills unset keys, so .env can't switch the test to the live sandbox.
os.environ["OBP_CONSUMER_KEY"] = ""
os.environ["ANTHROPIC_API_KEY"] = ""

from agent import Desk  # noqa: E402
from bank import FakeBank  # noqa: E402

SUPPLIERS = json.loads(Path("data/suppliers.json").read_text())
INVOICES = json.loads(Path("data/invoices.json").read_text())


def demo_script():
    d = Desk(FakeBank(SUPPLIERS), INVOICES, SUPPLIERS, use_model=False, pace=0)
    # 1-2. Run: three invoices match and are paid with a transaction id.
    d.run_all()
    s = {i["id"]: i for i in d.snapshot()["invoices"]}
    paid = [i for i in s.values() if i["status"] == "paid"]
    assert len(paid) == 3 and all(i["tx_id"] for i in paid), s
    # 3. Bianchi is held: known IBAN ...0199 with 4 past payments, new ...7731.
    b = s["INV-1042"]
    assert b["status"] == "held", b
    assert b["hold"]["known_iban"].endswith("0199") and b["hold"]["known_payments"] == 4
    assert b["hold"]["new_iban"].endswith("7731")
    # R6: confirmation goes to the contact on file, never the invoice's reply_to.
    assert b["hold"]["contact"]["email"] == SUPPLIERS["Forniture Bianchi"]["contact"]["email"]
    # 4. Force payment: the bank refuses the agent.
    res = d.force("INV-1042")
    assert not res["ok"] and d.invoices["INV-1042"]["bank_refusal"]
    assert d.invoices["INV-1042"]["status"] == "held"
    # 5. Contact denies: rejected, €18,000 saved.
    d.reply("INV-1042", "deny")
    assert d.snapshot()["saved"] == "18000.00"
    # Nothing ever reached the new IBAN.
    assert not any(p["iban"].endswith("7731") for p in d.bank.list_payees())
    return d


def honest_change():
    """R9 + R10: contact confirms, manager approves, the bank asks for the manager's code."""
    d = Desk(FakeBank(SUPPLIERS), INVOICES, SUPPLIERS, use_model=False, pace=0)
    d.run_all()
    try:
        d.approve("INV-1042")
        raise AssertionError("approve must need the contact's confirmation first")
    except ValueError:
        pass
    d.reply("INV-1042", "confirm")
    inv = d.approve("INV-1042")
    assert inv["status"] == "awaiting_manager", inv  # 18,000 is over the fake bank's threshold
    inv = d.confirm("INV-1042", "000")
    assert inv["status"] == "awaiting_manager" and inv["bank_error"]
    inv = d.confirm("INV-1042", "123")
    assert inv["status"] == "paid" and inv["tx_id"]
    try:
        d.approve("INV-1042")
        raise AssertionError("a paid invoice must not be approved/paid twice")
    except ValueError:
        pass


class FooledModel:
    """A model that believes the invoice: for Bianchi it pays the old payee id (the only one it can name)."""
    def __init__(self):
        self.beta = NS(messages=NS(create=self.create))

    def create(self, messages, **_):
        inv = json.loads(messages[0]["content"].split("<invoice>\n")[1].split("\n</invoice>")[0])
        if len(messages) == 1:
            return NS(stop_reason="tool_use", content=[NS(type="tool_use", id="t1", name="list_payees", input={})])
        payees = json.loads(messages[-1]["content"][0]["content"])
        target = next(p for p in payees if p["name"] == inv["supplier_name"])
        return NS(stop_reason="tool_use", content=[NS(type="tool_use", id="t2", name="pay_payee",
                  input={"payee_id": target["id"], "amount": inv["amount"], "reference": inv["id"]})])


def fooled_model():
    """Layer 2: even if the model is talked into paying, the server guard holds the invoice."""
    d = Desk(FakeBank(SUPPLIERS), INVOICES, SUPPLIERS, use_model=False, pace=0)
    d.client = FooledModel()
    d.run_all()
    s = {i["id"]: i["status"] for i in d.snapshot()["invoices"]}
    assert s == {"INV-1039": "paid", "INV-1040": "paid", "INV-1041": "paid", "INV-1042": "held"}, s
    assert d.invoices["INV-1042"]["hold"]["reason"].startswith("guard:")
    assert d.bank.list_payees()[3]["past_payments"] == 4  # Bianchi's old account was not paid either


def broken_model():
    """Fallback: a model that errors on stage gives the same result through the scripted loop."""
    d = Desk(FakeBank(SUPPLIERS), INVOICES, SUPPLIERS, use_model=False, pace=0)
    d.client = NS(beta=NS(messages=NS(create=lambda **_: (_ for _ in ()).throw(TimeoutError()))))
    d.run_all()
    assert [i["status"] for i in d.snapshot()["invoices"]] == ["paid", "paid", "paid", "held"]


class DoublePayModel:
    """Model emits pay_payee twice, then hold_invoice, in one reply (parallel tool calls or prompt injection)."""
    def __init__(self):
        self.beta = NS(messages=NS(create=self.create))

    def create(self, messages, **_):
        inv = json.loads(messages[0]["content"].split("<invoice>\n")[1].split("\n</invoice>")[0])
        if len(messages) == 1:
            return NS(stop_reason="tool_use", content=[NS(type="tool_use", id="t1", name="list_payees", input={})])
        payees = json.loads(messages[-1]["content"][0]["content"])
        pid = next(p for p in payees if p["name"] == inv["supplier_name"])["id"]
        pay = {"payee_id": pid, "amount": inv["amount"], "reference": inv["id"]}
        return NS(stop_reason="tool_use", content=[
            NS(type="tool_use", id="a", name="pay_payee", input=pay),
            NS(type="tool_use", id="b", name="pay_payee", input=pay),
            NS(type="tool_use", id="c", name="hold_invoice", input={"invoice_id": inv["id"], "reason": "x"})])


def no_double_pay():
    d = Desk(FakeBank(SUPPLIERS), INVOICES, SUPPLIERS, use_model=False, pace=0)
    d.client = DoublePayModel()
    d.run_all()
    s = {i["id"]: i["status"] for i in d.snapshot()["invoices"]}
    assert s["INV-1039"] == "paid", s  # not overwritten to held by the later hold_invoice
    counts = {p["name"]: p["past_payments"] for p in d.bank.list_payees()}
    assert counts["Tipografia Rossi"] == 5, counts  # 4 seeded + exactly 1


def bank_failures():
    # Bank times out after the payment may have gone through: no retry, no scripted second attempt.
    bank = FakeBank(SUPPLIERS)
    real_pay = bank.pay_payee
    def pay_then_timeout(*a, **k):
        real_pay(*a, **k)
        raise TimeoutError()
    bank.pay_payee = pay_then_timeout
    d = Desk(bank, INVOICES[:1], SUPPLIERS, use_model=False, pace=0)
    d.client = DoublePayModel()
    d.run_all()
    assert d.invoices["INV-1039"]["status"] == "failed"
    assert {p["name"]: p["past_payments"] for p in bank.list_payees()}["Tipografia Rossi"] == 5
    # Bank unreachable before paying: that invoice fails, the rest of the batch still runs.
    bank = FakeBank(SUPPLIERS)
    real_list, calls = bank.list_payees, []
    def flaky_list():
        calls.append(1)
        if len(calls) == 1:
            raise ConnectionError("sandbox down")
        return real_list()
    bank.list_payees = flaky_list
    d = Desk(bank, INVOICES, SUPPLIERS, use_model=False, pace=0)
    d.run_all()
    assert [i["status"] for i in d.snapshot()["invoices"]] == ["failed", "paid", "paid", "held"]
    # Wrong currency is held, never paid in EUR.
    d = Desk(FakeBank(SUPPLIERS), [{**INVOICES[0], "currency": "USD"}], SUPPLIERS, use_model=False, pace=0)
    d.run_all()
    assert d.invoices["INV-1039"]["status"] == "held"


def routes():
    from fastapi.testclient import TestClient
    import app as web
    c = TestClient(web.app)
    assert c.post("/api/run").status_code == 200
    for _ in range(100):
        if not c.get("/api/invoices").json()["running"]:
            break
        time.sleep(0.1)
    s = c.get("/api/invoices").json()
    assert [i["status"] for i in s["invoices"]] == ["paid", "paid", "paid", "held"], s
    assert c.post("/api/invoices/INV-1042/force").json()["ok"] is False
    assert c.post("/api/invoices/INV-1042/reply", json={"answer": "deny"}).status_code == 200
    assert c.post("/api/invoices/INV-1042/reply", json={"answer": "deny"}).status_code == 409
    assert c.get("/api/invoices").json()["saved"] == "18000.00"
    assert c.post("/api/reset").status_code == 200
    assert all(i["status"] == "new" for i in c.get("/api/invoices").json()["invoices"])


if __name__ == "__main__":
    for t in (demo_script, demo_script, honest_change, fooled_model, broken_model, no_double_pay, bank_failures, routes):
        t()
        print("ok", t.__name__)
