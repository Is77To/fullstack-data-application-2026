from datetime import date
from decimal import Decimal
from typing import Annotated, Any

from pydantic import AfterValidator, BaseModel, ConfigDict, Field, StringConstraints, field_validator, model_validator
from pydantic_core import PydanticCustomError


def _sans_caractere_nul(valeur: str) -> str:
    if "\x00" in valeur:  # PostgreSQL ne sait pas stocker ce caractère
        raise PydanticCustomError("caractere_interdit", "Ce texte contient un caractère interdit")
    return valeur


Titre = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=3, max_length=120),
    AfterValidator(_sans_caractere_nul),
]
Description = Annotated[str, Field(max_length=1000), AfterValidator(_sans_caractere_nul)]


class ItemRecherche(BaseModel):
    """Paramètres de la liste des objets, tous facultatifs."""

    skip: int = Field(default=0, ge=0, le=100_000)  # au-delà de 64 bits, PostgreSQL échoue
    limit: int = Field(default=20, ge=1, le=100)
    q: Annotated[str, StringConstraints(strip_whitespace=True, max_length=120)] | None = None
    disponible: bool | None = None
    date_debut: date | None = None
    date_fin: date | None = None

    @field_validator("q")
    @classmethod
    def refuser_caractere_nul(cls, valeur: str | None) -> str | None:
        if valeur and "\x00" in valeur:  # PostgreSQL ne sait pas le lire
            raise PydanticCustomError("mot_invalide", "Le mot cherché contient un caractère interdit")
        return valeur

    @model_validator(mode="after")
    def verifier_creneau(self) -> "ItemRecherche":
        if (self.date_debut is None) != (self.date_fin is None):
            raise PydanticCustomError(
                "creneau_incomplet", "Donnez une date de début et une date de fin"
            )
        if self.date_debut and self.date_fin and self.date_fin <= self.date_debut:
            raise PydanticCustomError(
                "creneau_invalide", "La date de fin doit être après la date de début"
            )
        return self


class ItemCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    titre: Titre
    description: Description | None = None
    tarif_jour: Decimal = Field(gt=0, max_digits=10, decimal_places=2)
    disponible: bool = True


class ItemUpdate(BaseModel):
    titre: Titre | None = None
    description: Description | None = None
    tarif_jour: Decimal | None = Field(default=None, gt=0, max_digits=10, decimal_places=2)
    disponible: bool | None = None

    @field_validator("titre", "tarif_jour", "disponible")
    @classmethod
    def refuser_null(cls, valeur: Any) -> Any:
        # Un champ absent reste inchangé ; un champ envoyé à null ne peut pas être enregistré.
        if valeur is None:
            raise PydanticCustomError("champ_obligatoire", "Ce champ ne peut pas être vide")
        return valeur


class OwnerRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    display_name: str

class ItemRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    owner_id: int
    owner : OwnerRead
    titre: str
    description: str | None
    tarif_jour: float
    disponible: bool
