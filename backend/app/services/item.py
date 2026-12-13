from decimal import Decimal
from typing import Any

from app.core.exceptions import RessourceIntrouvable
from app.models.item import Item
from app.repositories.item import ItemRepository
from app.repositories.user import UserRepository


class ItemService:
    def __init__(self, items: ItemRepository, users: UserRepository) -> None:
        self.items = items
        self.users = users

    def _verifier_proprietaire(self, owner_id: int) -> None:
        if self.users.get(owner_id) is None:
            raise RessourceIntrouvable(f"Utilisateur {owner_id} introuvable")

    def lister(
        self, *, skip: int = 0, limit: int = 20, q: str | None = None, disponible: bool | None = None
    ) -> list[Item]:
        return self.items.list(skip=skip, limit=limit, q=q, disponible=disponible)

    def obtenir(self, item_id: int) -> Item:
        item = self.items.get(item_id)
        if item is None:
            raise RessourceIntrouvable(f"Item {item_id} introuvable")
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
        self._verifier_proprietaire(owner_id)
        return self.items.add(
            Item(
                owner_id=owner_id,
                titre=titre,
                description=description,
                tarif_jour=tarif_jour,
                disponible=disponible,
            )
        )

    def modifier(self, item_id: int, changements: dict[str, Any]) -> Item:
        item = self.obtenir(item_id)
        if "owner_id" in changements:
            self._verifier_proprietaire(changements["owner_id"])
        for champ, valeur in changements.items():
            setattr(item, champ, valeur)
        return item

    def supprimer(self, item_id: int) -> None:
        self.items.delete(self.obtenir(item_id))