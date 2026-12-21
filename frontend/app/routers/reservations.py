from datetime import date
from typing import Annotated

from fastapi import APIRouter, Form, Request
from fastapi.responses import RedirectResponse, Response

from datetime import date
from typing import Annotated

from fastapi import APIRouter, Form, Request
from fastapi.responses import RedirectResponse, Response

from app.api_client import ApiError, api_client
from app.auth import Token
from app.routers.items import render_item_detail

router = APIRouter()


@router.post("/items/{item_id}/reservations")
def reserver(
    request: Request,
    item_id: int,
    token: Token,
    date_debut: Annotated[date, Form()],
    date_fin: Annotated[date, Form()],
) -> Response:
    try:
        api_client.create_reservation(token, item_id, date_debut, date_fin)
    except ApiError as exc:
        if exc.status_code not in (409, 422):
            raise  # 401 → connexion ; 404, 503... → page d'erreur
        return render_item_detail(
            request,
            item_id,
            token,
            {"erreurs": exc.messages(), "saisie": {"date_debut": date_debut, "date_fin": date_fin}},
            status_code=exc.status_code,
        )
    return RedirectResponse(f"/items/{item_id}?reservation=ok", status_code=303)


@router.post("/reservations/{reservation_id}")
def changer_statut(
    request: Request,
    reservation_id: int,
    token: Token,
    statut: Annotated[str, Form()],
    item_id: Annotated[int, Form()],
) -> Response:
    try:
        api_client.update_reservation_statut(token, reservation_id, statut)
    except ApiError as exc:
        if exc.status_code != 409:
            raise  # 401 → connexion ; 403 → « pas le droit »
        return render_item_detail(
            request, item_id, token, {"erreurs": exc.messages()}, status_code=409
        )
    succes = "cloture" if statut == "terminee" else "annulation"
    return RedirectResponse(f"/items/{item_id}?{succes}=ok", status_code=303)