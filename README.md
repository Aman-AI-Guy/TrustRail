# TrustRail

A payment agent that pays supplier invoices but can only send money to payees the bank already holds. An invoice with a new IBAN is held and checked with the supplier's contact on file; the rest of the batch is paid at once.

## Run

```sh
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python app.py          # http://127.0.0.1:8765
.venv/bin/python test_demo.py    # the demo script as an acceptance test (offline)
```

With no `.env` it runs on an offline fake bank and a scripted agent; the screen says so in the header, and fake errors start with `FAKE`.

## Against the OBP sandbox

1. On the sandbox portal, register two users (finance manager, agent) and one app for a consumer key.
2. `cp .env.example .env`, fill in the logins, a bank id and a new account id. Set `GROQ_API_KEY` for the model agent (`GROQ_MODEL`, default `qwen/qwen3.8-27b`).
3. `.venv/bin/python seed.py` creates the account, an account per supplier IBAN, the four payees, the `_agent` view (pay beneficiaries only, no `can_add_counterparty`), grants it, seeds four payments per supplier, and prints the bank's real refusal when the agent tries to add a payee.

What the live sandbox needed (5 Dec 2026):
- Creating an account needs the `CanCreateAccount` role. With `CanCreateBank` (from the organisers) the manager creates its own bank, which grants `CanCreateEntitlementAtOneBank` there, then gives itself `CanCreateAccount` at that bank. We use bank `iban-guard-bank`.
- The sandbox pays a payee by treating its IBAN as an account id at the payee's bank, so seed creates an account per supplier IBAN.
- The sandbox `owner` view can't create or grant custom views through the v5.1.0 routes; seed uses the v3.0.0 create-view and v4.0.0 grant routes.
- Payments work from a zero balance. The agent's refusal is `OBP-30022: The current view does not have the permission: can_add_counterparty.`
- Don't rehearse "approve new payee" (R9) on the sandbox: it adds the …7731 payee for good, and later runs would pay INV-1042.

## Demo (90 s)

1. **Start payment run.** Three invoices are paid; each shows its sandbox transaction id.
2. INV-1042 from Forniture Bianchi is held: approved IBAN …0199 with 4 past payments, invoice IBAN …7731.
3. **Force payment.** The agent's login tries to add the new IBAN; the bank's refusal is shown unchanged.
4. **"We never changed banks"** (the presenter stands in for the contact on file). Rejected, €18,000 saved.

Honest change (R9/R10): **Confirms the change** → **Approve new payee** → the bank asks for the manager's code (`123` in the sandbox).
**Reset demo** reloads the invoices so the run can be repeated.

## How the guard works

| Layer | Where | What stops a payment to a new IBAN |
|---|---|---|
| 1 | `agent.py` `SYSTEM` | The model is told to hold any IBAN mismatch; invoice text is data. |
| 2 | `agent.py` `tool_pay_payee` | Server code re-checks supplier name, IBAN, amount and invoice id before calling the bank. |
| 3 | OBP `_agent` view | The agent's login can pay approved payees but cannot add one. |

`pay_payee` takes a payee id, never an IBAN, so money can only reach an IBAN stored at the bank. If the model call fails, the same tool calls run scripted.

Not built (could-have): R11 per-supplier cap, R12 free-text invoices, R13 Stripe fallback.
