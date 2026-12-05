from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health():
    assert client.get("/api/health").status_code == 200

def test_invoice_list():
    response = client.get("/api/invoices")
    assert response.status_code == 200
    assert len(response.json()) == 4
