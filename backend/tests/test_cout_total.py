"""Coût total d'un prêt : docs/features/cout-total/fiche.md"""

from datetime import date
from decimal import Decimal

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models import Item, Reservation

URL = "/reservations/mes-emprunts"


def _cout(client: TestClient) -> float | None:
    r = client.get(URL)
    assert r.status_code == 200
    return r.json()[0]["cout_total"]


# reservation_bob : le vélo à 8,50 € par jour, du 10 au 12 janvier 2027.

def test_ac_01_1_deux_jours(client_bob: TestClient, reservation_bob: Reservation) -> None:
    assert _cout(client_bob) == 17.0


def test_ac_01_2_un_jour(
    client_bob: TestClient, db: Session, reservation_bob: Reservation
) -> None:
    reservation_bob.date_fin = date(2027, 1, 11)
    db.flush()
    assert _cout(client_bob) == 8.5


def test_ac_01_3_centimes_exacts(
    client_bob: TestClient, db: Session, reservation_bob: Reservation, item_velo: Item
) -> None:
    item_velo.tarif_jour = Decimal("0.10")
    reservation_bob.date_fin = date(2027, 1, 13)
    db.flush()
    assert _cout(client_bob) == 0.3  # 3 * 0.1 donne 0.30000000000000004 en flottants


def test_ac_01_4_pret_annule_sans_cout(
    client_bob: TestClient, db: Session, reservation_bob: Reservation
) -> None:
    reservation_bob.statut = "annulee"
    db.flush()
    assert _cout(client_bob) is None


def test_pret_termine_garde_son_cout(
    client_bob: TestClient, reservation_terminee: Reservation
) -> None:
    assert _cout(client_bob) == 17.0


def test_ac_01_5_suit_le_tarif_actuel(
    client_bob: TestClient, client_alice: TestClient, reservation_bob: Reservation
) -> None:
    r = client_alice.patch(f"/items/{reservation_bob.item_id}", json={"tarif_jour": 10})
    assert r.status_code == 200
    assert _cout(client_bob) == 20.0


def test_ac_01_6_anonyme_401(client: TestClient, reservation_bob: Reservation) -> None:
    assert client.get(URL).status_code == 401
