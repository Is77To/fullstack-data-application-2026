from decimal import Decimal

from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.models.avis import Avis
from app.models.item import Item
from app.models.reservation import Reservation


class AvisRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_by_reservation(self, reservation_id: int) -> Avis | None:
        return self.db.scalars(select(Avis).where(Avis.reservation_id == reservation_id)).first()

    def stats_du_preteur(self, owner_id: int) -> tuple[Decimal | None, int]:
        """Moyenne (une décimale, None sans avis) et nombre d'avis, sur tous les objets du prêteur."""
        stmt = (
            select(func.round(func.avg(Avis.note), 1), func.count(Avis.id))
            .join(Avis.reservation)
            .join(Reservation.item)
            .where(Item.owner_id == owner_id)
        )
        moyenne, nombre = self.db.execute(stmt).one()
        return moyenne, nombre

    def commentaires_du_preteur(self, owner_id: int, *, limit: int = 20) -> list[Avis]:
        """Les avis commentés les plus récents, avec leur auteur."""
        stmt = (
            select(Avis)
            .join(Avis.reservation)
            .join(Reservation.item)
            .where(Item.owner_id == owner_id, Avis.commentaire.is_not(None))
            .order_by(Avis.created_at.desc(), Avis.id.desc())
            .limit(limit)
            .options(selectinload(Avis.reservation).selectinload(Reservation.borrower))
        )
        return list(self.db.scalars(stmt))

    def add(self, avis: Avis) -> Avis:
        self.db.add(avis)
        self.db.flush()
        self.db.refresh(avis)
        return avis
