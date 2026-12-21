import os
from datetime import date
from typing import Any

import httpx


CHAMPS = {"q": "Mot du titre", "date_debut": "Date de début", "date_fin": "Date de fin"}


def _en_francais(erreur: dict[str, Any]) -> str:
    """Traduit les erreurs de format de Pydantic que l'utilisateur peut rencontrer."""
    type_erreur = erreur.get("type", "")
    if type_erreur == "string_too_long":
        return f"{erreur['ctx']['max_length']} caractères au maximum"
    if type_erreur.startswith("date_"):
        return "date invalide"
    return erreur.get("msg", "Valeur invalide.")


class ApiError(Exception):
    """Erreur renvoyée par le backend, ou backend injoignable."""

    def __init__(self, status_code: int, detail: Any) -> None:
        super().__init__(f"{status_code}: {detail}")
        self.status_code = status_code
        self.detail = detail

    def messages(self) -> list[str]:
        """Transforme `detail` en liste de messages affichables."""
        if isinstance(self.detail, list):
            resultat = []
            for erreur in self.detail:
                if not isinstance(erreur, dict):
                    resultat.append(str(erreur))
                    continue
                loc = erreur.get("loc") or []
                champ = loc[-1] if len(loc) > 1 else None
                msg = _en_francais(erreur)
                resultat.append(f"{CHAMPS.get(champ, champ)} : {msg}" if champ is not None else msg)
            return resultat
        if self.detail:
            return [str(self.detail)]
        return ["Une erreur est survenue."]


class ApiClient:
    """Porte d'entrée unique du frontend vers l'API du backend."""

    def __init__(self, base_url: str, timeout: float = 10) -> None:
        self._http = httpx.Client(base_url=base_url, timeout=timeout)

    def _send(self, method: str, url: str, *, token: str | None = None, **kwargs: Any) -> Any:
        headers = {"Authorization": f"Bearer {token}"} if token else {}
        try:
            response = self._http.request(method, url, headers=headers, **kwargs)
        except httpx.RequestError as exc:
            raise ApiError(503, "Le service est momentanément indisponible.") from exc
        if response.is_error:
            try:
                detail = response.json().get("detail")
            except ValueError:
                detail = response.text
            raise ApiError(response.status_code, detail)
        return response.json() if response.content else None

    # --- Authentification ----------------------------------------------------

    def login(self, email: str, password: str) -> dict[str, Any]:
        # formulaire OAuth2 : data= (encodé comme un formulaire), pas json=
        return self._send("POST", "/auth/login", data={"username": email, "password": password})

    def register(self, email: str, password: str, display_name: str) -> dict[str, Any]:
        return self._send(
            "POST",
            "/auth/register",
            json={"email": email, "password": password, "display_name": display_name},
        )

    def get_me(self, token: str) -> dict[str, Any]:
        return self._send("GET", "/auth/me", token=token)

    # --- Items ---------------------------------------------------------------

    def list_items(self, criteres: dict[str, str] | None = None) -> list[dict[str, Any]]:
        # Un champ laissé vide n'est pas un critère. 100 est le maximum accepté par l'API.
        remplis = {nom: valeur for nom, valeur in (criteres or {}).items() if valeur}
        return self._send("GET", "/items", params={**remplis, "limit": 100})

    def get_item(self, item_id: int) -> dict[str, Any]:
        return self._send("GET", f"/items/{item_id}")

    def create_item(self, token: str | None, data: dict[str, Any]) -> dict[str, Any]:
        return self._send("POST", "/items", token=token, json=data)

    def update_item(self, token: str | None, item_id: int, data: dict[str, Any]) -> dict[str, Any]:
        return self._send("PUT", f"/items/{item_id}", token=token, json=data)

    def delete_item(self, token: str | None, item_id: int) -> None:
        self._send("DELETE", f"/items/{item_id}", token=token)

    # --- Réservations --------------------------------------------------------

    def list_reservations(self, token: str | None, item_id: int) -> list[dict[str, Any]]:
        # L'API renvoie les plus anciennes d'abord : avec sa limite par défaut (20), les nouveaux
        # prêts d'un objet très emprunté n'apparaîtraient pas. 100 est le maximum accepté.
        return self._send(
            "GET", "/reservations", token=token, params={"item_id": item_id, "limit": 100}
        )

    def list_mes_emprunts(self, token: str | None) -> list[dict[str, Any]]:
        # Les plus récents d'abord. 100 est le maximum accepté par l'API.
        return self._send("GET", "/reservations/mes-emprunts", token=token, params={"limit": 100})

    def list_mes_prets(self, token: str | None) -> list[dict[str, Any]]:
        return self._send("GET", "/reservations/mes-prets", token=token, params={"limit": 100})

    def create_reservation(
        self, token: str | None, item_id: int, date_debut: date, date_fin: date
    ) -> dict[str, Any]:
        return self._send(
            "POST",
            "/reservations",
            token=token,
            json={
                "item_id": item_id,
                "date_debut": date_debut.isoformat(),
                "date_fin": date_fin.isoformat(),
            },
        )

    def update_reservation_statut(
        self, token: str | None, reservation_id: int, statut: str
    ) -> dict[str, Any]:
        return self._send(
            "PATCH", f"/reservations/{reservation_id}", token=token, json={"statut": statut}
        )

    # --- Avis ----------------------------------------------------------------

    def get_reputation(self, item_id: int) -> dict[str, Any]:
        return self._send("GET", f"/items/{item_id}/reputation")

    def create_avis(
        self, token: str | None, reservation_id: int, note: int | str | None, commentaire: str
    ) -> dict[str, Any]:
        data: dict[str, Any] = {"commentaire": commentaire}
        if note is not None:
            data["note"] = note
        return self._send("POST", f"/reservations/{reservation_id}/avis", token=token, json=data)


api_client = ApiClient(base_url=os.environ["API_BASE_URL"])
