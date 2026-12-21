from __future__ import annotations
from datetime import date

from sqlalchemy import ColumnElement, and_, select
from sqlalchemy.orm import Session, selectinload

from app.models.reservation import Reservation


def pret_en_cours_sur(debut: date, fin: date) -> ColumnElement[bool]:
    """Règle unique de chevauchement : elle sert à réserver et à chercher un objet libre."""
    return and_(
        Reservation.statut == "active",
        Reservation.date_debut < fin,
        Reservation.date_fin > debut,
    )


class ReservationRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get(self, reservation_id: int) -> Reservation | None:
        return self.db.get(Reservation, reservation_id)

    def list(self, *, item_id: int | None = None, skip: int = 0, limit: int = 20) -> list[Reservation]:
        stmt = select(Reservation).options(selectinload(Reservation.avis))  # lu par avis_depose
        if item_id is not None:
            stmt = stmt.where(Reservation.item_id == item_id)
        stmt = stmt.order_by(Reservation.id).offset(skip).limit(limit)
        return list(self.db.scalars(stmt))

    def find_chevauchements(self, item_id: int, debut: date, fin: date) -> list[Reservation]:
        stmt = select(Reservation).where(
            Reservation.item_id == item_id, pret_en_cours_sur(debut, fin)
        )
        return list(self.db.scalars(stmt))

    def add(self, reservation: Reservation) -> Reservation:
        self.db.add(reservation)
        self.db.flush()
        self.db.refresh(reservation)
        return reservation
