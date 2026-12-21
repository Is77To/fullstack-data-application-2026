"""Recherche d'un objet disponible : docs/features/recherche/fiche.md"""

from datetime import date
from decimal import Decimal

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models import Item, Reservation, User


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


def test_skip_demesure_422(client: TestClient, item_velo: Item) -> None:
    assert client.get("/items", params={"skip": 10**20}).status_code == 422


def test_mot_de_120_caracteres_accepte(client: TestClient, item_velo: Item) -> None:
    assert _titres(client, q="a" * 120) == []


@pytest.mark.parametrize("signe", ["%", "_"])
def test_ac_01_14_pourcent_cherche_tel_quel(
    client: TestClient, db: Session, alice: User, signe: str
) -> None:
    _objet(db, alice, "Perceuse")
    _objet(db, alice, f"Housse 100{signe} coton")
    assert _titres(client, q=signe) == [f"Housse 100{signe} coton"]


# --- Créneau -----------------------------------------------------------------
# reservation_bob : le vélo est pris du 10 au 12 janvier 2027.

CRENEAU = {"date_debut": "2027-01-10", "date_fin": "2027-01-12"}


@pytest.mark.parametrize(
    ("debut", "fin"),
    [
        ("2027-01-10", "2027-01-12"),  # identique
        ("2027-01-09", "2027-01-11"),  # à cheval sur le début
        ("2027-01-11", "2027-01-13"),  # à cheval sur la fin
        ("2027-01-10", "2027-01-11"),  # inclus
        ("2027-01-01", "2027-01-31"),  # englobant
    ],
)
def test_ac_01_1_objet_reserve_ecarte(
    client: TestClient, reservation_bob: Reservation, debut: str, fin: str
) -> None:
    assert _titres(client, date_debut=debut, date_fin=fin) == []


def test_ac_01_2_objet_sans_pret_propose(
    client: TestClient, db: Session, alice: User, reservation_bob: Reservation
) -> None:
    _objet(db, alice, "Tente")
    assert _titres(client, **CRENEAU) == ["Tente"]


@pytest.mark.parametrize(
    ("debut", "fin"), [("2027-01-12", "2027-01-14"), ("2027-01-08", "2027-01-10")]
)
def test_ac_01_3_creneaux_qui_se_touchent(
    client: TestClient, client_carol: TestClient, reservation_bob: Reservation, debut: str, fin: str
) -> None:
    creneau = {"date_debut": debut, "date_fin": fin}
    assert _titres(client, **creneau) == ["Vélo de ville"]
    # ce qui est proposé est vraiment réservable
    r = client_carol.post("/reservations", json={"item_id": reservation_bob.item_id, **creneau})
    assert r.status_code == 201


@pytest.mark.parametrize("statut", ["annulee", "terminee"])
def test_ac_01_4_pret_annule_ou_termine_ne_bloque_pas(
    client: TestClient, db: Session, reservation_bob: Reservation, statut: str
) -> None:
    reservation_bob.statut = statut
    db.flush()
    assert _titres(client, **CRENEAU) == ["Vélo de ville"]


def test_ac_01_5_objet_marque_indisponible_ecarte(
    client: TestClient, db: Session, alice: User
) -> None:
    _objet(db, alice, "Perceuse", disponible=False)
    assert _titres(client, **CRENEAU) == []


def test_ac_01_6_mot_et_dates(
    client: TestClient, db: Session, alice: User, bob: User
) -> None:
    prise = _objet(db, alice, "Perceuse prise")
    _objet(db, alice, "Perceuse libre")
    _objet(db, alice, "Tente libre")
    db.add(Reservation(
        item_id=prise.id, borrower_id=bob.id,
        date_debut=date(2027, 1, 10), date_fin=date(2027, 1, 12), statut="active",
    ))
    db.flush()
    assert _titres(client, q="perceuse", **CRENEAU) == ["Perceuse libre"]


def test_ac_01_9_anonyme_et_connecte_meme_resultat(
    client: TestClient, client_carol: TestClient, db: Session, alice: User,
    reservation_bob: Reservation,
) -> None:
    _objet(db, alice, "Tente")
    assert _titres(client, **CRENEAU) == _titres(client_carol, **CRENEAU) == ["Tente"]


def test_ac_01_10_mon_objet_est_propose(client_alice: TestClient, item_velo: Item) -> None:
    assert _titres(client_alice, **CRENEAU) == ["Vélo de ville"]


@pytest.mark.parametrize("champ", ["date_debut", "date_fin"])
def test_ac_01_11_une_seule_date_422(client: TestClient, item_velo: Item, champ: str) -> None:
    r = client.get("/items", params={champ: "2027-01-10"})
    assert r.status_code == 422
    assert "une date de début et une date de fin" in r.text


@pytest.mark.parametrize("fin", ["2027-01-10", "2027-01-09"])
def test_ac_01_12_creneau_invalide_422(client: TestClient, item_velo: Item, fin: str) -> None:
    r = client.get("/items", params={"date_debut": "2027-01-10", "date_fin": fin})
    assert r.status_code == 422
    assert "doit être après" in r.text
