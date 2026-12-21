# GearShare

Plateforme de prêt de matériel entre étudiants : publier un objet, le réserver sur un créneau,
clôturer le prêt, puis noter le prêteur.

Projet du module *Fullstack data application* (ESIEE, E5), construit avec un agent de code.

## Démarrer

Il faut Docker Desktop et Git.

```bash
git clone https://github.com/Is77To/fullstack-data-application-2026.git
cd fullstack-data-application-2026
cp .env.example .env
docker compose up
```

| Adresse | Contenu |
|---|---|
| <http://localhost:8080/items> | Le site |
| <http://localhost:8000/docs> | La documentation de l'API |

Les migrations s'appliquent toutes seules au démarrage. La base est vide : créez un compte depuis
le site, avec un mot de passe d'au moins 12 caractères.

Les valeurs de `.env.example` ne conviennent qu'en local : hors de votre poste, remplacez
`JWT_SECRET` par le résultat de `openssl rand -hex 32`.

## Lancer les tests

```bash
docker compose run --rm backend pytest
```

Les tests utilisent une base séparée, `gearshare_test`, créée au premier lancement.

## Architecture

```text
navigateur → frontend (FastAPI + Jinja2) → backend (API REST FastAPI) → db (PostgreSQL 17)
```

Le frontend n'accède jamais à la base et ne décide d'aucune règle métier. Le backend est découpé
en couches :

| Dossier de `backend/app/` | Rôle |
|---|---|
| `routers/` | HTTP : entrées, sorties, codes de réponse |
| `services/` | Règles métier et droits d'accès |
| `repositories/` | Requêtes SQLAlchemy |
| `models/`, `schemas/` | Tables ; formats d'entrée et de sortie de l'API |

L'authentification utilise un JWT. L'identité vient toujours du jeton, jamais du corps de la requête.

## Fonctionnalités

| Fonctionnalité | Fiche | Plan |
|---|---|---|
| Comptes, objets et réservations | Socle des TP | |
| Avis sur les prêteurs | [fiche](docs/features/avis/fiche.md) | [plan](docs/features/avis/plan.md) |
| Mes emprunts | [fiche](docs/features/mes-emprunts/fiche.md) | [plan](docs/features/mes-emprunts/plan.md) |
| Recherche d'un objet libre | [fiche](docs/features/recherche/fiche.md) | [plan](docs/features/recherche/plan.md) |
| Modifier et supprimer ses objets | [fiche](docs/features/gerer-objets/fiche.md) | [plan](docs/features/gerer-objets/plan.md) |
| Mes prêts accordés | [fiche](docs/features/mes-prets/fiche.md) | [plan](docs/features/mes-prets/plan.md) |
| Coût total d'un prêt | [fiche](docs/features/cout-total/fiche.md) | [plan](docs/features/cout-total/plan.md) |

## Travailler avec l'agent

| Fichier | Rôle |
|---|---|
| [AGENTS.md](AGENTS.md) | Instructions du projet : architecture, conventions, interdits |
| [.claude/skills/fiche-feature/](.claude/skills/fiche-feature/SKILL.md) | Skill qui rédige la fiche d'une fonctionnalité |
| [.claude/agents/planificateur.md](.claude/agents/planificateur.md) | Agent qui écrit le plan, sans toucher au code |
| [.claude/agents/relecteur.md](.claude/agents/relecteur.md) | Agent qui relit les changements, sans les corriger |
| [docs/templates/](docs/templates/) | Modèles de fiche et de plan |

Chaque fonctionnalité suit le même chemin : fiche validée, plan validé, un commit par étape, revue
par l'agent relecteur, pull request, relecture par l'auteur, fusion.

**À lire en premier** : le [retour d'expérience](docs/agent/retour-experience.md), qui raconte où
l'agent s'est trompé. Il s'appuie sur les [revues de code et limites connues](docs/agent/revues.md) et
sur les [traces de prompts](docs/agent/prompts.md).

## Choix documentés

- [Migrations au démarrage](docs/choix-migration.md)
- [Revue des migrations](docs/review-migrations.md)
- [Revue de l'architecture en couches](docs/review-couches.md)
- [Cas de chevauchement des réservations](docs/cas-tests-chevauchement.md)

## Si vous aviez déjà une base PostgreSQL 16

La version 17 ne lit pas les fichiers de la 16 : le projet démarre donc sur un nouveau volume,
`pgdata17`, avec une base vide. L'ancien volume, `pgdata`, n'est pas supprimé.
