import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Item, User

NOUVEL_ITEM = {"titre": "Perceuse", "tarif_jour": 5}

# Les trois opérations réservées au propriétaire, avec le code attendu en cas de succès
ECRITURES = [
    pytest.param("PATCH", {"titre": "Nouveau titre"}, 200, id="patch"),
    pytest.param("PUT", {"titre": "Nouveau titre", "tarif_jour": 9}, 200, id="put"),
    pytest.param("DELETE", None, 204, id="delete"),
]


# --- Lecture : publique -------------------------------------------------------

@pytest.mark.parametrize("qui", ["client", "client_alice", "client_bob"])
def test_lister_items_public(request: pytest.FixtureRequest, item_velo: Item, qui: str) -> None:
    response = request.getfixturevalue(qui).get("/items")

    assert response.status_code == 200


@pytest.mark.parametrize("qui", ["client", "client_alice", "client_bob"])
def test_detail_item_public(request: pytest.FixtureRequest, item_velo: Item, qui: str) -> None:
    response = request.getfixturevalue(qui).get(f"/items/{item_velo.id}")

    assert response.status_code == 200


# --- Création : authentifié, propriétaire tiré du jeton -----------------------

def test_creer_item_anonyme_401(client: TestClient) -> None:
    response = client.post("/items", json=NOUVEL_ITEM)

    assert response.status_code == 401
    assert response.headers["WWW-Authenticate"] == "Bearer"


def test_creer_item_alice_lui_appartient(client_alice: TestClient, alice: User) -> None:
    response = client_alice.post("/items", json=NOUVEL_ITEM)

    assert response.status_code == 201
    assert response.json()["owner_id"] == alice.id


def test_creer_item_bob_lui_appartient(client_bob: TestClient, bob: User) -> None:
    response = client_bob.post("/items", json=NOUVEL_ITEM)

    assert response.status_code == 201
    assert response.json()["owner_id"] == bob.id


def test_owner_id_dans_le_corps_ne_permet_pas_d_usurper(
    client_alice: TestClient, bob: User, db: Session
) -> None:
    # Given : Alice tente de publier un item au nom de Bob
    response = client_alice.post("/items", json={**NOUVEL_ITEM, "owner_id": bob.id})

    # Then : le champ est refusé, et aucun item n'appartient à Bob
    assert response.status_code == 422
    assert db.scalars(select(Item).where(Item.owner_id == bob.id)).first() is None


# --- Modification et suppression : propriétaire uniquement --------------------

@pytest.mark.parametrize(("methode", "corps", "attendu"), ECRITURES)
def test_ecriture_item_anonyme_401(client: TestClient, item_velo: Item, methode: str, corps, attendu: int) -> None:
    response = client.request(methode, f"/items/{item_velo.id}", json=corps)

    assert response.status_code == 401


@pytest.mark.parametrize(("methode", "corps", "attendu"), ECRITURES)
def test_ecriture_item_proprietaire(client_alice: TestClient, item_velo: Item, methode: str, corps, attendu: int) -> None:
    response = client_alice.request(methode, f"/items/{item_velo.id}", json=corps)

    assert response.status_code == attendu


@pytest.mark.parametrize(("methode", "corps", "attendu"), ECRITURES)
def test_ecriture_item_autre_utilisateur_403(
    client_bob: TestClient, item_velo: Item, db: Session, methode: str, corps, attendu: int
) -> None:
    response = client_bob.request(methode, f"/items/{item_velo.id}", json=corps)

    assert response.status_code == 403
    db.refresh(item_velo)
    assert item_velo.titre == "Vélo de ville"  # rien n'a changé