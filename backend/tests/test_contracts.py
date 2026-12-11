import ast
from pathlib import Path

from fastapi.routing import APIRoute

from app.main import app
from app.schemas.reservation import ReservationRead


ROOT = Path(__file__).resolve().parents[1]


def test_response_model_des_quatre_routes_reservations():
    routes_attendues = {
        ("POST", "/reservations"): ReservationRead,
        ("GET", "/reservations"): list[ReservationRead],
        ("GET", "/reservations/{reservation_id}"): ReservationRead,
        (
            "POST",
            "/reservations/{reservation_id}/annuler",
        ): ReservationRead,
    }

    routes_api = [
        route for route in app.routes
        if isinstance(route, APIRoute)
    ]

    for (methode, chemin), modele_attendu in routes_attendues.items():
        route = next(
            (
                r for r in routes_api
                if methode in r.methods and r.path == chemin
            ),
            None,
        )

        assert route is not None, f"Route absente : {methode} {chemin}"
        assert route.response_model == modele_attendu, (
            f"response_model incorrect pour {methode} {chemin}"
        )


def test_router_reservations_nimporte_pas_le_router_items():
    fichier = ROOT / "app" / "routers" / "reservations.py"
    arbre = ast.parse(fichier.read_text(encoding="utf-8"))

    for noeud in ast.walk(arbre):
        if isinstance(noeud, ast.ImportFrom):
            assert not (
                noeud.module == "app.routers"
                and any(alias.name == "items" for alias in noeud.names)
            )

        if isinstance(noeud, ast.Import):
            assert not any(
                alias.name == "app.routers.items"
                for alias in noeud.names
            )


def test_aucune_fonction_async_sans_await_dans_app():
    dossier_app = ROOT / "app"

    for fichier in dossier_app.rglob("*.py"):
        arbre = ast.parse(fichier.read_text(encoding="utf-8"))

        for noeud in ast.walk(arbre):
            if isinstance(noeud, ast.AsyncFunctionDef):
                contient_await = any(
                    isinstance(enfant, ast.Await)
                    for enfant in ast.walk(noeud)
                )
                assert contient_await, (
                    f"Fonction async sans await : "
                    f"{fichier.name}:{noeud.name}"
                )


def test_dependances_de_test_presentes():
    requirements = ROOT / "requirements.txt"
    lignes = requirements.read_text(encoding="utf-8").splitlines()

    dependances = {
        ligne.split("#", 1)[0].strip().lower().split("==")[0]
        for ligne in lignes
        if ligne.split("#", 1)[0].strip()
    }

    assert "pytest" in dependances
    assert "httpx" in dependances


def test_route_litterale_avant_route_parametree():
    routes = [
        route
        for route in app.routes
        if isinstance(route, APIRoute)
        and "GET" in route.methods
    ]

    index_liste = next(
        i for i, route in enumerate(routes)
        if route.path == "/reservations"
    )
    index_detail = next(
        i for i, route in enumerate(routes)
        if route.path == "/reservations/{reservation_id}"
    )

    assert index_liste < index_detail