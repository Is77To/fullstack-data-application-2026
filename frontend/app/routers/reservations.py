from datetime import date
from typing import Annotated

from fastapi import APIRouter, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse, Response

from app.api_client import ApiError, api_client
from app.auth import Token
from app.routers.items import render_item_detail
from app.templating import templates

router = APIRouter()


@router.get("/mes-emprunts", response_class=HTMLResponse)
def mes_emprunts_page(request: Request, token: Token) -> HTMLResponse:
    emprunts = api_client.list_mes_emprunts(token)  # 401 → connexion
    return templates.TemplateResponse(
        request, "reservations/mes_emprunts.html", {"emprunts": emprunts}
    )


@router.get("/mes-prets", response_class=HTMLResponse)
def mes_prets_page(request: Request, token: Token) -> HTMLResponse:
    prets = api_client.list_mes_prets(token)  # 401 → connexion
    return templates.TemplateResponse(request, "reservations/mes_prets.html", {"prets": prets})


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
