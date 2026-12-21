from decimal import Decimal
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, field_validator
from pydantic_core import PydanticCustomError


class ItemRecherche(BaseModel):
    """Paramètres de la liste des objets, tous facultatifs."""

    skip: int = Field(default=0, ge=0)
    limit: int = Field(default=20, ge=1, le=100)
    q: Annotated[str, StringConstraints(strip_whitespace=True, max_length=120)] | None = None
    disponible: bool | None = None

    @field_validator("q")
    @classmethod
    def refuser_caractere_nul(cls, valeur: str | None) -> str | None:
        if valeur and "\x00" in valeur:  # PostgreSQL ne sait pas le lire
            raise PydanticCustomError("mot_invalide", "Le mot cherché contient un caractère interdit")
        return valeur


class ItemCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    
    titre: str = Field(min_length=3, max_length=120)
    description: str | None = Field(default=None, max_length=1000)
    tarif_jour: Decimal = Field(gt=0, max_digits=10, decimal_places=2)
    disponible: bool = True


class ItemUpdate(BaseModel):
    titre: str | None = Field(default=None, min_length=3, max_length=120)
    description: str | None = Field(default=None, max_length=1000)
    tarif_jour: Decimal | None = Field(default=None, gt=0, max_digits=10, decimal_places=2)
    disponible: bool | None = None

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
