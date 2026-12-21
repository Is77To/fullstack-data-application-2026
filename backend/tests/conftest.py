from collections.abc import Iterator
from datetime import date
from decimal import Decimal

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import Engine, create_engine, make_url, text
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.core.config import settings
from app.core.security import create_access_token
from app.main import app
from app.models import Avis, Base, Item, Reservation, User


# --- Base de test ------------------------------------------------------------

def _creer_base_si_absente(url: str) -> None:
    """Crée la base de test au premier lancement (clone neuf)."""
    nom = make_url(url).database
    admin = create_engine(make_url(url).set(database="postgres"), isolation_level="AUTOCOMMIT")
    with admin.connect() as connection:
        existe = connection.scalar(
            text("SELECT 1 FROM pg_database WHERE datname = :nom"), {"nom": nom}
        )
        if not existe:
            connection.execute(text(f"CREATE DATABASE {admin.dialect.identifier_preparer.quote(nom)}"))
    admin.dispose()


@pytest.fixture(scope="session")
def engine() -> Iterator[Engine]:
    if not settings.test_database_url:
        pytest.exit("TEST_DATABASE_URL n'est pas défini dans .env", returncode=1)
    _creer_base_si_absente(settings.test_database_url)
    engine = create_engine(settings.test_database_url)
    with engine.begin() as connection:
        connection.execute(text("CREATE EXTENSION IF NOT EXISTS btree_gist"))
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    yield engine
    Base.metadata.drop_all(engine)
    engine.dispose()


@pytest.fixture
def db(engine: Engine) -> Iterator[Session]:
    """Une session par test, dans une transaction annulée à la fin."""
    connection = engine.connect()
    transaction = connection.begin()
    session = Session(bind=connection, autoflush=False, join_transaction_mode="create_savepoint")
    yield session
    session.close()
    transaction.rollback()
    connection.close()


@pytest.fixture
def client(db: Session) -> Iterator[TestClient]:
    app.dependency_overrides[get_db] = lambda: db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


# --- Utilisateurs ------------------------------------------------------------

def _creer_utilisateur(db: Session, email: str, nom: str) -> User:
    user = User(email=email, display_name=nom, password_hash="x")
    db.add(user)
    db.flush()
    return user


@pytest.fixture
def alice(db: Session) -> User:
    return _creer_utilisateur(db, "alice@esiee.fr", "Alice")


@pytest.fixture
def bob(db: Session) -> User:
    return _creer_utilisateur(db, "bob@esiee.fr", "Bob")


@pytest.fixture
def carol(db: Session) -> User:
    return _creer_utilisateur(db, "carol@esiee.fr", "Carol")


# --- Clients authentifiés ----------------------------------------------------

def _bearer(user: User) -> dict[str, str]:
    return {"Authorization": f"Bearer {create_access_token(user.id)}"}


@pytest.fixture
def client_alice(client: TestClient, alice: User) -> TestClient:
    return TestClient(app, headers=_bearer(alice))


@pytest.fixture
def client_bob(client: TestClient, bob: User) -> TestClient:
    return TestClient(app, headers=_bearer(bob))


@pytest.fixture
def client_carol(client: TestClient, carol: User) -> TestClient:
    return TestClient(app, headers=_bearer(carol))


# --- Données -----------------------------------------------------------------

@pytest.fixture
def item_velo(db: Session, alice: User) -> Item:
    item = Item(owner_id=alice.id, titre="Vélo de ville", tarif_jour=Decimal("8.50"))
    db.add(item)
    db.flush()
    return item


@pytest.fixture
def reservation_bob(db: Session, item_velo: Item, bob: User) -> Reservation:
    """Bob emprunte le vélo d'Alice."""
    reservation = Reservation(
        item_id=item_velo.id, borrower_id=bob.id,
        date_debut=date(2027, 1, 10), date_fin=date(2027, 1, 12), statut="active",
    )
    db.add(reservation)
    db.flush()
    return reservation


@pytest.fixture
def reservation_terminee(db: Session, item_velo: Item, bob: User) -> Reservation:
    """Bob a emprunté le vélo d'Alice, qui a clôturé le prêt."""
    reservation = Reservation(
        item_id=item_velo.id, borrower_id=bob.id,
        date_debut=date(2026, 1, 10), date_fin=date(2026, 1, 12), statut="terminee",
    )
    db.add(reservation)
    db.flush()
    return reservation


@pytest.fixture
def avis_bob(db: Session, reservation_terminee: Reservation) -> Avis:
    """Bob a laissé un avis sur ce prêt."""
    avis = Avis(reservation=reservation_terminee, note=4, commentaire="Vélo en parfait état")
    db.add(avis)
    db.flush()
    return avis
