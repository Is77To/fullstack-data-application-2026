from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import BigInteger, CheckConstraint, Date, ForeignKey, Identity, Index, String, text
from sqlalchemy.dialects.postgresql import ExcludeConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base

if TYPE_CHECKING:
    from app.models.avis import Avis
    from app.models.item import Item
    from app.models.user import User


class Reservation(Base):
    __tablename__ = "reservations"
    __table_args__ = (
        CheckConstraint(
            "statut IN ('active', 'annulee', 'terminee')", name="reservations_statut_check"
        ),
        CheckConstraint("date_fin > date_debut", name="reservations_dates_valides"),
        ExcludeConstraint(
            ("item_id", "="),
            (text("daterange(date_debut, date_fin, '[)')"), "&&"),
            name="reservations_actives_sans_chevauchement",
            using="gist",
            where=text("statut = 'active'"),
        ),
        Index("idx_reservations_item_id", "item_id"),
        Index("idx_reservations_borrower_id", "borrower_id"),
    )

    id: Mapped[int] = mapped_column(BigInteger, Identity(always=True), primary_key=True)
    item_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("items.id", ondelete="CASCADE"), nullable=False
    )
    borrower_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("users.id"), nullable=False)
    date_debut: Mapped[date] = mapped_column(Date, nullable=False)
    date_fin: Mapped[date] = mapped_column(Date, nullable=False)
    statut: Mapped[str] = mapped_column(String(10), nullable=False, server_default="active")

    item: Mapped["Item"] = relationship(back_populates="reservations")
    borrower: Mapped["User"] = relationship(back_populates="reservations")
    avis: Mapped["Avis | None"] = relationship(
        back_populates="reservation", cascade="all, delete-orphan"
    )

    @property
    def avis_depose(self) -> bool:
        return self.avis is not None

    @property
    def cout_total(self) -> Decimal | None:
        """Estimé au tarif actuel de l'objet ; le jour de fin n'est pas compté."""
        if self.statut == "annulee":
            return None
        return (self.date_fin - self.date_debut).days * self.item.tarif_jour
