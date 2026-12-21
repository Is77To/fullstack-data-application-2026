from datetime import date
from app.core.exceptions import AccesRefuse, ConflitMetier, RessourceIntrouvable
from app.core.exceptions import ConflitMetier, RessourceIntrouvable
from app.models.reservation import Reservation
from app.repositories.item import ItemRepository
from app.repositories.reservation import ReservationRepository
from app.repositories.user import UserRepository


class ReservationService:
    def __init__(
        self,
        reservations: ReservationRepository,
        items: ItemRepository,
        users: UserRepository,
    ) -> None:
        self.reservations = reservations
        self.items = items
        self.users = users

    def lister(self, *, item_id: int | None = None, skip: int = 0, limit: int = 20) -> list[Reservation]:
        return self.reservations.list(item_id=item_id, skip=skip, limit=limit)

    def lister_emprunts(
        self, borrower_id: int, *, skip: int = 0, limit: int = 20
    ) -> list[Reservation]:
        return self.reservations.list_par_emprunteur(borrower_id, skip=skip, limit=limit)

    def lister_prets(self, owner_id: int, *, skip: int = 0, limit: int = 20) -> list[Reservation]:
        return self.reservations.list_par_preteur(owner_id, skip=skip, limit=limit)

    def obtenir(self, reservation_id: int) -> Reservation:
        reservation = self.reservations.get(reservation_id)
        if reservation is None:
            raise RessourceIntrouvable(f"Réservation {reservation_id} introuvable")
        return reservation

    def creer(self, *, item_id: int, borrower_id: int, debut: date, fin: date) -> Reservation:
        item = self.items.get(item_id)
        if item is None:
            raise RessourceIntrouvable(f"Item {item_id} introuvable")
        if self.users.get(borrower_id) is None:
            raise RessourceIntrouvable(f"Utilisateur {borrower_id} introuvable")
        if not item.disponible:
            raise ConflitMetier("Ce matériel n'est pas disponible")
        if self.reservations.find_chevauchements(item_id, debut, fin):
            raise ConflitMetier("Ce créneau est déjà réservé")

        return self.reservations.add(
            Reservation(
                item_id=item_id,
                borrower_id=borrower_id,
                date_debut=debut,
                date_fin=fin,
                statut="active",
            )
        )

    def annuler(self, reservation_id: int, *, current_user_id: int) -> Reservation:
        reservation = self.obtenir(reservation_id)
        item = self.items.get(reservation.item_id)
        proprietaire_id = item.owner_id if item is not None else None
        if current_user_id not in (reservation.borrower_id, proprietaire_id):
            raise AccesRefuse("Vous ne pouvez annuler que vos réservations ou celles de votre matériel")
        if reservation.statut == "annulee":
            raise ConflitMetier("Cette réservation est déjà annulée")
        if reservation.statut != "active":
            raise ConflitMetier("Seule une réservation active peut être annulée")
        reservation.statut = "annulee"
        return reservation

    def cloturer(self, reservation_id: int, *, current_user_id: int) -> Reservation:
        """Termine un prêt, même avant sa date de fin : un retour anticipé libère le créneau."""
        reservation = self.obtenir(reservation_id)
        item = self.items.get(reservation.item_id)
        if item is None or current_user_id != item.owner_id:
            raise AccesRefuse("Seul le propriétaire du matériel peut clôturer ce prêt")
        if reservation.statut == "annulee":
            raise ConflitMetier("Ce prêt a été annulé, il ne peut pas être clôturé")
        if reservation.statut == "terminee":
            raise ConflitMetier("Ce prêt est déjà terminé")
        reservation.statut = "terminee"
        return reservation

    def changer_statut(self, reservation_id: int, statut: str, *, current_user_id: int) -> Reservation:
        if statut == "terminee":
            return self.cloturer(reservation_id, current_user_id=current_user_id)
        return self.annuler(reservation_id, current_user_id=current_user_id)
