from typing import Annotated

from fastapi import APIRouter, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse, Response

from app.api_client import ApiError, api_client
from app.auth import Token
from app.templating import templates

router = APIRouter()


def render_item_detail(
    request: Request,
    item_id: int,
    token: str | None,
    contexte: dict | None = None,
    status_code: int = 200,
) -> HTMLResponse:
    item = api_client.get_item(item_id)
    reputation = api_client.get_reputation(item_id)
    # Les réservations exigent un jeton : sans cookie, on ne les demande pas.
    reservations = api_client.list_reservations(token, item_id) if token else None
    # Sert seulement à choisir les boutons affichés : le backend reste seul juge des droits.
    moi = api_client.get_me(token) if token else None
    return templates.TemplateResponse(
        request,
        "items/detail.html",
        {
            "item": item, "reputation": reputation, "reservations": reservations, "moi": moi,
            **(contexte or {}),
        },
        status_code=status_code,
    )


@router.get("/items", response_class=HTMLResponse)
def list_items_page(
    request: Request, q: str = "", date_debut: str = "", date_fin: str = ""
) -> HTMLResponse:
    # Dates reçues en texte : un champ vide est permis, et le backend valide le reste.
    recherche = {"q": q, "date_debut": date_debut, "date_fin": date_fin}
    items, erreurs, status_code = [], [], 200
    try:
        items = api_client.list_items(recherche)
    except ApiError as exc:
        if exc.status_code != 422:
            raise
        erreurs, status_code = exc.messages(), 422
    return templates.TemplateResponse(
        request,
        "items/list.html",
        {"items": items, "recherche": recherche, "erreurs": erreurs},
        status_code=status_code,
    )


# Avant /items/{item_id} : sinon "new" serait lu comme un item_id
@router.get("/items/new", response_class=HTMLResponse)
def new_item_page(request: Request) -> HTMLResponse:
    saisie = {"titre": "", "description": "", "tarif_jour": "", "disponible": True}
    return templates.TemplateResponse(request, "items/form.html", {"saisie": saisie})


@router.post("/items")
def create_item(
    request: Request,
    token: Token,
    titre: Annotated[str, Form()],
    tarif_jour: Annotated[float, Form()],
    description: Annotated[str, Form()] = "",
    disponible: Annotated[bool, Form()] = False,
) -> Response:
    data = {
        "titre": titre,
        "description": description or None,
        "tarif_jour": tarif_jour,
        "disponible": disponible,
    }
    try:
        item = api_client.create_item(token, data)
    except ApiError as exc:
        if exc.status_code != 422:
            raise  # 401 → connexion ; 503... → page d'erreur
        saisie = {"titre": titre, "description": description,
                  "tarif_jour": tarif_jour, "disponible": disponible}
        return templates.TemplateResponse(
            request, "items/form.html",
            {"saisie": saisie, "erreurs": exc.messages()}, status_code=422,
        )
    return RedirectResponse(f"/items/{item['id']}", status_code=303)


@router.get("/items/{item_id}", response_class=HTMLResponse)
def item_detail_page(request: Request, item_id: int, token: Token) -> HTMLResponse:
    return render_item_detail(request, item_id, token)


# Les pages ci-dessous ne vérifient pas le propriétaire : le backend refuse l'action (403).

@router.get("/items/{item_id}/modifier", response_class=HTMLResponse)
def edit_item_page(request: Request, item_id: int, token: Token) -> HTMLResponse:
    api_client.get_me(token)  # 401 → connexion
    item = api_client.get_item(item_id)
    return templates.TemplateResponse(
        request, "items/form.html",
        {"item_id": item_id, "saisie": {**item, "description": item["description"] or ""}},
    )


@router.post("/items/{item_id}/modifier")
def edit_item(
    request: Request,
    item_id: int,
    token: Token,
    titre: Annotated[str, Form()],
    tarif_jour: Annotated[float, Form()],
    description: Annotated[str, Form()] = "",
    disponible: Annotated[bool, Form()] = False,
) -> Response:
    saisie = {"titre": titre, "description": description,
              "tarif_jour": tarif_jour, "disponible": disponible}
    try:
        api_client.update_item(token, item_id, {**saisie, "description": description or None})
    except ApiError as exc:
        if exc.status_code != 422:
            raise
        return templates.TemplateResponse(
            request, "items/form.html",
            {"item_id": item_id, "saisie": saisie, "erreurs": exc.messages()}, status_code=422,
        )
    return RedirectResponse(f"/items/{item_id}?modification=ok", status_code=303)


@router.get("/items/{item_id}/supprimer", response_class=HTMLResponse)
def delete_item_page(request: Request, item_id: int, token: Token) -> HTMLResponse:
    api_client.get_me(token)  # 401 → connexion
    return templates.TemplateResponse(
        request, "items/supprimer.html", {"item": api_client.get_item(item_id)}
    )


@router.post("/items/{item_id}/supprimer")
def delete_item(request: Request, item_id: int, token: Token) -> Response:
    try:
        api_client.delete_item(token, item_id)
    except ApiError as exc:
        if exc.status_code != 409:
            raise
        return render_item_detail(
            request, item_id, token, {"erreurs": exc.messages()}, status_code=409
        )
    return RedirectResponse("/items?suppression=ok", status_code=303)
