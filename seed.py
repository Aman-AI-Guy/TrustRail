"""Build the bank side in the OBP sandbox (Technical Design, "Bank setup"), then run the pre-event checks.

    .venv/bin/python seed.py

Needs .env with OBP_CONSUMER_KEY, both users' logins, OBP_BANK_ID and OBP_ACCOUNT_ID (the id to create).
The two users and the consumer key are registered by hand on the sandbox portal first.
Safe to run again: "already exists" answers are skipped, and history is only added to payees with < 4 payments.
"""
import json
import sys
from pathlib import Path

from bank import OBPBank, load_env, norm_iban

READ_PERMISSIONS = [
    "can_see_transaction_this_bank_account", "can_see_transaction_other_bank_account",
    "can_see_transaction_amount", "can_see_transaction_type", "can_see_transaction_currency",
    "can_see_transaction_start_date", "can_see_transaction_finish_date", "can_see_transaction_balance",
    "can_see_bank_account_owners", "can_see_bank_account_type",
    "can_see_bank_account_balance", "can_see_bank_account_currency", "can_see_bank_account_label",
    "can_see_bank_account_iban", "can_see_bank_account_number", "can_see_bank_account_bank_name",
    "can_see_other_account_iban", "can_see_other_account_bank_name", "can_see_other_account_number",
    "can_see_other_account_routing_scheme", "can_see_other_account_routing_address",
    "can_see_transaction_requests", "can_get_counterparty",
]
# Deliberately absent: can_add_counterparty, can_add_transaction_request_to_any_account.
AGENT_PERMISSIONS = READ_PERMISSIONS + ["can_add_transaction_request_to_beneficiary"]


def step(title, ok, body, tolerate=()):
    if ok:
        print(f"  ok    {title}")
        return True
    if any(code in str(body) for code in tolerate):
        print(f"  skip  {title}: already done ({str(body)[:90]})")
        return True
    print(f"  FAIL  {title}: {body}")
    return False


def main():
    load_env()
    bank = OBPBank()
    suppliers = json.loads(Path("data/suppliers.json").read_text())
    acct = bank._acct

    print("1. Log in both users")
    ids = {}
    for user in ("manager", "agent"):
        ok, body = bank.call(user, "GET", "/obp/v5.1.0/users/current/user_id")
        if not step(f"{user} logged in", ok, body):
            sys.exit(1)
        ids[user] = body["user_id"]

    print("2. Create the company account (starts at zero balance)")
    # An account handed to us by the organisers already exists: creating it needs the CanCreateAccount role.
    ok, body = bank.call("manager", "GET", f"{acct('v5.1.0')}/owner/account")
    if ok:
        print(f"  skip  account {bank.account_id} exists, balance {body.get('balance')}")
    else:
        ok, body = bank.call("manager", "PUT", f"{acct('v5.0.0')}", {
            "label": "Supplier payments", "product_code": "CURRENT",
            "balance": {"currency": bank.currency, "amount": "0"}, "branch_id": "", "account_routings": [],
        })
        if not step(f"account {bank.account_id} at {bank.bank_id}", ok, body, tolerate=("OBP-30208",)):
            if "CanCreateAccount" in str(body):
                print("        Ask the organisers for the CanCreateAccount role at this bank, or for an existing "
                      "funded account with owner access for the manager user; put its ids in .env.")
            sys.exit(1)

    print("2b. Supplier accounts at this bank (the sandbox pays a payee by using its IBAN as an account id)")
    invoices = json.loads(Path("data/invoices.json").read_text())
    ibans = {norm_iban(s["iban"]): name for name, s in suppliers.items()}
    ibans.update({norm_iban(i["iban"]): f"{i['supplier_name']} (invoice {i['id']})" for i in invoices})
    for iban, label in ibans.items():
        ok, body = bank.call("manager", "PUT", f"/obp/v5.0.0/banks/{bank.bank_id}/accounts/{iban}", {
            "label": label, "product_code": "CURRENT", "balance": {"currency": bank.currency, "amount": "0"},
            "branch_id": "", "account_routings": [{"scheme": "IBAN", "address": iban}],
        })
        step(f"account {iban} ({label})", ok, body, tolerate=("OBP-30208",))

    print("3. One approved payee per supplier")
    for name, s in suppliers.items():
        res = bank.add_payee(name, s["iban"], "manager")
        step(f"payee {name} {s['iban']}", res["ok"], res.get("error"), tolerate=("OBP-30014",))

    print("4. Custom view _agent: pay approved payees, nothing else")
    # v3.0.0 route: the v5.1.0 target-views route needs can_create_custom_view on owner, which the sandbox's owner lacks.
    ok, body = bank.call("manager", "POST", f"{acct('v3.0.0')}/views", {
        "name": bank.agent_view, "description": "Payment agent: approved payees only",
        "metadata_view": bank.agent_view, "is_public": False, "which_alias_to_use": "private",
        "hide_metadata_if_alias_used": False, "allowed_actions": AGENT_PERMISSIONS,
    })
    if not step(f"view {bank.agent_view}", ok, body, tolerate=("exist",)):
        sys.exit(1)

    print("5. Grant the agent user the _agent view")
    # v4.0.0 route: the v5.1.0 one needs can_grant_access_to_custom_views on owner, which the sandbox's owner lacks.
    ok, body = bank.call("manager", "POST", f"{acct()}/account-access/grant",
                         {"user_id": ids["agent"], "view": {"view_id": bank.agent_view, "is_system": False}})
    step("grant", ok, body, tolerate=("exist",))

    print("6. Payment history: four small payments to each supplier")
    for p in bank.list_payees():
        for n in range(p["past_payments"], 4):
            res = bank.pay_payee(p["id"], "10.00", f"seed history {n + 1}", as_user="manager")
            if res.get("status") == "INITIATED":
                res = bank.answer_challenge(res["tr_id"], res["challenge_id"], "123")
            if not step(f"{p['name']} payment {n + 1} ({res.get('status')})", res["ok"], res.get("error")):
                print("        A new account starts at zero balance: fund it, or ask the organisers for a funded account.")
                break

    print("\nChecks (record these for the demo)")
    payees = bank.list_payees()
    print(f"  payees the server sees: {[(p['name'], p['iban'][-4:], p['past_payments']) for p in payees]}")
    ok, body = bank.call("agent", "GET", f"{acct()}/{bank.agent_view}/counterparties")
    print(f"  agent can list payees itself: {ok}" + ("" if ok else f" ({body})"))
    res = bank.pay_payee(payees[0]["id"], "1.00", "seed check: agent pays an approved payee")
    print(f"  agent pays approved payee -> {res.get('status') if res['ok'] else res['error']}")
    res = bank.add_payee("Seed check payee", "IT89X0306909606100000047731", "agent")
    print(f"  agent add_payee -> {'ACCEPTED: the view is wrong, fix before the demo!' if res['ok'] else res['error']}")


if __name__ == "__main__":
    main()
