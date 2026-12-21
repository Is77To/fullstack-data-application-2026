from typing import Annotated

from fastapi import APIRouter, Depends, Path, Query

from app.api.deps import CurrentUser, ReservationServiceDep, get_current_user
from app.models.reservation import Reservation
from app.schemas.reservation import (
    EmpruntRead, PretRead, ReservationCreate, ReservationRead, ReservationUpdate,
)

router = APIRouter(
    prefix="/reservations",
    tags=["reservations"],
    dependencies=[Depends(get_current_user)],  # toutes les routes exigent un jeton
)

ReservationId = Annotated[int, Path(ge=1)]


@router.post("", response_model=ReservationRead, status_code=201)
def create_reservation(
    payload: ReservationCreate, current_user: CurrentUser, service: ReservationServiceDep
) -> Reservation:
    return service.creer(
        item_id=payload.item_id,
        borrower_id=current_user.id,
        debut=payload.date_debut,
        fin=payload.date_fin,
    )


@router.get("", response_model=list[ReservationRead])
def list_reservations(
    service: ReservationServiceDep,
    item_id: Annotated[int | None, Query(ge=1)] = None,
    skip: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
) -> list[Reservation]:
    return service.lister(item_id=item_id, skip=skip, limit=limit)


# Avant /{reservation_id} : sinon "mes-emprunts" serait lu comme un reservation_id
@router.get("/mes-emprunts", response_model=list[EmpruntRead])
def list_mes_emprunts(
    current_user: CurrentUser,
    service: ReservationServiceDep,
    skip: Annotated[int, Query(ge=0, le=100_000)] = 0,  # au-delà de 64 bits, PostgreSQL échoue
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
) -> list[Reservation]:
    return service.lister_emprunts(current_user.id, skip=skip, limit=limit)


@router.get("/mes-prets", response_model=list[PretRead])
def list_mes_prets(
    current_user: CurrentUser,
    service: ReservationServiceDep,
    skip: Annotated[int, Query(ge=0, le=100_000)] = 0,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
) -> list[Reservation]:
    return service.lister_prets(current_user.id, skip=skip, limit=limit)


@router.get("/{reservation_id}", response_model=ReservationRead)
def get_reservation(reservation_id: ReservationId, service: ReservationServiceDep) -> Reservation:
    return service.obtenir(reservation_id)


@router.patch("/{reservation_id}", response_model=ReservationRead)
def update_reservation(
    reservation_id: ReservationId,
    payload: ReservationUpdate,
    current_user: CurrentUser,
    service: ReservationServiceDep,
) -> Reservation:
    return service.changer_statut(reservation_id, payload.statut, current_user_id=current_user.id)
