import pytest
from fastapi.testclient import TestClient

from app.models import Item, Reservation, User

ANNULATION = {"statut": "annulee"}


def _creneau(item: Item) -> dict:
    return {"item_id": item.id, "date_debut": "2027-02-01", "date_fin": "2027-02-05"}


# --- Création : authentifié, emprunteur tiré du jeton -------------------------

def test_reserver_anonyme_401(client: TestClient, item_velo: Item) -> None:
    response = client.post("/reservations", json=_creneau(item_velo))

    assert response.status_code == 401


def test_reserver_emprunteur_tire_du_jeton(client_bob: TestClient, item_velo: Item, bob: User) -> None:
    response = client_bob.post("/reservations", json=_creneau(item_velo))

    assert response.status_code == 201
    assert response.json()["borrower_id"] == bob.id


def test_borrower_id_dans_le_corps_refuse(client_bob: TestClient, item_velo: Item, alice: User) -> None:
    response = client_bob.post("/reservations", json={**_creneau(item_velo), "borrower_id": alice.id})

    assert response.status_code == 422


# --- Lecture : authentifié -----------------------------------------------------

def test_lister_reservations_anonyme_401(client: TestClient) -> None:
    assert client.get("/reservations").status_code == 401


def test_lister_reservations_authentifie_200(client_alice: TestClient, reservation_bob: Reservation) -> None:
    assert client_alice.get("/reservations").status_code == 200


def test_detail_reservation_anonyme_401(client: TestClient, reservation_bob: Reservation) -> None:
    assert client.get(f"/reservations/{reservation_bob.id}").status_code == 401


def test_detail_reservation_authentifie_200(client_bob: TestClient, reservation_bob: Reservation) -> None:
    assert client_bob.get(f"/reservations/{reservation_bob.id}").status_code == 200


# --- Annulation : emprunteur ou propriétaire de l'item -------------------------

def test_annuler_anonyme_401(client: TestClient, reservation_bob: Reservation) -> None:
    response = client.patch(f"/reservations/{reservation_bob.id}", json=ANNULATION)

    assert response.status_code == 401


@pytest.mark.parametrize("qui", ["client_bob", "client_alice"], ids=["emprunteur", "proprietaire_item"])
def test_annuler_autorise(request: pytest.FixtureRequest, reservation_bob: Reservation, qui: str) -> None:
    response = request.getfixturevalue(qui).patch(f"/reservations/{reservation_bob.id}", json=ANNULATION)

    assert response.status_code == 200
    assert response.json()["statut"] == "annulee"


def test_annuler_autre_utilisateur_403(client_carol: TestClient, reservation_bob: Reservation) -> None:
    response = client_carol.patch(f"/reservations/{reservation_bob.id}", json=ANNULATION)

    assert response.status_code == 403