"""Mes emprunts : docs/features/mes-emprunts/fiche.md"""

from datetime import date

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models import Item, Reservation, User

URL = "/reservations/mes-emprunts"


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


def test_ac_01_1_emprunt_avec_objet_preteur_dates_et_etat(
    client_bob: TestClient, reservation_bob: Reservation, item_velo: Item, alice: User, bob: User
) -> None:
    r = client_bob.get(URL)
    assert r.status_code == 200
    assert r.json() == [{
        "id": reservation_bob.id,
        "item_id": item_velo.id,
        "borrower_id": bob.id,
        "date_debut": "2027-01-10",
        "date_fin": "2027-01-12",
        "statut": "active",
        "avis_depose": False,
        # égalité stricte : ni email ni autre donnée du prêteur
        "item": {
            "id": item_velo.id,
            "titre": "Vélo de ville",
            "owner": {"id": alice.id, "display_name": "Alice"},
        },
        "cout_total": 17.0,
    }]


def test_ac_01_2_tous_les_etats(
    client_bob: TestClient, db: Session, item_velo: Item, bob: User
) -> None:
    for mois, statut in ((1, "active"), (2, "terminee"), (3, "annulee")):
        _reserver(db, item_velo, bob, mois, statut)
    assert {e["statut"] for e in client_bob.get(URL).json()} == {"active", "terminee", "annulee"}


def test_ac_01_3_plus_recent_en_premier(
    client_bob: TestClient, db: Session, item_velo: Item, bob: User
) -> None:
    mars, juin, janvier = (_reserver(db, item_velo, bob, mois).id for mois in (3, 6, 1))
    assert [e["id"] for e in client_bob.get(URL).json()] == [juin, mars, janvier]
    # la limite garde les plus récents
    assert [e["id"] for e in client_bob.get(URL, params={"limit": 1}).json()] == [juin]


def test_emprunts_du_meme_jour_dernier_reserve_en_premier(
    client_bob: TestClient, db: Session, item_velo: Item, alice: User, bob: User
) -> None:
    tente = Item(owner_id=alice.id, titre="Tente", tarif_jour=5)
    db.add(tente)
    db.flush()
    premier = _reserver(db, item_velo, bob, 3).id
    second = _reserver(db, tente, bob, 3).id
    assert [e["id"] for e in client_bob.get(URL).json()] == [second, premier]


def test_skip_demesure_422(client_bob: TestClient) -> None:
    assert client_bob.get(URL, params={"skip": 10**20}).status_code == 422


def test_ac_01_4_anonyme_401(client: TestClient, reservation_bob: Reservation) -> None:
    assert client.get(URL).status_code == 401


@pytest.mark.parametrize("ruse", ["", "?borrower_id={bob}"])
def test_ac_01_5_pas_les_emprunts_des_autres(
    client_carol: TestClient, db: Session, item_velo: Item,
    reservation_bob: Reservation, bob: User, carol: User, ruse: str,
) -> None:
    le_mien = _reserver(db, item_velo, carol, 5)
    r = client_carol.get(URL + ruse.format(bob=bob.id))
    assert [e["id"] for e in r.json()] == [le_mien.id]


def test_ac_01_6_pas_les_prets_accordes(
    client_alice: TestClient, reservation_bob: Reservation
) -> None:
    r = client_alice.get(URL)
    assert r.status_code == 200
    assert r.json() == []


def test_ac_01_7_liste_vide(client_carol: TestClient) -> None:
    r = client_carol.get(URL)
    assert r.status_code == 200
    assert r.json() == []
