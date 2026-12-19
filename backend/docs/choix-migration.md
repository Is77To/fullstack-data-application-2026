# Choix : application des migrations au démarrage

## 1. Deuxième `docker compose up`, base déjà à jour
`alembic upgrade head` lit la table `alembic_version`, constate que la base est déjà à la
dernière révision et n'applique rien (aucune ligne « Running upgrade » dans les logs).
Le service `migrate` se termine avec le code 0 et le backend démarre normalement.
La commande est idempotente : la relancer ne coûte rien.

## 2. Si une migration échoue
`migrate` se termine avec un code non nul : `docker compose ps -a` affiche
`Exited (1)`, et `docker compose logs migrate` montre la trace de l'erreur.
Le backend **ne démarre pas** : sa condition `service_completed_successfully`
n'est pas remplie, et `docker compose up` signale que `migrate` a échoué.
PostgreSQL appliquant le DDL dans une transaction, la migration en échec est annulée :
la base reste à la révision précédente.

## 3. Trois instances du backend en production, base non migrée
Avec l'option 1 (`entrypoint.sh`), chaque instance lancerait `alembic upgrade head` en
même temps. Plusieurs processus tenteraient de créer les mêmes tables ou de mettre à jour
`alembic_version` simultanément : erreurs (« relation already exists »), instances qui
plantent au démarrage, voire migration partiellement appliquée.
Avec l'option 2, la migration est un job unique, exécuté une seule fois avant le démarrage
des instances : le problème disparaît.

## 4. Compatibilité avec `--reload`
Oui. Le service `migrate` est séparé et le backend garde sa commande
`uvicorn ... --reload`. Seule contrainte : après avoir créé une nouvelle migration en
développement, il faut la relancer avec `docker compose up migrate` (ou
`docker compose run --rm migrate`), le rechargement automatique d'uvicorn ne relançant pas
les migrations — ce qui est souhaitable.

## Notre choix : option 2, service `migrate`
Nous choisissons un service `migrate` dédié parce qu'il sépare les responsabilités
(la migration se lance, se relance et se lit dans ses propres logs, indépendamment de l'API),
aussi car un échec bloque explicitement le démarrage du backend au lieu de le laisser servir une
base incohérente et cette solution reste correcte si l'on lance plusieurs instances du backend car la migration est executée une seule fois avant le démarrage du backend. Ce
qui n'est pas le cas d'un `entrypoint.sh` car chaque instance du backend
  lancerait sa propre migration en même temps que les autres, et elles entreraient en
  conflit.