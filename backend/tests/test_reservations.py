from datetime import date, timedelta

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models import Avis, Item, Reservation, User

ANNULATION = {"statut": "annulee"}
CLOTURE = {"statut": "terminee"}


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


def test_liste_reservations_indique_si_un_avis_existe(
    client_bob: TestClient, reservation_bob: Reservation, avis_bob: Avis
) -> None:
    reservations = client_bob.get("/reservations").json()

    assert {r["id"]: r["avis_depose"] for r in reservations} == {
        reservation_bob.id: False,
        avis_bob.reservation_id: True,
    }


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


def test_annuler_pret_termine_409(client_alice: TestClient, reservation_terminee: Reservation) -> None:
    # Sinon un prêteur pourrait bloquer un avis en annulant le prêt après l'avoir clôturé
    response = client_alice.patch(f"/reservations/{reservation_terminee.id}", json=ANNULATION)

    assert response.status_code == 409
    assert reservation_terminee.statut == "terminee"


@pytest.mark.parametrize("statut", ["active", "inconnu", ""])
def test_statut_non_prevu_422(client_alice: TestClient, reservation_bob: Reservation, statut: str) -> None:
    response = client_alice.patch(f"/reservations/{reservation_bob.id}", json={"statut": statut})

    assert response.status_code == 422
    assert reservation_bob.statut == "active"


# --- Clôture : propriétaire de l'item uniquement -------------------------------

def test_ac_02_1_cloturer_son_pret(client_alice: TestClient, reservation_bob: Reservation) -> None:
    response = client_alice.patch(f"/reservations/{reservation_bob.id}", json=CLOTURE)

    assert response.status_code == 200
    assert response.json()["statut"] == "terminee"


def test_ac_02_2_cloturer_anonyme_401(client: TestClient, reservation_bob: Reservation) -> None:
    response = client.patch(f"/reservations/{reservation_bob.id}", json=CLOTURE)

    assert response.status_code == 401
    assert reservation_bob.statut == "active"


@pytest.mark.parametrize("qui", ["client_bob", "client_carol"], ids=["emprunteur", "tiers"])
def test_ac_02_3_cloturer_sans_etre_proprietaire_403(
    request: pytest.FixtureRequest, reservation_bob: Reservation, qui: str
) -> None:
    response = request.getfixturevalue(qui).patch(f"/reservations/{reservation_bob.id}", json=CLOTURE)

    assert response.status_code == 403
    assert reservation_bob.statut == "active"


@pytest.mark.parametrize("statut", ["annulee", "terminee"])
def test_cloturer_droit_verifie_avant_l_etat_403(
    client_carol: TestClient, db: Session, reservation_bob: Reservation, statut: str
) -> None:
    # Un tiers n'a pas à apprendre l'état du prêt : 403 avant 409
    reservation_bob.statut = statut
    db.flush()

    assert client_carol.patch(f"/reservations/{reservation_bob.id}", json=CLOTURE).status_code == 403


def test_ac_02_4_cloturer_pret_introuvable_404(client_alice: TestClient) -> None:
    response = client_alice.patch("/reservations/999999", json=CLOTURE)

    assert response.status_code == 404


def test_ac_02_5_cloturer_pret_annule_409(
    client_alice: TestClient, db: Session, reservation_bob: Reservation
) -> None:
    reservation_bob.statut = "annulee"
    db.flush()

    response = client_alice.patch(f"/reservations/{reservation_bob.id}", json=CLOTURE)

    assert response.status_code == 409
    assert "annulé" in response.json()["detail"]
    assert reservation_bob.statut == "annulee"


def test_ac_02_6_cloturer_pret_deja_termine_409(
    client_alice: TestClient, db: Session, reservation_bob: Reservation
) -> None:
    reservation_bob.statut = "terminee"
    db.flush()

    response = client_alice.patch(f"/reservations/{reservation_bob.id}", json=CLOTURE)

    assert response.status_code == 409
    assert "déjà terminé" in response.json()["detail"]


def test_ac_02_7_cloturer_avant_la_date_de_fin(
    client_alice: TestClient, client_carol: TestClient, db: Session, item_velo: Item, bob: User
) -> None:
    # Given : un prêt en cours, dont la date de fin n'est pas passée
    debut, fin = date.today() - timedelta(days=1), date.today() + timedelta(days=5)
    pret = Reservation(item_id=item_velo.id, borrower_id=bob.id, date_debut=debut, date_fin=fin, statut="active")
    db.add(pret)
    db.flush()
    creneau = {"item_id": item_velo.id, "date_debut": debut.isoformat(), "date_fin": fin.isoformat()}
    assert client_carol.post("/reservations", json=creneau).status_code == 409

    # When : le prêteur le clôture
    response = client_alice.patch(f"/reservations/{pret.id}", json=CLOTURE)
    db.flush()  # en production, c'est le commit de get_db en fin de requête

    # Then : le prêt est terminé et le créneau est de nouveau réservable
    assert response.status_code == 200
    assert response.json()["statut"] == "terminee"
    assert client_carol.post("/reservations", json=creneau).status_code == 201
