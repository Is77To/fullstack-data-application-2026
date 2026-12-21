from __future__ import annotations
from datetime import date

from sqlalchemy import exists, select
from sqlalchemy.orm import Session, selectinload

from app.models.item import Item
from app.models.reservation import Reservation
from app.repositories.reservation import pret_en_cours_sur


class ItemRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get(self, item_id: int) -> Item | None:
        return self.db.get(Item, item_id)

    def list(
        self,
        *,
        skip: int = 0,
        limit: int = 20,
        q: str | None = None,
        disponible: bool | None = None,
        creneau: tuple[date, date] | None = None,
    ) -> list[Item]:
        stmt = select(Item).options(selectinload(Item.owner))
        if q:
            stmt = stmt.where(Item.titre.icontains(q, autoescape=True))
        if disponible is not None:
            stmt = stmt.where(Item.disponible == disponible)
        if creneau is not None:
            stmt = stmt.where(Item.disponible, ~Item.reservations.any(pret_en_cours_sur(*creneau)))
        stmt = stmt.order_by(Item.id).offset(skip).limit(limit)
        return list(self.db.scalars(stmt))

    def a_un_pret_en_cours(self, item_id: int) -> bool:
        stmt = select(
            exists().where(Reservation.item_id == item_id, Reservation.statut == "active")
        )
        return bool(self.db.scalar(stmt))

    def add(self, item: Item) -> Item:
        self.db.add(item)
        self.db.flush()
        self.db.refresh(item)
        return item

    def delete(self, item: Item) -> None:
        self.db.delete(item)
        self.db.flush()
