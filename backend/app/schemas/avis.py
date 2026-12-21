from datetime import datetime
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, field_validator


class AvisCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    # strict : 4.5, "4" et true sont refusés au lieu d'être convertis
    note: int = Field(strict=True, ge=1, le=5)
    commentaire: Annotated[str, StringConstraints(strip_whitespace=True, max_length=1000)] | None = None

    @field_validator("commentaire")
    @classmethod
    def vide_vaut_absent(cls, valeur: str | None) -> str | None:
        return valeur or None


class AvisRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    reservation_id: int
    note: int
    commentaire: str | None
    created_at: datetime
