from datetime import date

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import Avis, Item, Reservation, User

AVIS = {"note": 4, "commentaire": "Vélo en parfait état"}


def _url(reservation: Reservation) -> str:
    return f"/reservations/{reservation.id}/avis"


def _nombre_avis(db: Session) -> int:
    return db.scalar(select(func.count()).select_from(Avis))


# --- Cas acceptés ------------------------------------------------------------

@pytest.mark.parametrize("note", [1, 5])
def test_ac_01_1_avis_sans_commentaire(
    client_bob: TestClient, db: Session, reservation_terminee: Reservation, note: int
) -> None:
    response = client_bob.post(_url(reservation_terminee), json={"note": note})

    assert response.status_code == 201
    assert response.json()["reservation_id"] == reservation_terminee.id
    assert response.json()["note"] == note
    assert response.json()["commentaire"] is None
    assert _nombre_avis(db) == 1


def test_ac_01_2_avis_avec_commentaire(
    client_bob: TestClient, db: Session, reservation_terminee: Reservation
) -> None:
    response = client_bob.post(_url(reservation_terminee), json=AVIS)

    assert response.status_code == 201
    en_base = db.execute(
        select(Avis.note, Avis.commentaire).where(Avis.reservation_id == reservation_terminee.id)
    ).one()
    assert tuple(en_base) == (4, "Vélo en parfait état")


def test_ac_01_3_second_avis_sur_un_autre_pret_du_meme_preteur(
    client_bob: TestClient, db: Session, item_velo: Item, bob: User, avis_bob: Avis
) -> None:
    autre_pret = Reservation(
        item_id=item_velo.id, borrower_id=bob.id,
        date_debut=date(2026, 2, 1), date_fin=date(2026, 2, 3), statut="terminee",
    )
    db.add(autre_pret)
    db.flush()

    response = client_bob.post(_url(autre_pret), json={"note": 5})

    assert response.status_code == 201
    assert _nombre_avis(db) == 2


# --- Refus : accès -----------------------------------------------------------

def test_ac_01_4_avis_anonyme_401(client: TestClient, db: Session, reservation_terminee: Reservation) -> None:
    response = client.post(_url(reservation_terminee), json=AVIS)

    assert response.status_code == 401
    assert _nombre_avis(db) == 0


@pytest.mark.parametrize("qui", ["client_alice", "client_carol"], ids=["preteuse", "tiers"])
def test_ac_01_5_avis_sur_le_pret_d_un_autre_403(
    request: pytest.FixtureRequest, db: Session, reservation_terminee: Reservation, qui: str
) -> None:
    response = request.getfixturevalue(qui).post(_url(reservation_terminee), json=AVIS)

    assert response.status_code == 403
    assert "emprunteur" in response.json()["detail"]
    assert _nombre_avis(db) == 0


@pytest.mark.parametrize("statut", ["active", "annulee"])
def test_avis_droit_verifie_avant_l_etat_403(
    client_carol: TestClient, db: Session, reservation_terminee: Reservation, statut: str
) -> None:
    reservation_terminee.statut = statut
    db.flush()

    assert client_carol.post(_url(reservation_terminee), json=AVIS).status_code == 403


def test_ac_01_6_avis_sur_pret_introuvable_404(client_bob: TestClient) -> None:
    assert client_bob.post("/reservations/999999/avis", json=AVIS).status_code == 404


def test_ac_01_13_avis_sur_son_propre_materiel_403(
    client_alice: TestClient, db: Session, item_velo: Item, alice: User
) -> None:
    pret = Reservation(
        item_id=item_velo.id, borrower_id=alice.id,
        date_debut=date(2026, 1, 10), date_fin=date(2026, 1, 12), statut="terminee",
    )
    db.add(pret)
    db.flush()

    response = client_alice.post(_url(pret), json=AVIS)

    assert response.status_code == 403
    assert "propre matériel" in response.json()["detail"]
    assert _nombre_avis(db) == 0


# --- Refus : état du prêt ----------------------------------------------------

def test_ac_01_7_avis_sur_pret_non_cloture_409(
    client_bob: TestClient, db: Session, reservation_terminee: Reservation
) -> None:
    # Dates passées, mais le prêteur n'a pas clôturé : la date ne suffit pas
    reservation_terminee.statut = "active"
    db.flush()

    response = client_bob.post(_url(reservation_terminee), json=AVIS)

    assert response.status_code == 409
    assert "pas terminé" in response.json()["detail"]
    assert _nombre_avis(db) == 0


def test_ac_01_8_second_avis_sur_le_meme_pret_409(
    client_bob: TestClient, db: Session, avis_bob: Avis
) -> None:
    response = client_bob.post(f"/reservations/{avis_bob.reservation_id}/avis", json={"note": 1})

    assert response.status_code == 409
    assert "déjà laissé un avis" in response.json()["detail"]
    assert db.scalars(select(Avis.note)).all() == [4]


def test_ac_01_12_avis_sur_pret_annule_409(
    client_bob: TestClient, db: Session, reservation_terminee: Reservation
) -> None:
    reservation_terminee.statut = "annulee"
    db.flush()

    response = client_bob.post(_url(reservation_terminee), json=AVIS)

    assert response.status_code == 409
    assert "annulé" in response.json()["detail"]
    assert _nombre_avis(db) == 0


# --- Refus : données invalides -----------------------------------------------

def test_ac_01_9_avis_sans_note_422(client_bob: TestClient, reservation_terminee: Reservation) -> None:
    response = client_bob.post(_url(reservation_terminee), json={"commentaire": "Sans note"})

    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["body", "note"]


@pytest.mark.parametrize("note", [0, 6, 4.5, "4", True])
def test_ac_01_10_note_invalide_422(
    client_bob: TestClient, reservation_terminee: Reservation, note: object
) -> None:
    response = client_bob.post(_url(reservation_terminee), json={"note": note})

    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["body", "note"]


@pytest.mark.parametrize(("longueur", "attendu"), [(1000, 201), (1001, 422)])
def test_ac_01_11_commentaire_trop_long_422(
    client_bob: TestClient, reservation_terminee: Reservation, longueur: int, attendu: int
) -> None:
    response = client_bob.post(_url(reservation_terminee), json={"note": 4, "commentaire": "é" * longueur})

    assert response.status_code == attendu


def test_commentaire_avec_caractere_nul_422(
    client_bob: TestClient, reservation_terminee: Reservation
) -> None:
    # PostgreSQL ne sait pas stocker ce caractère : sans contrôle, erreur 500
    response = client_bob.post(_url(reservation_terminee), json={"note": 4, "commentaire": "a\u0000b"})

    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["body", "commentaire"]


def test_identite_dans_le_corps_refusee_422(
    client_bob: TestClient, reservation_terminee: Reservation, carol: User
) -> None:
    response = client_bob.post(_url(reservation_terminee), json={**AVIS, "borrower_id": carol.id})

    assert response.status_code == 422


# --- Décision technique ------------------------------------------------------

@pytest.mark.parametrize("commentaire", ["", "   "])
def test_commentaire_vide_enregistre_comme_absent(
    client_bob: TestClient, reservation_terminee: Reservation, commentaire: str
) -> None:
    response = client_bob.post(_url(reservation_terminee), json={"note": 4, "commentaire": commentaire})

    assert response.status_code == 201
    assert response.json()["commentaire"] is None
