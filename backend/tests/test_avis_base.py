"""La base refuse d'elle-même un avis incohérent, même si le code Python l'oublie."""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import delete, func, insert, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models import Avis, Item, Reservation


def _inserer(db: Session, **valeurs: object) -> None:
    db.execute(insert(Avis).values(**valeurs))


def test_ac_01_8_base_refuse_deux_avis_sur_un_pret(db: Session, avis_bob: Avis) -> None:
    with pytest.raises(IntegrityError, match="avis_reservation_id_key"):
        _inserer(db, reservation_id=avis_bob.reservation_id, note=5)


def test_ac_01_9_base_refuse_un_avis_sans_note(db: Session, reservation_terminee: Reservation) -> None:
    with pytest.raises(IntegrityError, match='"note"'):
        _inserer(db, reservation_id=reservation_terminee.id, commentaire="Sans note")


@pytest.mark.parametrize("note", [0, 6])
def test_ac_01_10_base_refuse_une_note_hors_bornes(
    db: Session, reservation_terminee: Reservation, note: int
) -> None:
    with pytest.raises(IntegrityError, match="avis_note_check"):
        _inserer(db, reservation_id=reservation_terminee.id, note=note)


def test_ac_01_11_base_refuse_un_commentaire_trop_long(
    db: Session, reservation_terminee: Reservation
) -> None:
    with pytest.raises(IntegrityError, match="avis_commentaire_longueur_check"):
        _inserer(db, reservation_id=reservation_terminee.id, note=4, commentaire="a" * 1001)


def test_la_base_supprime_l_avis_avec_la_reservation(db: Session, avis_bob: Avis) -> None:
    # DELETE direct, sans passer par la cascade de l'ORM : seule la clé étrangère agit
    db.execute(
        delete(Reservation).where(Reservation.id == avis_bob.reservation_id),
        execution_options={"synchronize_session": False},
    )

    assert db.scalar(select(func.count()).select_from(Avis)) == 0


def test_supprimer_un_objet_supprime_ses_avis(
    client_alice: TestClient, db: Session, item_velo: Item, avis_bob: Avis
) -> None:
    db.expire_all()  # comme en production : la requête repart d'une session vide

    response = client_alice.delete(f"/items/{item_velo.id}")
    db.flush()

    assert response.status_code == 204
    assert db.scalar(select(func.count()).select_from(Avis)) == 0
