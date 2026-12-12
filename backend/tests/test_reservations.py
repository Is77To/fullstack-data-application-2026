


def creer_reservation(client, item_id=1, date_debut="2026-11-01", date_fin="2026-11-05"):
    return client.post(
        "/reservations",
        json={
            "item_id": item_id,
            "date_debut": date_debut,
            "date_fin": date_fin,
        },
    )


def test_creer_reservation(client):
    response = creer_reservation(client)

    assert response.status_code == 201
    data = response.json()
    assert data["id"] == 1
    assert data["item_id"] == 1
    assert data["date_debut"] == "2026-11-01"
    assert data["date_fin"] == "2026-11-05"
    assert data["statut"] == "active"


def test_creer_reservation_dates_invalides(client):
    response = creer_reservation(
        client,
        date_debut="2026-11-05",
        date_fin="2026-11-01",
    )

    assert response.status_code == 422


def test_creer_reservation_dates_identiques(client):
    response = creer_reservation(
        client,
        date_debut="2026-11-01",
        date_fin="2026-11-01",
    )

    assert response.status_code == 422


def test_lister_reservations(client):
    creer_reservation(client, item_id=1)
    creer_reservation(client, item_id=2)

    response = client.get("/reservations")

    assert response.status_code == 200
    assert len(response.json()) == 2


def test_filtrer_reservations_par_item_id(client):
    creer_reservation(client, item_id=1)
    creer_reservation(client, item_id=2)
    creer_reservation(client, item_id=2)

    response = client.get("/reservations?item_id=2")

    assert response.status_code == 200
    assert len(response.json()) == 2
    assert all(r["item_id"] == 2 for r in response.json())


def test_limite_nombre_reservations(client):
    creer_reservation(client, item_id=1)
    creer_reservation(client, item_id=2)

    response = client.get("/reservations?limit=1")

    assert response.status_code == 200
    assert len(response.json()) == 1


def test_lire_reservation_introuvable(client):
    response = client.get("/reservations/999")

    assert response.status_code == 404


def test_annuler_reservation(client):
    creation = creer_reservation(client)
    reservation_id = creation.json()["id"]

    response = client.patch(
        f"/reservations/{reservation_id}", json={"statut": "annulee"}
    )

    assert response.status_code == 200
    assert response.json()["statut"] == "annulee"


def test_annuler_reservation_introuvable(client):
    response = client.patch("/reservations/999", json={"statut": "annulee"})

    assert response.status_code == 404


def test_annuler_reservation_deux_fois(client):
    creation = creer_reservation(client)
    reservation_id = creation.json()["id"]

    premiere_annulation = client.patch(
        f"/reservations/{reservation_id}", json={"statut": "annulee"}
    )
    seconde_annulation = client.patch(
        f"/reservations/{reservation_id}", json={"statut": "annulee"}
    )

    assert premiere_annulation.status_code == 200
    assert seconde_annulation.status_code == 409

