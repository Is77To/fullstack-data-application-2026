class DomainError(Exception):
    """Exception métier de base. Ne connaît pas HTTP."""

    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.message = message


class RessourceIntrouvable(DomainError):
    """La ressource demandée n'existe pas."""


class ConflitMetier(DomainError):
    """L'action viole une règle métier (créneau pris, déjà annulée...)."""


class AccesRefuse(DomainError):
    """L'utilisateur n'a pas le droit de faire cette action (séance 5)."""

class EmailDejaUtilise(DomainError):
    """Un compte existe déjà avec cet email."""