from datetime import date
from typing import Annotated

from fastapi import APIRouter, Form, Request
from fastapi.responses import RedirectResponse, Response

from app.api_client import ApiError, api_client
from app.routers.items import render_item_detail

router = APIRouter()
DEMO_BORROWER_ID = 1  # TODO séance 5 : l'emprunteur sera l'utilisateur connecté


@router.post("/items/{item_id}/reservations")
def reserver(
    request: Request,
    item_id: int,
    date_debut: Annotated[date, Form()],
    date_fin: Annotated[date, Form()],
) -> Response:
    try:
        api_client.create_reservation(item_id, DEMO_BORROWER_ID, date_debut, date_fin)
    except ApiError as exc:
        if exc.status_code not in (409, 422):
            raise  # 404, 503... : le gestionnaire global s'en charge
        return render_item_detail(
            request,
            item_id,
            {
                "erreurs": exc.messages(),
                "saisie": {"date_debut": date_debut, "date_fin": date_fin},
            },
            status_code=exc.status_code,
        )
    return RedirectResponse(f"/items/{item_id}?reservation=ok", status_code=303)


@router.post("/reservations/{reservation_id}")
def changer_statut(
    request: Request,
    reservation_id: int,
    statut: Annotated[str, Form()],
    item_id: Annotated[int, Form()],
) -> Response:
    try:
        api_client.update_reservation_statut(reservation_id, statut)
    except ApiError as exc:
        if exc.status_code != 409:
            raise
        return render_item_detail(
            request,
            item_id,
            {"erreurs": ["Cette réservation est déjà annulée."]},
            status_code=409,
        )
    return RedirectResponse(f"/items/{item_id}?annulation=ok", status_code=303)