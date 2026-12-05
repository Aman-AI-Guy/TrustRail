# Supplier-IBAN Guard

A hackathon implementation scaffold based on the supplied Project Requirements and Technical Design.

## What is included

- FastAPI backend and single-page dashboard
- Four structured sample invoices and local supplier/contact records
- Deterministic invoice processing with server-side IBAN validation
- Mock bank adapter for local development
- OBP adapter with manager and agent DirectLogin sessions
- Payment, hold, force-payee test, supplier reply and manager approval routes
- Visible transaction IDs and bank errors

## Important safety / integration notes

1. Start in `BANK_MODE=mock`. Mock transaction IDs and mock permission errors are clearly not real bank results.
2. Set `BANK_MODE=obp` only after obtaining sandbox credentials and configuring the bank/account IDs.
3. The OBP endpoints, API versions, custom-view permissions and payload fields in the technical design were not tested against a live authenticated sandbox during preparation. Confirm each endpoint/body against the current sandbox API Explorer.
4. A real OBP bank account may have zero balance. Confirm funding and transfer rules with the event organizers.
5. Do not expose `.env`, tokens, passwords or consumer keys. Never commit secrets.
6. The demo's seeded `past_payments` count is illustrative in mock mode. For an OBP demo, populate and verify actual historical payments and map them to suppliers before claiming that they are bank-sourced.
7. Supplier confirmation is simulated by dashboard buttons. No real email is sent.
8. The app uses in-memory invoice state. Restarting the server reloads the original JSON data. This is suitable for the short demo, not production.

## Run locally

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000

## Switch to OBP sandbox

Edit `.env`:

```env
BANK_MODE=obp
OBP_BASE_URL=https://apisandbox.openbankproject.com
OBP_BANK_ID=YOUR_BANK_ID
OBP_ACCOUNT_ID=YOUR_ACCOUNT_ID
OBP_ACCOUNT_VIEW=owner
OBP_AGENT_VIEW=_agent
OBP_CONSUMER_KEY=YOUR_CONSUMER_KEY
OBP_MANAGER_USERNAME=YOUR_MANAGER_USERNAME
OBP_MANAGER_PASSWORD=YOUR_MANAGER_PASSWORD
OBP_AGENT_USERNAME=YOUR_AGENT_USERNAME
OBP_AGENT_PASSWORD=YOUR_AGENT_PASSWORD
```

Restart the server.

### OBP setup still required

The Technical Design describes these setup operations:

- Register manager and agent users and an application/consumer key
- Create the company account as manager
- Create approved payees as manager
- Create custom `_agent` view with beneficiary payment and read permissions
- Exclude payee creation and arbitrary-account payment permissions
- Grant `_agent` view to agent
- Seed and verify historical payments

The included `OBPClient` covers login, payee listing/creation, payee payment and transaction-request listing. Custom-view creation/granting and account creation are intentionally left as explicit sandbox setup tasks because their exact request bodies and permissions must be verified against the live sandbox catalogue.

## API routes

- `GET /api/health`
- `GET /api/invoices`
- `GET /api/suppliers`
- `POST /api/run`
- `POST /api/invoices/{id}/force`
- `POST /api/invoices/{id}/reply` with `{"response":"deny"}` or `{"response":"confirm"}`
- `POST /api/invoices/{id}/approve` with `{"approved":true}`
- `GET /api/transactions`

## Suggested next implementation steps

1. Verify OBP login with both users.
2. Verify one manager-created payee.
3. Verify one small manager payment.
4. Create and test the restricted agent view.
5. Verify an agent payment to the approved payee.
6. Verify agent payee creation is rejected by OBP and preserve the exact response.
7. Only then run the full four-invoice demo.
