from datetime import datetime, timedelta, timezone

import jwt
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.security import hash_password, verify_password
from app.models import User


@pytest.fixture
def compte_alice(db: Session) -> User:
    """Alice avec un vrai condensat, pour tester le login."""
    user = User(email="alice@esiee.fr", display_name="Alice",
                password_hash=hash_password("motdepasse-alice"))
    db.add(user)
    db.flush()
    return user


def test_login_reussi_renvoie_un_jeton(client: TestClient, compte_alice: User) -> None:
    response = client.post("/auth/login", data={"username": "alice@esiee.fr", "password": "motdepasse-alice"})

    assert response.status_code == 200
    assert response.json()["token_type"] == "bearer"
    assert response.json()["access_token"]


@pytest.mark.parametrize(
    ("email", "password"),
    [
        ("alice@esiee.fr", "mauvais-mot-de-passe"),    # mauvais mot de passe
        ("inconnu@esiee.fr", "motdepasse-alice"),      # email inexistant
    ],
)
def test_echec_de_login_meme_reponse(client: TestClient, compte_alice: User, email: str, password: str) -> None:
    response = client.post("/auth/login", data={"username": email, "password": password})

    assert response.status_code == 401
    assert response.headers["WWW-Authenticate"] == "Bearer"
    assert response.json() == {"detail": "Email ou mot de passe incorrect"}


# --- GET /auth/me : authentifié ----------------------------------------------

def test_me_anonyme_401(client: TestClient) -> None:
    response = client.get("/auth/me")

    assert response.status_code == 401
    assert response.headers["WWW-Authenticate"] == "Bearer"


def test_me_renvoie_alice(client_alice: TestClient, alice: User) -> None:
    response = client_alice.get("/auth/me")

    assert response.status_code == 200
    assert response.json() == {"id": alice.id, "email": "alice@esiee.fr", "display_name": "Alice"}


def test_me_renvoie_bob_et_pas_alice(client_bob: TestClient, bob: User) -> None:
    response = client_bob.get("/auth/me")

    assert response.status_code == 200
    assert response.json()["id"] == bob.id


def test_jeton_bidon_401(client: TestClient) -> None:
    response = client.get("/auth/me", headers={"Authorization": "Bearer nimportequoi"})

    assert response.status_code == 401


# --- Jetons invalides --------------------------------------------------------

def _jeton(user_id: int, *, secret: str = settings.jwt_secret, expire_dans: int = 3600) -> str:
    """Fabrique un jeton dont on choisit la signature et l'expiration (en secondes)."""
    maintenant = datetime.now(timezone.utc)
    payload = {
        "sub": str(user_id),
        "iat": maintenant - timedelta(hours=2),
        "exp": maintenant + timedelta(seconds=expire_dans),
    }
    return jwt.encode(payload, secret, algorithm="HS256")


def _me(client: TestClient, jeton: str) -> int:
    return client.get("/auth/me", headers={"Authorization": f"Bearer {jeton}"}).status_code


def test_jeton_valide_fabrique_a_la_main_200(client: TestClient, alice: User) -> None:
    # Témoin : prouve que les 401 ci-dessous viennent du défaut testé, pas de _jeton()
    assert _me(client, _jeton(alice.id)) == 200


def test_jeton_expire_401(client: TestClient, alice: User) -> None:
    assert _me(client, _jeton(alice.id, expire_dans=-60)) == 401


def test_jeton_signe_avec_un_autre_secret_401(client: TestClient, alice: User) -> None:
    assert _me(client, _jeton(alice.id, secret="un-autre-secret-de-plus-de-32-octets")) == 401


def test_jeton_d_un_utilisateur_supprime_401(client: TestClient, db: Session, alice: User) -> None:
    jeton = _jeton(alice.id)
    db.delete(alice)
    db.flush()

    assert _me(client, jeton) == 401


# --- POST /auth/register : public --------------------------------------------

INSCRIPTION = {"email": "dina@esiee.fr", "password": "motdepasse-dina", "display_name": "Dina"}


def test_inscription_201_sans_exposer_le_mot_de_passe(client: TestClient) -> None:
    response = client.post("/auth/register", json=INSCRIPTION)

    assert response.status_code == 201
    corps = response.json()
    assert set(corps) == {"id", "email", "display_name"}
    assert corps["email"] == "dina@esiee.fr"
    assert corps["display_name"] == "Dina"


def test_inscription_stocke_un_condensat(client: TestClient, db: Session) -> None:
    client.post("/auth/register", json=INSCRIPTION)

    user = db.scalars(select(User).where(User.email == "dina@esiee.fr")).one()
    assert INSCRIPTION["password"] not in user.password_hash
    assert verify_password(INSCRIPTION["password"], user.password_hash)


def test_inscription_puis_login_puis_me(client: TestClient) -> None:
    # L'email est normalisé à l'inscription et à la connexion : la casse ne compte pas
    cree = client.post("/auth/register", json={**INSCRIPTION, "email": "Dina@ESIEE.fr"})
    login = client.post("/auth/login", data={"username": " DINA@esiee.fr ", "password": INSCRIPTION["password"]})

    assert cree.json()["email"] == "dina@esiee.fr"
    assert login.status_code == 200
    assert login.json()["expires_in"] == settings.jwt_expire_minutes * 60
    me = client.get("/auth/me", headers={"Authorization": f"Bearer {login.json()['access_token']}"})
    assert me.json() == cree.json()


@pytest.mark.parametrize("email", ["alice@esiee.fr", "ALICE@esiee.fr"])
def test_inscription_email_deja_utilise_409(client: TestClient, alice: User, email: str) -> None:
    response = client.post("/auth/register", json={**INSCRIPTION, "email": email})

    assert response.status_code == 409
    assert response.json() == {"detail": "Un compte existe déjà avec cet email"}


@pytest.mark.parametrize("longueur", [12, 128])
def test_inscription_mot_de_passe_aux_bornes_201(client: TestClient, longueur: int) -> None:
    response = client.post("/auth/register", json={**INSCRIPTION, "password": "a" * longueur})

    assert response.status_code == 201


@pytest.mark.parametrize(
    ("champ", "valeur"),
    [
        ("password", "a" * 11),         # trop court
        ("password", "a" * 129),        # trop long
        ("email", "pas-un-email"),
        ("display_name", "D"),          # trop court
        ("id", 1),                      # champ non prévu : extra="forbid"
    ],
)
def test_inscription_invalide_422(client: TestClient, champ: str, valeur: str | int) -> None:
    response = client.post("/auth/register", json={**INSCRIPTION, champ: valeur})

    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["body", champ]
