import pytest
from sqlalchemy.orm import Session

from app.core.exceptions import AccesRefuse
from app.models import Item, User
from app.repositories.item import ItemRepository
from app.repositories.user import UserRepository
from app.services.item import ItemService


@pytest.fixture
def item_service(db: Session) -> ItemService:
    return ItemService(ItemRepository(db), UserRepository(db))


def test_supprimer_l_item_d_un_autre_leve_acces_refuse(
    item_service: ItemService, item_velo: Item, bob: User
) -> None:
    with pytest.raises(AccesRefuse):
        item_service.supprimer(item_velo.id, current_user_id=bob.id)


def test_le_proprietaire_peut_supprimer_son_item(
    item_service: ItemService, item_velo: Item, alice: User, db: Session
) -> None:
    item_service.supprimer(item_velo.id, current_user_id=alice.id)

    assert db.get(Item, item_velo.id) is None