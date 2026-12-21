"""Mes prêts accordés : docs/features/mes-prets/fiche.md"""

from datetime import date

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models import Item, Reservation, User

URL = "/reservations/mes-prets"


def _objet(db: Session, owner: User) -> Item:
    item = Item(owner_id=owner.id, titre="Tente", tarif_jour=5)
    db.add(item)
    db.flush()
    return item


def _reserver(
    db: Session, item: Item, emprunteur: User, mois: int, statut: str = "active"
) -> Reservation:
    reservation = Reservation(
        item_id=item.id, borrower_id=emprunteur.id,
        date_debut=date(2027, mois, 10), date_fin=date(2027, mois, 12), statut=statut,
    )
    db.add(reservation)
    db.flush()
    return reservation


def test_ac_01_1_pret_avec_objet_emprunteur_dates_et_etat(
    client_alice: TestClient, reservation_bob: Reservation, item_velo: Item, bob: User
) -> None:
    r = client_alice.get(URL)
    assert r.status_code == 200
    assert r.json() == [{
        "id": reservation_bob.id,
        "item_id": item_velo.id,
        "borrower_id": bob.id,
        "date_debut": "2027-01-10",
        "date_fin": "2027-01-12",
        "statut": "active",
        "avis_depose": False,
        "item": {"id": item_velo.id, "titre": "Vélo de ville"},
        "borrower": {"id": bob.id, "display_name": "Bob"},  # égalité stricte : pas d'email
    }]


def test_ac_01_2_tous_les_etats(
    client_alice: TestClient, db: Session, item_velo: Item, bob: User
) -> None:
    for mois, statut in ((1, "active"), (2, "terminee"), (3, "annulee")):
        _reserver(db, item_velo, bob, mois, statut)
    assert {p["statut"] for p in client_alice.get(URL).json()} == {"active", "terminee", "annulee"}


def test_ac_01_3_plus_recent_en_premier(
    client_alice: TestClient, db: Session, item_velo: Item, alice: User, bob: User, carol: User
) -> None:
    # mars est créé en dernier : trier par id seul donnerait un autre ordre
    juin = _reserver(db, item_velo, carol, 6).id
    juin_aussi = _reserver(db, _objet(db, alice), bob, 6).id
    mars = _reserver(db, item_velo, bob, 3).id
    assert [p["id"] for p in client_alice.get(URL).json()] == [juin_aussi, juin, mars]


def test_ac_01_4_anonyme_401(client: TestClient, reservation_bob: Reservation) -> None:
    assert client.get(URL).status_code == 401


@pytest.mark.parametrize("ruse", ["", "?owner_id={alice}"])
def test_ac_01_5_pas_les_prets_des_autres(
    client_carol: TestClient, db: Session, reservation_bob: Reservation,
    alice: User, bob: User, carol: User, ruse: str,
) -> None:
    le_mien = _reserver(db, _objet(db, carol), bob, 5)
    r = client_carol.get(URL + ruse.format(alice=alice.id))
    assert [p["id"] for p in r.json()] == [le_mien.id]


def test_ac_01_6_pas_mes_emprunts(client_bob: TestClient, reservation_bob: Reservation) -> None:
    r = client_bob.get(URL)
    assert (r.status_code, r.json()) == (200, [])


def test_ac_01_7_liste_vide(client_alice: TestClient, item_velo: Item) -> None:
    r = client_alice.get(URL)
    assert (r.status_code, r.json()) == (200, [])


def test_skip_demesure_422(client_alice: TestClient) -> None:
    assert client_alice.get(URL, params={"skip": 10**20}).status_code == 422
