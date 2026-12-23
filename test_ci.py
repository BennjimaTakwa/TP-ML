import pytest
from fastapi.testclient import TestClient

from app import app

client = TestClient(app)

AT_RISK = {"age": 35, "salaire": 2500, "abonnement": "Standard", "anciennete": 1, "consommation": 10}
LOYAL = {"age": 50, "salaire": 4000, "abonnement": "Premium", "anciennete": 10, "consommation": 80}


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_at_risk_customer_leaves():
    response = client.post("/predict", json=AT_RISK)
    assert response.status_code == 200
    assert response.json()["churn"] == 1


def test_loyal_customer_stays():
    response = client.post("/predict", json=LOYAL)
    assert response.status_code == 200
    assert response.json()["churn"] == 0


@pytest.mark.parametrize("field, value", [("age", "abc"), ("abonnement", "Gold")])
def test_invalid_data_rejected(field, value):
    response = client.post("/predict", json={**AT_RISK, field: value})
    assert response.status_code == 422
