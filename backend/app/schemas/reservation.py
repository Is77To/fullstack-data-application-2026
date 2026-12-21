from datetime import date
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.schemas.item import OwnerRead


class ReservationCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    item_id: int = Field(ge=1)
    date_debut: date
    date_fin: date

    @model_validator(mode="after")
    def verifier_dates(self) -> "ReservationCreate":
        if self.date_fin <= self.date_debut:
            raise ValueError("date_fin doit être postérieure à date_debut")
        return self


class ReservationUpdate(BaseModel):
    statut: Literal["annulee", "terminee"]


class ReservationRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    item_id: int
    borrower_id: int
    date_debut: date
    date_fin: date
    statut: str
    avis_depose: bool


class ItemPreteRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    titre: str


class EmprunteurRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    display_name: str


class PretRead(ReservationRead):
    item: ItemPreteRead
    borrower: EmprunteurRead


class ItemEmprunteRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    titre: str
    owner: OwnerRead


class EmpruntRead(ReservationRead):
    item: ItemEmprunteRead
    cout_total: float | None  # None si le prêt est annulé
