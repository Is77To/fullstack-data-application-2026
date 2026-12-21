"""Recherche d'un objet disponible : docs/features/recherche/fiche.md"""

from decimal import Decimal

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models import Item, User


def _objet(db: Session, owner: User, titre: str, disponible: bool = True) -> Item:
    item = Item(
        owner_id=owner.id, titre=titre, tarif_jour=Decimal("5.00"), disponible=disponible
    )
    db.add(item)
    db.flush()
    return item


def _titres(client: TestClient, **criteres: str) -> list[str]:
    r = client.get("/items", params=criteres)
    assert r.status_code == 200, r.text
    return [item["titre"] for item in r.json()]


# --- Mot du titre ------------------------------------------------------------

@pytest.mark.parametrize("mot", ["perceuse", "PERCEUSE", "erce", "  perceuse  "])
def test_ac_01_7_mot_du_titre(client: TestClient, db: Session, alice: User, mot: str) -> None:
    _objet(db, alice, "Perceuse à percussion")
    _objet(db, alice, "Petite perceuse", disponible=False)  # sans dates, on affiche tout
    _objet(db, alice, "Tente")
    assert _titres(client, q=mot) == ["Perceuse à percussion", "Petite perceuse"]


@pytest.mark.parametrize("criteres", [{}, {"q": ""}, {"q": "   "}])
def test_ac_01_8_sans_critere_tous_les_objets(
    client: TestClient, db: Session, alice: User, criteres: dict[str, str]
) -> None:
    _objet(db, alice, "Perceuse")
    _objet(db, alice, "Tente", disponible=False)
    assert _titres(client, **criteres) == ["Perceuse", "Tente"]


@pytest.mark.parametrize("mot", ["\x00", "per\x00ceuse", "a" * 121])
def test_ac_01_13_mot_invalide_422(client: TestClient, item_velo: Item, mot: str) -> None:
    assert client.get("/items", params={"q": mot}).status_code == 422


def test_mot_de_120_caracteres_accepte(client: TestClient, item_velo: Item) -> None:
    assert _titres(client, q="a" * 120) == []


@pytest.mark.parametrize("signe", ["%", "_"])
def test_ac_01_14_pourcent_cherche_tel_quel(
    client: TestClient, db: Session, alice: User, signe: str
) -> None:
    _objet(db, alice, "Perceuse")
    _objet(db, alice, f"Housse 100{signe} coton")
    assert _titres(client, q=signe) == [f"Housse 100{signe} coton"]
