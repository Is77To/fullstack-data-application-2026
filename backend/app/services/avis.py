from decimal import Decimal
from typing import TypedDict

from app.core.exceptions import AccesRefuse, ConflitMetier, RessourceIntrouvable
from app.models.avis import Avis
from app.repositories.avis import AvisRepository
from app.repositories.item import ItemRepository
from app.repositories.reservation import ReservationRepository


class Reputation(TypedDict):
    note_moyenne: Decimal | None
    nombre_avis: int
    commentaires: list[Avis]


class AvisService:
    def __init__(
        self, avis: AvisRepository, reservations: ReservationRepository, items: ItemRepository
    ) -> None:
        self.avis = avis
        self.reservations = reservations
        self.items = items

    def creer(self, *, reservation_id: int, auteur_id: int, note: int, commentaire: str | None) -> Avis:
        reservation = self.reservations.get(reservation_id)
        if reservation is None:
            raise RessourceIntrouvable(f"Réservation {reservation_id} introuvable")
        if auteur_id != reservation.borrower_id:
            raise AccesRefuse("Seul l'emprunteur peut laisser un avis sur ce prêt")
        # On peut réserver son propre matériel puis clôturer : sans ce contrôle, on se noterait soi-même.
        if auteur_id == reservation.item.owner_id:
            raise AccesRefuse("Vous ne pouvez pas laisser un avis sur votre propre matériel")
        if reservation.statut == "annulee":
            raise ConflitMetier("Ce prêt a été annulé, il ne peut pas recevoir d'avis")
        if reservation.statut != "terminee":
            raise ConflitMetier("Ce prêt n'est pas terminé : le prêteur doit d'abord le clôturer")
        if self.avis.get_by_reservation(reservation_id) is not None:
            raise ConflitMetier("Vous avez déjà laissé un avis sur ce prêt")

        return self.avis.add(Avis(reservation=reservation, note=note, commentaire=commentaire))

    def reputation_pour_item(self, item_id: int) -> Reputation:
        """Réputation du prêteur de cet objet, calculée sur tous ses objets."""
        item = self.items.get(item_id)
        if item is None:
            raise RessourceIntrouvable(f"Item {item_id} introuvable")
        note_moyenne, nombre_avis = self.avis.stats_du_preteur(item.owner_id)
        return {
            "note_moyenne": note_moyenne,
            "nombre_avis": nombre_avis,
            "commentaires": self.avis.commentaires_du_preteur(item.owner_id),
        }
