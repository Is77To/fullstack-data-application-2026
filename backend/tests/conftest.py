import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.routers import items, reservations


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture(autouse=True)
def reset_storage():
    items.FAKE_DB.clear()
    items._next_id = 1

    reservations.FAKE_DB.clear()
    reservations._next_id = 1

    yield


@pytest.fixture
def item_cree(client):
    response = client.post(
        "/items",
        json={
            "titre": "Vélo de test",
            "description": "Un vélo pour les tests",
            "tarif_jour": 15.0,
            "disponible": True,
        },
    )
    assert response.status_code == 201, response.text
    return response.json()