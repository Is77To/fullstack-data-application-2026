from typing import Annotated

from fastapi import APIRouter, Form, Request
from fastapi.responses import RedirectResponse, Response

from app.api_client import ApiError, api_client
from app.auth import Token
from app.routers.items import render_item_detail

router = APIRouter()


def _note_pour_api(note: str | None) -> int | str | None:
    """Un formulaire n'envoie que du texte, l'API attend un entier. Sinon, c'est elle qui refuse."""
    try:
        return int(note) if note else None
    except ValueError:
        return note


@router.post("/reservations/{reservation_id}/avis")
def laisser_avis(
    request: Request,
    reservation_id: int,
    token: Token,
    item_id: Annotated[int, Form()],
    note: Annotated[str | None, Form()] = None,
    commentaire: Annotated[str, Form()] = "",
) -> Response:
    # Le navigateur envoie \r\n : chaque retour à la ligne compterait pour deux caractères
    commentaire = commentaire.replace("\r\n", "\n")
    try:
        api_client.create_avis(token, reservation_id, _note_pour_api(note), commentaire)
    except ApiError as exc:
        if exc.status_code not in (409, 422):
            raise  # 401 → connexion ; 403, 404... → page d'erreur
        saisie_avis = {"reservation_id": reservation_id, "note": note, "commentaire": commentaire}
        return render_item_detail(
            request,
            item_id,
            token,
            {"erreurs": exc.messages(), "saisie_avis": saisie_avis},
            status_code=exc.status_code,
        )
    return RedirectResponse(f"/items/{item_id}?avis=ok", status_code=303)
