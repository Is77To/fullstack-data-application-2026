from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import (
    BigInteger, CheckConstraint, DateTime, ForeignKey, Identity, Integer, Text, UniqueConstraint, func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base

if TYPE_CHECKING:
    from app.models.reservation import Reservation


class Avis(Base):
    """Avis de l'emprunteur sur un prêt. L'auteur et le prêteur se déduisent de la réservation."""

    __tablename__ = "avis"
    __table_args__ = (
        # UNIQUE crée déjà un index sur la clé étrangère : pas d'index idx_* en plus.
        UniqueConstraint("reservation_id", name="avis_reservation_id_key"),
        CheckConstraint("note BETWEEN 1 AND 5", name="avis_note_check"),
        CheckConstraint("char_length(commentaire) <= 1000", name="avis_commentaire_longueur_check"),
    )

    id: Mapped[int] = mapped_column(BigInteger, Identity(always=True), primary_key=True)
    reservation_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("reservations.id", ondelete="CASCADE"), nullable=False
    )
    note: Mapped[int] = mapped_column(Integer, nullable=False)
    commentaire: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )

    reservation: Mapped["Reservation"] = relationship(back_populates="avis")
