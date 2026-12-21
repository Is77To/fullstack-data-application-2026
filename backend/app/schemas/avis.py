from datetime import datetime
from typing import Annotated

from pydantic import AliasPath, BaseModel, ConfigDict, Field, StringConstraints, field_validator


class AvisCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    # strict : 4.5, "4" et true sont refusés au lieu d'être convertis
    note: int = Field(strict=True, ge=1, le=5)
    commentaire: Annotated[str, StringConstraints(strip_whitespace=True, max_length=1000)] | None = None

    @field_validator("commentaire")
    @classmethod
    def nettoyer_commentaire(cls, valeur: str | None) -> str | None:
        if valeur and "\x00" in valeur:  # PostgreSQL ne sait pas stocker ce caractère
            raise ValueError("Le commentaire contient un caractère interdit")
        return valeur or None  # vide vaut absent


class AvisRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    reservation_id: int
    note: int
    commentaire: str | None
    created_at: datetime


class AuteurRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    display_name: str
    # jamais d'email ici : la réputation est publique


class CommentaireRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    note: int
    commentaire: str
    created_at: datetime
    # l'auteur d'un avis est l'emprunteur de la réservation
    auteur: AuteurRead = Field(validation_alias=AliasPath("reservation", "borrower"))


class ReputationRead(BaseModel):
    note_moyenne: float | None  # None tant qu'il n'y a aucun avis
    nombre_avis: int
    commentaires: list[CommentaireRead]
