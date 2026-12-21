"""Pas de N+1 : le nombre de requêtes SQL ne dépend pas du nombre de lignes lues."""

from datetime import date

from fastapi.testclient import TestClient
from sqlalchemy import event
from sqlalchemy.orm import Session

from app.models import Avis, Item, Reservation, User


def _creer_avis(db: Session, item_id: int, auteur_id: int) -> None:
    pret = Reservation(
        item_id=item_id, borrower_id=auteur_id,
        date_debut=date(2026, 1, 10), date_fin=date(2026, 1, 12), statut="terminee",
    )
    db.add(Avis(reservation=pret, note=4, commentaire="Bien"))
    db.flush()


def _nombre_de_select(client: TestClient, db: Session, url: str) -> int:
    requetes: list[str] = []

    def noter(conn, cursor, statement, parameters, context, executemany) -> None:
        if statement.lstrip().upper().startswith("SELECT"):
            requetes.append(statement)

    db.expunge_all()  # session vide, comme au début d'une vraie requête
    connexion = db.connection()
    event.listen(connexion, "before_cursor_execute", noter)
    try:
        assert client.get(url).status_code == 200
    finally:
        event.remove(connexion, "before_cursor_execute", noter)
    return len(requetes)


def test_liste_des_reservations_sans_n_plus_1(
    client_alice: TestClient, db: Session, item_velo: Item, bob: User, carol: User
) -> None:
    item_id, bob_id, carol_id = item_velo.id, bob.id, carol.id
    _creer_avis(db, item_id, bob_id)
    avec_une_ligne = _nombre_de_select(client_alice, db, "/reservations")
    _creer_avis(db, item_id, carol_id)
    _creer_avis(db, item_id, carol_id)

    assert avec_une_ligne > 0
    assert _nombre_de_select(client_alice, db, "/reservations") == avec_une_ligne


def test_reputation_sans_n_plus_1(
    client: TestClient, db: Session, item_velo: Item, bob: User, carol: User
) -> None:
    item_id, bob_id, carol_id = item_velo.id, bob.id, carol.id
    _creer_avis(db, item_id, bob_id)
    avec_un_avis = _nombre_de_select(client, db, f"/items/{item_id}/reputation")
    _creer_avis(db, item_id, carol_id)

    assert avec_un_avis > 0
    assert _nombre_de_select(client, db, f"/items/{item_id}/reputation") == avec_un_avis


def test_mes_emprunts_sans_n_plus_1(
    client_bob: TestClient, db: Session, item_velo: Item, alice: User, bob: User, carol: User
) -> None:
    item_id, alice_id, bob_id, carol_id = item_velo.id, alice.id, bob.id, carol.id
    _creer_avis(db, item_id, bob_id)
    avec_un_emprunt = _nombre_de_select(client_bob, db, "/reservations/mes-emprunts")
    for owner_id in (alice_id, carol_id):  # autre objet, puis autre prêteur
        item = Item(owner_id=owner_id, titre="Autre objet", tarif_jour=5)
        db.add(item)
        db.flush()
        _creer_avis(db, item.id, bob_id)

    assert avec_un_emprunt > 0
    assert _nombre_de_select(client_bob, db, "/reservations/mes-emprunts") == avec_un_emprunt


def test_mes_prets_sans_n_plus_1(
    client_alice: TestClient, db: Session, item_velo: Item, alice: User, bob: User, carol: User
) -> None:
    alice_id, bob_id, carol_id = alice.id, bob.id, carol.id
    _creer_avis(db, item_velo.id, bob_id)
    avec_un_pret = _nombre_de_select(client_alice, db, "/reservations/mes-prets")
    for emprunteur_id in (bob_id, carol_id):
        item = Item(owner_id=alice_id, titre="Autre objet", tarif_jour=5)
        db.add(item)
        db.flush()
        _creer_avis(db, item.id, emprunteur_id)

    assert avec_un_pret > 0
    assert _nombre_de_select(client_alice, db, "/reservations/mes-prets") == avec_un_pret
