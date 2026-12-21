from typing import Annotated

from fastapi import APIRouter, Path, Query, Response

from app.api.deps import CurrentUser, ItemServiceDep
from app.models.item import Item
from app.schemas.item import ItemCreate, ItemRead, ItemRecherche, ItemUpdate

router = APIRouter(prefix="/items", tags=["items"])

ItemId = Annotated[int, Path(ge=1)]


@router.post("", response_model=ItemRead, status_code=201)
def create_item(payload: ItemCreate, current_user: CurrentUser, service: ItemServiceDep) -> Item:
    return service.creer(owner_id=current_user.id, **payload.model_dump())


@router.get("", response_model=list[ItemRead])
def list_items(
    service: ItemServiceDep, recherche: Annotated[ItemRecherche, Query()]
) -> list[Item]:
    return service.lister(**recherche.model_dump())


@router.get("/{item_id}", response_model=ItemRead)
def get_item(item_id: ItemId, service: ItemServiceDep) -> Item:
    return service.obtenir(item_id)


@router.put("/{item_id}", response_model=ItemRead)
def replace_item(
    item_id: ItemId, payload: ItemCreate, current_user: CurrentUser, service: ItemServiceDep
) -> Item:
    return service.modifier(item_id, payload.model_dump(), current_user_id=current_user.id)


@router.patch("/{item_id}", response_model=ItemRead)
def update_item(
    item_id: ItemId, payload: ItemUpdate, current_user: CurrentUser, service: ItemServiceDep
) -> Item:
    return service.modifier(
        item_id, payload.model_dump(exclude_unset=True), current_user_id=current_user.id
    )


@router.delete("/{item_id}", status_code=204, response_class=Response)
def delete_item(item_id: ItemId, current_user: CurrentUser, service: ItemServiceDep) -> Response:
    service.supprimer(item_id, current_user_id=current_user.id)
    return Response(status_code=204)
