from typing import Annotated

from fastapi import APIRouter, Path

from app.api.deps import AvisServiceDep, CurrentUser
from app.models.avis import Avis
from app.schemas.avis import AvisCreate, AvisRead, ReputationRead
from app.services.avis import Reputation

router = APIRouter(tags=["avis"])


@router.post("/reservations/{reservation_id}/avis", response_model=AvisRead, status_code=201)
def create_avis(
    reservation_id: Annotated[int, Path(ge=1)],
    payload: AvisCreate,
    current_user: CurrentUser,
    service: AvisServiceDep,
) -> Avis:
    return service.creer(
        reservation_id=reservation_id,
        auteur_id=current_user.id,
        note=payload.note,
        commentaire=payload.commentaire,
    )


@router.get("/items/{item_id}/reputation", response_model=ReputationRead)
def get_reputation(item_id: Annotated[int, Path(ge=1)], service: AvisServiceDep) -> Reputation:
    return service.reputation_pour_item(item_id)
