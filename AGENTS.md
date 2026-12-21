# GearShare : prêt de matériel entre voisins

Navigateur → `frontend` (FastAPI + Jinja2, :8080) → `backend` (API REST FastAPI, :8000) → `db` (PostgreSQL 16).
Les appels vont dans ce seul sens : le frontend ne touche jamais la base et ne décide d'aucune règle métier.
Python 3.12, SQLAlchemy 2, Alembic, Pydantic 2. Tout tourne dans Docker Compose.

## Où va le code

| Dossier | Rôle |
|---|---|
| `backend/app/routers/` | HTTP seulement : schéma en entrée, appel au service, `response_model` en sortie |
| `backend/app/services/` | Règles métier et droits d'accès ; lève les exceptions de `core/exceptions.py` |
| `backend/app/repositories/` | Requêtes SQLAlchemy ; `flush()`, jamais `commit()` |
| `backend/app/models/`, `schemas/` | Tables ; entrées et sorties de l'API |
| `backend/app/api/deps.py` | `get_db` (seul endroit qui fait `commit`), `CurrentUser`, `*ServiceDep` |
| `backend/alembic/versions/`, `backend/tests/` | Migrations ; tests pytest |
| `frontend/app/api_client.py` | Seul module qui appelle le backend (httpx) |
| `frontend/app/routers/`, `templates/` | Pages rendues côté serveur, sans JavaScript |
| `docs/` | Documents écrits ; une feature = `docs/features/<feature>/` |

`backend/seances/`, `seances/` et `backend/tp-db/` sont d'anciens TP : ne pas les lire ni les modifier.

## Commandes (poste Windows, PowerShell)

```powershell
docker compose up -d --build                # démarrer (applique aussi les migrations)
docker compose run --rm backend pytest      # tests : à lancer après chaque modification
docker compose run --rm backend alembic revision --autogenerate -m "message"
docker compose run --rm backend alembic upgrade head
docker compose logs --tail 30 backend
```

## Conventions

- Code, messages et documentation en français. Classes `ItemService`, méthodes `creer`, `obtenir`, `lister`.
- Codes HTTP : 201 création, 401 sans jeton valide, 403 pas le droit, 404 introuvable, 409 conflit métier,
  422 entrée invalide. Dans un service, vérifier dans l'ordre 404, 403, 409.
- Un service ne lève jamais `HTTPException`. Toute nouvelle exception métier s'ajoute à
  `STATUS_PAR_EXCEPTION` dans `backend/app/main.py`, sinon elle sort en 400.
- La validation de forme va dans le schéma Pydantic : `extra="forbid"` sur les `Create`,
  `from_attributes=True` sur les `Read`, jamais de champ interne (`password_hash`) en sortie.
- Une règle qui protège les données existe aussi en base (`UNIQUE`, `CHECK` nommé, clé étrangère).
- Pas de N+1 : `selectinload` sur les relations lues en liste.
- Frontend : Post/Redirect/Get (303) ; le jeton est passé en paramètre à `ApiClient`, jamais stocké dedans.
- Tests : un critère d'acceptation = au moins un test nommé `test_ac_<story>_<critère>_<description>`
  (AC-01.2 → `test_ac_01_2_...`). Une règle d'accès se teste en anonyme, autorisé et non autorisé.
  Réutiliser les fixtures de `backend/tests/conftest.py`.

## Interdits

- Aucun secret dans le code ni dans un commit ; `.env` n'est jamais commité ni affiché.
- Ne jamais modifier une migration déjà appliquée : en créer une nouvelle, la relire, tester son `downgrade`.
- Ne jamais lire l'identité (`owner_id`, `borrower_id`...) dans le corps d'une requête : elle vient du jeton.
- Ne pas adapter un test pour le faire passer : corriger le code, ou signaler que le test est faux.
- Ne pas sortir du périmètre demandé. Ne pas committer ni pousser sans demande.
