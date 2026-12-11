def test_creer_item(client):
    response = client.post(
        "/items",
        json={
            "titre": "Vélo de test",
            "description": "Un vélo pour les tests",
            "tarif_jour": 15.0,
            "disponible": True,
        },
    )

    assert response.status_code == 201

    data = response.json()
    assert data["id"] == 1
    assert data["titre"] == "Vélo de test"
    assert data["tarif_jour"] == 15.0


def test_item_introuvable(client):
    response = client.get("/items/999")

    assert response.status_code == 404

def test_lire_item_cree(client, item_cree):
    response = client.get(f"/items/{item_cree['id']}")

    assert response.status_code == 200
    assert response.json()["titre"] == "Vélo de test"


def test_lister_items(client, item_cree):
    response = client.get("/items")

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["id"] == item_cree["id"]


def test_modifier_item_partiellement(client, item_cree):
    response = client.patch(
        f"/items/{item_cree['id']}",
        json={"titre": "Vélo modifié"},
    )

    assert response.status_code == 200
    assert response.json()["titre"] == "Vélo modifié"
    assert response.json()["tarif_jour"] == 15.0


def test_remplacer_item(client, item_cree):
    response = client.put(
        f"/items/{item_cree['id']}",
        json={
            "titre": "Trottinette",
            "description": "Une trottinette de test",
            "tarif_jour": 10.0,
            "disponible": False,
        },
    )

    assert response.status_code == 200
    assert response.json()["titre"] == "Trottinette"
    assert response.json()["disponible"] is False


def test_supprimer_item(client, item_cree):
    item_id = item_cree["id"]

    response = client.delete(f"/items/{item_id}")

    assert response.status_code == 204
    assert client.get(f"/items/{item_id}").status_code == 404


def test_creer_item_titre_trop_court(client):
    response = client.post(
        "/items",
        json={
            "titre": "ab",
            "description": "Description valide",
            "tarif_jour": 15.0,
            "disponible": True,
        },
    )

    assert response.status_code == 422


def test_creer_item_tarif_invalide(client):
    response = client.post(
        "/items",
        json={
            "titre": "Velo valide",
            "description": "Description valide",
            "tarif_jour": 0,
            "disponible": True,
        },
    )

    assert response.status_code == 422


def test_creer_item_champ_inconnu(client):
    response = client.post(
        "/items",
        json={
            "titre": "Velo valide",
            "description": "Description valide",
            "tarif_jour": 15.0,
            "disponible": True,
            "couleur": "rouge",
        },
    )

    assert response.status_code == 422


def test_lister_items_filtre_par_titre(client):
    client.post(
        "/items",
        json={"titre": "Velo rouge", "tarif_jour": 15.0},
    )
    client.post(
        "/items",
        json={"titre": "Casque bleu", "tarif_jour": 5.0},
    )

    response = client.get("/items?q=velo")

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["titre"] == "Velo rouge"


def test_lister_items_filtre_disponibilite(client):
    client.post(
        "/items",
        json={
            "titre": "Velo disponible",
            "tarif_jour": 15.0,
            "disponible": True,
        },
    )
    client.post(
        "/items",
        json={
            "titre": "Velo indisponible",
            "tarif_jour": 15.0,
            "disponible": False,
        },
    )

    response = client.get("/items?disponible=false")

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["titre"] == "Velo indisponible"


def test_lister_items_limit_invalide(client):
    response = client.get("/items?limit=500")

    assert response.status_code == 422


def test_modifier_item_introuvable(client):
    response = client.patch(
        "/items/999",
        json={"titre": "Velo modifie"},
    )

    assert response.status_code == 404


def test_remplacer_item_introuvable(client):
    response = client.put(
        "/items/999",
        json={
            "titre": "Velo",
            "description": "Description",
            "tarif_jour": 10.0,
            "disponible": True,
        },
    )

    assert response.status_code == 404


def test_supprimer_item_introuvable(client):
    response = client.delete("/items/999")

    assert response.status_code == 404

def test_lister_items_skip_negatif(client):
    response = client.get("/items?skip=-1")

    assert response.status_code == 422


def test_lister_items_limit_zero(client):
    response = client.get("/items?limit=0")

    assert response.status_code == 422


def test_lire_item_id_zero(client):
    response = client.get("/items/0")

    assert response.status_code == 422


def test_lire_item_id_negatif(client):
    response = client.get("/items/-1")

    assert response.status_code == 422


def test_modifier_item_tarif_invalide(client, item_cree):
    response = client.patch(
        f"/items/{item_cree['id']}",
        json={"tarif_jour": 0},
    )

    assert response.status_code == 422


def test_remplacer_item_champs_manquants(client, item_cree):
    response = client.put(
        f"/items/{item_cree['id']}",
        json={"titre": "Velo remplace"},
    )

    assert response.status_code == 422
