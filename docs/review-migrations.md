# Review des migrations — TP 2, séance 4

## 1. Migration initiale : `d4239d88cabe_schema_initial`

Générée avec :

```
docker compose run --rm backend alembic revision --autogenerate -m "schema initial"
```

### Ce que l'autogenerate a correctement produit

Relecture du fichier ligne par ligne, comparée au schéma de la séance 3 (`01-schema.sql` + `03-schema-v2.sql`) :

| Point vérifié | Résultat |
|---|---|
| Ordre de création | `users`, puis `items`, puis `reservations` (respect des clés étrangères) |
| Clés primaires | `BIGINT GENERATED ALWAYS AS IDENTITY` (via `Identity(always=True)`) |
| Clés étrangères | `items.owner_id` et `reservations.item_id` en `ON DELETE CASCADE` ; `reservations.borrower_id` sans `ondelete`, comme dans le schéma |
| Contraintes `CHECK` nommées | `items_tarif_jour_check`, `reservations_statut_check`, `reservations_dates_valides` |
| Unicité | `UNIQUE (email)` sur `users` |
| Types | `NUMERIC(10, 2)` pour `tarif_jour`, `TIMESTAMPTZ DEFAULT now()` pour `created_at` |
| Index sur les clés étrangères | `idx_items_owner_id`, `idx_reservations_item_id`, `idx_reservations_borrower_id` |
| Contrainte d'exclusion | `reservations_actives_sans_chevauchement` (`EXCLUDE USING gist ... WHERE statut = 'active'`) |
| `downgrade()` | suppression des index puis des tables, dans l'ordre inverse |

### Ce qui manquait : l'extension `btree_gist`

La contrainte d'exclusion utilise l'opérateur `=` sur `item_id` (un `BIGINT`) dans un index GiST, ce qui nécessite l'extension PostgreSQL `btree_gist`. Une extension n'est pas un objet qu'un modèle SQLAlchemy décrit : l'autogenerate ne peut donc pas la détecter. Sans elle, `upgrade` échoue.

Correction ajoutée à la main :

```python
def upgrade() -> None:
    op.execute("CREATE EXTENSION IF NOT EXISTS btree_gist")   # en premier
    # ... création des tables générée


def downgrade() -> None:
    # ... suppression des tables générée
    op.execute("DROP EXTENSION IF EXISTS btree_gist")         # en dernier
```

L'extension est créée avant la table qui l'utilise et supprimée après elle.

### Vérification

```
alembic upgrade head      → OK
alembic downgrade base    → OK
alembic upgrade head      → OK
```

`\d items` dans `psql` correspond exactement au schéma de la séance 3 (identity, `numeric(10,2)`, `default true`, `now()`, index, `CHECK`, `ON DELETE CASCADE`).

---

## 2. Le piège du renommage : `tarif_jour` → `prix_jour`

### Contexte

Deux items insérés en base au préalable :

```
 id |  titre   | tarif_jour
----+----------+------------
  1 | Perceuse |       8.50
  2 | Velo     |      12.00
```

Puis, dans le modèle `Item`, renommage de l'attribut `tarif_jour` en `prix_jour` (et de l'expression du `CHECK`), et génération :

```
docker compose run --rm backend alembic revision --autogenerate -m "renommage tarif_jour"
```

### La migration générée

Logs de l'autogenerate :

```
Detected added column 'items.prix_jour'
Detected removed column 'items.tarif_jour'
```

Contenu généré :

```python
def upgrade() -> None:
    op.add_column("items", sa.Column("prix_jour", sa.Numeric(precision=10, scale=2), nullable=False))
    op.drop_column("items", "tarif_jour")


def downgrade() -> None:
    op.add_column("items", sa.Column("tarif_jour", sa.NUMERIC(precision=10, scale=2), autoincrement=False, nullable=False))
    op.drop_column("items", "prix_jour")
```

Alembic ne voit pas un renommage : il compare le modèle à la base et constate qu'une colonne a disparu et qu'une autre est apparue. Il traduit donc le renommage par **un ajout suivi d'une suppression**.

### Ma prédiction

La migration crée une colonne `prix_jour` vide, puis supprime `tarif_jour` avec ses données. Aucune opération ne recopie les valeurs de l'une vers l'autre.

- **Avec `nullable=False` (cas réel)** : les deux lignes existantes n'ont aucune valeur pour la nouvelle colonne. PostgreSQL refuse l'`add_column` (`column "prix_jour" contains null values`), et la migration échoue avant de supprimer quoi que ce soit.
- **Si la colonne avait été nullable, ou avait eu une valeur par défaut** : la migration passerait sans erreur. Les tarifs 8.50 et 12.00 seraient définitivement perdus, remplacés par `NULL` ou par la valeur par défaut, sans aucune alerte. C'est le scénario dangereux en production.
- **Dégât moins visible** : supprimer `tarif_jour` supprime aussi la contrainte `items_tarif_jour_check` qui en dépend. Comme l'autogenerate ne détecte pas les `CHECK`, aucune contrainte ne serait recréée sur `prix_jour` : la règle « tarif strictement positif » disparaîtrait de la base.

### La correction

Remplacement complet de `upgrade()` et `downgrade()` par un vrai renommage :

```python
def upgrade() -> None:
    op.alter_column("items", "tarif_jour", new_column_name="prix_jour")


def downgrade() -> None:
    op.alter_column("items", "prix_jour", new_column_name="tarif_jour")
```

`alter_column` produit un `ALTER TABLE items RENAME COLUMN`, exécuté sur place : les données ne bougent pas.

### Vérification après `alembic upgrade head`

```
 id |  titre   | prix_jour
----+----------+-----------
  1 | Perceuse |      8.50
  2 | Velo     |     12.00
```

Les tarifs sont conservés. Dans `\d items`, la contrainte a suivi le renommage :

```
"items_tarif_jour_check" CHECK (prix_jour > 0::numeric)
```

### Retour à l'état initial

C'était un exercice : `alembic downgrade -1`, suppression du fichier de migration, `tarif_jour` remis dans le modèle. Une génération de contrôle ne détecte plus aucune différence entre le modèle et la base, et `alembic current` affiche `d4239d88cabe (head)`.

---

## 3. Ce que je retiens

- `--autogenerate` produit un **brouillon**, pas une migration : il faut toujours le relire avant de l'appliquer.
- Un renommage est vu comme une suppression suivie d'un ajout, ce qui provoque une perte de données. Il faut le réécrire avec `op.alter_column(..., new_column_name=...)`.
- L'autogenerate ne détecte ni les extensions, ni la plupart des `CHECK`, ni les données à migrer : ces opérations s'écrivent à la main.
- Le `downgrade()` doit être écrit et testé (`upgrade` → `downgrade` → `upgrade`) : une migration qu'on ne peut pas annuler est une migration qu'on n'ose pas appliquer.


Explication choix étape 4 : J'ai choisi un gestionnaire d'exceptions global plutôt qu'un try/except par route, parce que la correspondance exception métier → code HTTP est ainsi définie à un seul endroit et reste cohérente dans toute l'API par construction, sans dépendre de la discipline de chaque route.
## Etape 5. N+1 sur GET /items

`ItemRead` inclut désormais un champ `owner`, décrit par un petit schéma `OwnerRead`
limité à `id` et `display_name` (ni `email` ni `password_hash`).

Mesure sur `GET /items?limit=50` (23 items, 21 propriétaires distincts), avec `SQL_ECHO=true` :

| | Requêtes SQL |
|---|---|
| Nombre de requêtes avant correction | 24 |
| Nombre de requêtes après correction | 2 |

**Origine.** La ligne `@router.get("", response_model=list[ItemRead])` du router déclenche le N+1.
Pour construire la réponse, Pydantic lit `item.owner` sur chaque item. La relation `owner`
étant chargée à la demande , chaque lecture déclenche un
`SELECT ... FROM users WHERE users.id = ...` : une requête pour la liste, puis une par
propriétaire. Aucune boucle n'est écrite dans le code : elle est cachée dans la sérialisation.

**Correction.** Dans `ItemRepository.list` :
`select(Item).options(selectinload(Item.owner))`. Les propriétaires sont chargés en une
seule requête supplémentaire (`SELECT ... FROM users WHERE users.id IN (1, 2, ..., 21)`),
quel que soit le nombre d'items de la page.

**Remarque.** La requête sur `users` lit aussi `email` et `password_hash`, mais ces champs
ne sortent jamais de l'API : le `response_model` (via `OwnerRead`) filtre la réponse.

## 6.Modifications du frontend imposées par le nouveau contrat de l'API

| Fichier modifié dans `frontend/` | Modification | Changement de contrat qui l'a provoquée |
|---|---|---|
| `app/routers/items.py` | Ajout d'une constante `DEMO_OWNER_ID = 1` et envoi de `"owner_id": DEMO_OWNER_ID` dans les données de `POST /items` (marqué `# TODO séance 5`) | `POST /items` exige désormais un champ `owner_id` : un item a un propriétaire (clé étrangère `NOT NULL` vers `users`). Sans lui, le backend répond 422 « owner_id : Field required », que le frontend affichait proprement. |

Cette correction est provisoire : un utilisateur de démonstration (`demo@esiee.fr`, id 1)
a été inséré en base. En séance 5, le propriétaire sera l'utilisateur connecté, déduit du
jeton par le backend, et `owner_id` disparaîtra des données envoyées par le frontend.

**Ce qui n'a pas demandé de modification :**
- **La liste et le détail** fonctionnent tels quels : le contrat de lecture est inchangé.
- **`tarif_jour`** reste un nombre JSON, car `ItemRead` le sérialise en `float`. Son
  affichage n'a donc pas changé malgré le passage en `NUMERIC(10, 2)` en base.
- **Le champ `owner`** ajouté à la représentation d'un item (étape 5) est un ajout : le
  frontend l'ignore sans erreur.

**Vérification de la persistance :** après création d'un objet depuis le frontend puis
`docker compose restart`, l'objet est toujours présent dans la liste. Au TP 1, les données
étaient en mémoire et disparaissaient au redémarrage du backend.