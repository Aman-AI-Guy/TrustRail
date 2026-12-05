# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users

- **Finance manager.** Owns the company account and the supplier list. Wants invoices paid without checking each one, and a clear alert when a supplier's bank details change.
- **Payment agent** (an AI model, or a scripted stand-in). Reads invoices and pays them with bank access limited to approved payees.
- **Supplier contact on file.** Confirms or denies a change of bank details.
- **Buyer:** a bank or an accounts-payable software vendor that would sell the guard to business customers.
- **Audience of the demo screen (confirmed 5 Dec 2026):** technical judges (payments and API people) at Hack the Transaction, Stripe Community Milan, watching a presenter drive the page on a projector.

## Product Purpose

TrustRail is a payment agent that pays supplier invoices but can only send money to payees the bank already holds. An invoice with a new IBAN is held and checked with the supplier's contact on file; the rest of the batch is paid at once. Success is one payment run shown end to end in 90 seconds, with real sandbox payments and a refusal that comes from the bank.

## Positioning

The control sits at the bank, not in a prompt. The agent's bank login can pay approved payees and cannot add one, so an agent that is fooled by invoice text still cannot send the money. EU Verification of Payee checks that a name matches an IBAN; it does not know the company has paid this supplier at a different IBAN for years.

## Operating Context

- Shown live on a projector, and recorded as a backup video. Read from several metres away.
- The 90-second demo script is the acceptance test: start the run, three invoices paid with transaction ids, INV-1042 held (approved IBAN …0199 with 4 past payments, invoice IBAN …7731), "Force payment" shows the bank's refusal, the contact answers "we never changed banks", €18,000 saved.
- Honest-change path: contact confirms, manager approves the new payee, bank asks for the manager's code.
- Runs against the Open Bank Project sandbox, or an offline fake bank with a scripted agent when there is no `.env`.

## Capabilities and Constraints

- One static page (`static/index.html`) served by FastAPI; no build step, no framework. It polls `GET /api/invoices` every second.
- Three guard layers: (1) the model is told to hold any IBAN mismatch, (2) server code re-checks name, IBAN, amount and invoice id before calling the bank, (3) the bank's `_agent` view has no `can_add_counterparty` permission.
- The bank's refusal is shown unchanged. On the sandbox it is `OBP-30022: The current view does not have the permission: can_add_counterparty.`
- When the bank is the offline fake, the screen says so and fake errors start with `FAKE`.
- "Contact" replies on the screen are the presenter standing in for the supplier contact; no real email is sent.
- Not built: per-supplier cap, free-text invoices, Stripe fallback.

## Brand Commitments

- Name: TrustRail (earlier working name: Supplier-IBAN Guard).
- Closing line of the demo: the agent was fooled, and it still could not send the money.

## Evidence on Hand

- Four demo invoices in `data/invoices.json`, four suppliers in `data/suppliers.json`.
- Real sandbox transaction ids and the real bank refusal when run against OBP.
- No customers, benchmarks or pricing exist; none may be invented.

## Product Principles

1. The bank's word is shown as the bank said it. Never paraphrase a refusal or a transaction id.
2. Show which party did what: agent, server, bank, contact, manager.
3. Legitimate invoices are paid without a human step; only the changed IBAN stops.
4. Say plainly when something is simulated (fake bank, scripted agent, stand-in contact).
