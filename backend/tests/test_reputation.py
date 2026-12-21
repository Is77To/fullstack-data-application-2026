from datetime import date, datetime, timezone
from decimal import Decimal

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models import Avis, Item, Reservation, User


def _creer_item(db: Session, owner: User, titre: str) -> Item:
    item = Item(owner_id=owner.id, titre=titre, tarif_jour=Decimal("5.00"))
    db.add(item)
    db.flush()
    return item


def _creer_avis(
    db: Session, item: Item, auteur: User, note: int,
    commentaire: str | None = None, le: datetime | None = None,
) -> Avis:
    """Un avis sur un nouveau prêt terminé de cet objet."""
    pret = Reservation(
        item_id=item.id, borrower_id=auteur.id,
        date_debut=date(2026, 1, 10), date_fin=date(2026, 1, 12), statut="terminee",
    )
    avis = Avis(reservation=pret, note=note, commentaire=commentaire)
    if le is not None:
        avis.created_at = le
    db.add(avis)
    db.flush()
    return avis


def _reputation(client: TestClient, item: Item) -> dict:
    response = client.get(f"/items/{item.id}/reputation")
    assert response.status_code == 200
    return response.json()


# --- Moyenne et nombre d'avis ------------------------------------------------

def test_ac_03_1_moyenne_de_quatre_et_cinq(
    client: TestClient, db: Session, item_velo: Item, bob: User, carol: User
) -> None:
    _creer_avis(db, item_velo, bob, 4)
    _creer_avis(db, item_velo, carol, 5)

    assert _reputation(client, item_velo)["note_moyenne"] == 4.5


def test_ac_03_2_nombre_d_avis(
    client: TestClient, db: Session, item_velo: Item, bob: User, carol: User
) -> None:
    _creer_avis(db, item_velo, bob, 4)
    _creer_avis(db, item_velo, carol, 5)

    assert _reputation(client, item_velo)["nombre_avis"] == 2


def test_ac_03_3_avis_de_tous_les_objets_du_preteur(
    client: TestClient, db: Session, item_velo: Item, alice: User, bob: User, carol: User
) -> None:
    perceuse = _creer_item(db, alice, "Perceuse")
    echelle_de_carol = _creer_item(db, carol, "Échelle")
    _creer_avis(db, item_velo, bob, 2, "Vélo moyen")
    _creer_avis(db, perceuse, bob, 5, "Bonne perceuse")
    _creer_avis(db, echelle_de_carol, bob, 1, "Avis sur une autre prêteuse")

    reputation = _reputation(client, item_velo)

    assert reputation == _reputation(client, perceuse)
    assert (reputation["note_moyenne"], reputation["nombre_avis"]) == (3.5, 2)
    assert {c["commentaire"] for c in reputation["commentaires"]} == {"Vélo moyen", "Bonne perceuse"}


def test_moyenne_arrondie_a_une_decimale(
    client: TestClient, db: Session, item_velo: Item, bob: User
) -> None:
    for note in (4, 4, 4, 5):  # 4,25 : l'arrondi de Python donnerait 4,2
        _creer_avis(db, item_velo, bob, note)

    assert _reputation(client, item_velo)["note_moyenne"] == 4.3


# --- Accès -------------------------------------------------------------------

def test_ac_03_4_meme_reputation_anonyme_et_connecte(
    client: TestClient, client_alice: TestClient, client_bob: TestClient, item_velo: Item, avis_bob: Avis
) -> None:
    anonyme = _reputation(client, item_velo)

    assert anonyme["nombre_avis"] == 1
    assert anonyme == _reputation(client_alice, item_velo) == _reputation(client_bob, item_velo)


def test_ac_03_5_preteur_sans_avis(client: TestClient, item_velo: Item) -> None:
    assert _reputation(client, item_velo) == {"note_moyenne": None, "nombre_avis": 0, "commentaires": []}


def test_ac_03_6_objet_introuvable_404(client: TestClient) -> None:
    assert client.get("/items/999999/reputation").status_code == 404


# --- Commentaires ------------------------------------------------------------

def test_ac_03_7_commentaire_lisible(
    client: TestClient, db: Session, item_velo: Item, carol: User, avis_bob: Avis
) -> None:
    _creer_avis(db, item_velo, carol, 5)  # sans commentaire : compté, mais pas listé

    reputation = _reputation(client, item_velo)

    assert reputation["nombre_avis"] == 2
    assert [(c["note"], c["commentaire"]) for c in reputation["commentaires"]] == [(4, "Vélo en parfait état")]


def test_ac_03_8_auteur_sans_email(client: TestClient, item_velo: Item, bob: User, avis_bob: Avis) -> None:
    response = client.get(f"/items/{item_velo.id}/reputation")

    assert response.json()["commentaires"][0]["auteur"] == {"display_name": "Bob"}
    assert bob.email not in response.text


def test_ac_03_9_commentaires_du_plus_recent_au_plus_ancien(
    client: TestClient, db: Session, item_velo: Item, bob: User
) -> None:
    # Dates fixées à la main (now() est constant dans une transaction) et créées dans le désordre
    for jour in (15, 25, 5):
        _creer_avis(db, item_velo, bob, 4, f"le {jour}", datetime(2026, 3, jour, tzinfo=timezone.utc))

    commentaires = _reputation(client, item_velo)["commentaires"]

    assert [c["commentaire"] for c in commentaires] == ["le 25", "le 15", "le 5"]


def test_reputation_limitee_aux_vingt_commentaires_recents(
    client: TestClient, db: Session, item_velo: Item, bob: User
) -> None:
    meme_date = datetime(2026, 3, 1, tzinfo=timezone.utc)  # à date égale, l'id départage
    for numero in range(21):
        _creer_avis(db, item_velo, bob, 4, f"avis {numero}", meme_date)

    reputation = _reputation(client, item_velo)

    assert reputation["nombre_avis"] == 21
    assert [c["commentaire"] for c in reputation["commentaires"]] == [f"avis {n}" for n in range(20, 0, -1)]
