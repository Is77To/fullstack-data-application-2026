from app.core.exceptions import EmailDejaUtilise
from app.core.security import hash_password, verify_password
from app.models.user import User
from app.repositories.user import UserRepository

# Condensat factice, calculé une fois au démarrage : sert à égaliser le temps
# de réponse quand l'email n'existe pas (voir authenticate).
_CONDENSAT_FACTICE = hash_password("mot-de-passe-factice-jamais-utilise")


class AuthService:
    def __init__(self, users: UserRepository) -> None:
        self.users = users

    def register(self, *, email: str, password: str, display_name: str) -> User:
        email = email.strip().lower()
        if self.users.get_by_email(email) is not None:
            raise EmailDejaUtilise("Un compte existe déjà avec cet email")
        return self.users.add(
            User(email=email, display_name=display_name, password_hash=hash_password(password))
        )

    def authenticate(self, *, email: str, password: str) -> User | None:
        user = self.users.get_by_email(email.strip().lower())
        if user is None:
            verify_password(password, _CONDENSAT_FACTICE)  # même durée qu'un vrai échec
            return None
        if not verify_password(password, user.password_hash):
            return None
        return user