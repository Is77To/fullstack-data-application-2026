from datetime import date
from decimal import Decimal
from typing import Any

from app.core.exceptions import AccesRefuse, ConflitMetier, RessourceIntrouvable
from app.models.item import Item
from app.repositories.item import ItemRepository
from app.repositories.user import UserRepository


class ItemService:
    def __init__(self, items: ItemRepository, users: UserRepository) -> None:
        self.items = items
        self.users = users

    def lister(
        self,
        *,
        skip: int = 0,
        limit: int = 20,
        q: str | None = None,
        disponible: bool | None = None,
        date_debut: date | None = None,
        date_fin: date | None = None,
    ) -> list[Item]:
        """Avec deux dates, ne garde que les objets réservables sur ce créneau."""
        creneau = (date_debut, date_fin) if date_debut and date_fin else None
        return self.items.list(
            skip=skip, limit=limit, q=q, disponible=disponible, creneau=creneau
        )

    def obtenir(self, item_id: int) -> Item:
        item = self.items.get(item_id)
        if item is None:
            raise RessourceIntrouvable(f"Item {item_id} introuvable")
        return item

    def _obtenir_en_tant_que_proprietaire(self, item_id: int, current_user_id: int) -> Item:
        item = self.obtenir(item_id)
        if item.owner_id != current_user_id:
            raise AccesRefuse("Vous n'êtes pas le propriétaire de ce matériel")
        return item

    def creer(
        self,
        *,
        owner_id: int,
        titre: str,
        tarif_jour: Decimal,
        description: str | None = None,
        disponible: bool = True,
    ) -> Item:
        return self.items.add(
            Item(
                owner_id=owner_id,
                titre=titre,
                description=description,
                tarif_jour=tarif_jour,
                disponible=disponible,
            )
        )

    def modifier(self, item_id: int, changements: dict[str, Any], *, current_user_id: int) -> Item:
        item = self._obtenir_en_tant_que_proprietaire(item_id, current_user_id)
        for champ, valeur in changements.items():
            setattr(item, champ, valeur)
        return item

    def supprimer(self, item_id: int, *, current_user_id: int) -> None:
        item = self._obtenir_en_tant_que_proprietaire(item_id, current_user_id)
        if self.items.a_un_pret_en_cours(item_id):
            raise ConflitMetier("Un prêt est en cours : clôturez-le ou annulez-le d'abord")
        self.items.delete(item)
