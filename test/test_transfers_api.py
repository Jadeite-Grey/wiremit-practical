import pytest

def valid_body(**overrides):
    body = {"customerId": 1, "recipientId": 1, "amount": "100.00"}
    body.update(overrides)
    return body

def test_health_ok(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}

def test_health_fails_when_database_unreachable(client, tmp_path, monkeypatch):
    monkeypatch.setenv("DATABASE_PATH", str(tmp_path / "missing" / "x.db"))
    response = client.get("/health")
    assert response.status_code == 503

def test_create_transfer(client):
    response = client.post("/transfers", json=valid_body())
    assert response.status_code == 201
    data = response.json()
    assert data["status"] == "PENDING"
    assert data["amount"] == "100.00"
    assert data["fee"] == "3.00"
    assert data["total"] == "103.00"

def test_create_transfer_applies_minimum_fee(client):
    data = client.post("/transfers", json=valid_body(amount="10.00")).json()
    assert data["fee"] == "2.00"
    assert data["total"] == "12.00"

@pytest.mark.parametrize("amount", ["10", "1000"])
def test_create_transfer_accepts_boundary_amounts(client, amount):
    response = client.post("/transfers", json=valid_body(amount=amount))
    assert response.status_code == 201

@pytest.mark.parametrize("body", [
    {"customerId": 1, "recipientId": 1, "amount": "9.99"},
    {"customerId": 1, "recipientId": 1, "amount": "1000.01"},
    {"customerId": 1, "recipientId": 1, "amount": "abc"},
    {"customerId": 1, "recipientId": 1, "amount": "10.005"},
    {"customerId": 1, "recipientId": 1},
    {"customerId": 999, "recipientId": 1, "amount": "50"},
    {"customerId": 1, "recipientId": 3, "amount": "50"},
])
def test_create_transfer_rejects_invalid_input(client, body):
    response = client.post("/transfers", json=body)
    assert response.status_code == 400
    assert response.json()["detail"]

def test_get_transfer(client):
    created = client.post("/transfers", json=valid_body()).json()
    response = client.get(f"/transfers/{created['id']}")
    assert response.status_code == 200
    assert response.json() == created

def test_get_transfer_not_found(client):
    assert client.get("/transfers/9999").status_code == 404