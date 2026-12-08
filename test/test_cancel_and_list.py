def create_transfer(client):
    body = {"customerId": 1, "recipientId": 1, "amount": "100.00"}
    return client.post("/transfers", json=body).json()

def ids(response):
    return [item["id"] for item in response.json()]

def test_cancel_pending_transfer(client):
    created = create_transfer(client)
    response = client.patch(f"/transfers/{created['id']}/cancel")
    assert response.status_code == 200
    assert response.json()["status"] == "CANCELLED"
    assert client.get(f"/transfers/{created['id']}").json()["status"] == "CANCELLED"

def test_cancel_twice_returns_409(client):
    created = create_transfer(client)
    client.patch(f"/transfers/{created['id']}/cancel")
    response = client.patch(f"/transfers/{created['id']}/cancel")
    assert response.status_code == 409

def test_cancel_paid_transfer_returns_409(client):
    response = client.patch("/transfers/1/cancel")
    assert response.status_code == 409
    assert "PAID" in response.json()["detail"]

def test_cancel_missing_transfer_returns_404(client):
    assert client.patch("/transfers/9999/cancel").status_code == 404

def test_list_is_newest_first(client):
    assert ids(client.get("/customers/1/transfers")) == [4, 5, 3, 2, 1]

def test_list_filters_by_status(client):
    assert ids(client.get("/customers/1/transfers?status=PENDING")) == [4]

def test_list_status_filter_ignores_case(client):
    assert ids(client.get("/customers/1/transfers?status=paid")) == [3, 2, 1]

def test_list_is_empty_for_customer_without_transfers(client):
    response = client.get("/customers/4/transfers")
    assert response.status_code == 200
    assert response.json() == []

def test_list_unknown_customer_returns_404(client):
    assert client.get("/customers/9999/transfers").status_code == 404

def test_list_invalid_status_returns_400(client):
    response = client.get("/customers/1/transfers?status=BOGUS")
    assert response.status_code == 400