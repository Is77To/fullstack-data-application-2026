"""Gérer mes objets : docs/features/gerer-objets/fiche.md"""

from typing import Any

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models import Item, Reservation

CORPS = {"titre": "Vélo pliant", "description": "Révisé", "tarif_jour": 12.5, "disponible": False}


# --- US-01 : modifier ----------------------------------------------------------

def test_ac_01_1_modifier_son_objet(client_alice: TestClient, item_velo: Item) -> None:
    assert client_alice.put(f"/items/{item_velo.id}", json=CORPS).status_code == 200
    lu = client_alice.get(f"/items/{item_velo.id}").json()
    assert {champ: lu[champ] for champ in CORPS} == CORPS


def test_ac_01_2_modifier_anonyme_401(client: TestClient, item_velo: Item) -> None:
    assert client.put(f"/items/{item_velo.id}", json=CORPS).status_code == 401


def test_ac_01_3_modifier_objet_d_un_autre_403(
    client_bob: TestClient, db: Session, item_velo: Item
) -> None:
    assert client_bob.put(f"/items/{item_velo.id}", json=CORPS).status_code == 403
    db.refresh(item_velo)
    assert item_velo.titre == "Vélo de ville"


def test_ac_01_4_modifier_objet_introuvable_404(client_alice: TestClient) -> None:
    assert client_alice.put("/items/999999", json=CORPS).status_code == 404


@pytest.mark.parametrize("methode", ["PUT", "PATCH"])
@pytest.mark.parametrize(
    "invalide",
    [
        {"titre": None}, {"titre": "ab"}, {"titre": "     "}, {"titre": "ab\x00cd"},
        {"description": "ab\x00cd"},
        {"tarif_jour": None}, {"tarif_jour": 0}, {"tarif_jour": -1},
        {"disponible": None},
    ],
)
def test_ac_01_5_valeur_invalide_422(
    client_alice: TestClient, item_velo: Item, methode: str, invalide: dict[str, Any]
) -> None:
    corps = {**CORPS, **invalide} if methode == "PUT" else invalide
    r = client_alice.request(methode, f"/items/{item_velo.id}", json=corps)
    assert r.status_code == 422


def test_creer_avec_caractere_nul_422(client_alice: TestClient) -> None:
    assert client_alice.post("/items", json={**CORPS, "titre": "ab\x00cd"}).status_code == 422


def test_effacer_la_description(client_alice: TestClient, item_velo: Item) -> None:
    r = client_alice.patch(f"/items/{item_velo.id}", json={"description": None})
    assert (r.status_code, r.json()["description"]) == (200, None)


# --- US-02 : supprimer ---------------------------------------------------------

@pytest.mark.parametrize("statut", [None, "annulee", "terminee"])
def test_ac_02_1_supprimer_son_objet(
    client_alice: TestClient, db: Session, item_velo: Item, request: pytest.FixtureRequest,
    statut: str | None,
) -> None:
    if statut:
        request.getfixturevalue("reservation_bob").statut = statut
        db.flush()
    assert client_alice.delete(f"/items/{item_velo.id}").status_code == 204
    assert client_alice.get(f"/items/{item_velo.id}").status_code == 404


def test_ac_02_2_supprimer_anonyme_401(client: TestClient, item_velo: Item) -> None:
    assert client.delete(f"/items/{item_velo.id}").status_code == 401


def test_ac_02_3_supprimer_objet_d_un_autre_403(
    client_bob: TestClient, reservation_bob: Reservation
) -> None:
    # prêt en cours : le droit est vérifié avant l'état
    assert client_bob.delete(f"/items/{reservation_bob.item_id}").status_code == 403


def test_ac_02_4_supprimer_objet_introuvable_404(client_alice: TestClient) -> None:
    assert client_alice.delete("/items/999999").status_code == 404


def test_ac_02_5_supprimer_pendant_un_pret_409(
    client_alice: TestClient, reservation_bob: Reservation
) -> None:
    url = f"/items/{reservation_bob.item_id}"
    r = client_alice.delete(url)
    assert r.status_code == 409
    assert "prêt est en cours" in r.json()["detail"]
    assert client_alice.get(url).status_code == 200
