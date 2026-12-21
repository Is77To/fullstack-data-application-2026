# Plan d'implémentation — Recherche d'un objet disponible

**Fiche** : [fiche.md](fiche.md)
**Statut** : validé

## 1. Rappel du périmètre

- User stories couvertes par ce plan : US-01, soit 14 critères.
- Hors plan (renvoyé à une itération suivante) : toute la section 5 de la fiche, dont la pagination
  et le tri.

## 2. Décisions retenues

**Reprises de la section 7 de la fiche**

- Dates et mot du titre, facultatifs, qui se combinent.
- Les objets de la personne connectée sont affichés comme les autres.
- La page affiche 100 objets au plus.

**Prises en écrivant le plan**

- **Route** : `GET /items`, étendue avec `date_debut` et `date_fin`. Sans ces paramètres, elle répond
  comme avant.
- **Une seule règle de chevauchement** : elle est écrite une fois dans le repository des réservations,
  et sert à réserver comme à chercher. Un objet proposé ne peut donc pas être refusé pour une règle
  différente.
- **Le filtre se fait dans la requête SQL** (`NOT EXISTS`), sans requête par objet.
- **Validation dans un schéma Pydantic**, `ItemRecherche` : deux dates ou aucune, fin après début, mot
  de 120 caractères au plus et sans caractère nul. Sinon 422.
- **`%` et `_` sont cherchés tels quels** : SQLAlchemy les échappe (`icontains(..., autoescape=True)`).
- **Champ laissé vide dans le formulaire** : le frontend ne le transmet pas.
- **Formulaire en GET** : une recherche ne modifie rien, et son adresse peut être partagée.
- **Pas de test automatique du frontend** : l'affichage est vérifié par la recette.

## 3. Étapes

### Étape 1 — Chercher un mot sans erreur (API)

- **Objectif** : corriger la recherche par titre avant de la montrer à l'écran.
- **Fichiers touchés** :
  - `backend/app/schemas/item.py`
  - `backend/app/routers/items.py`
  - `backend/app/repositories/item.py`
  - `backend/tests/test_recherche.py` (nouveau)
- **Changements** :
  - `ItemRecherche` porte les paramètres de la liste, avec les limites du mot.
  - Le repository échappe `%` et `_`.
- **Tests à écrire** :
  - `test_ac_01_7_mot_du_titre`
  - `test_ac_01_8_sans_critere_tous_les_objets`
  - `test_ac_01_13_mot_invalide_422` : caractère nul, 121 caractères
  - `test_ac_01_14_pourcent_cherche_tel_quel` : `%` et `_`
- **Critères d'acceptation couverts** : AC-01.7, AC-01.8, AC-01.13, AC-01.14
- **Vérification** :

  ```powershell
  docker compose run --rm backend pytest
  ```

### Étape 2 — Chercher sur un créneau (API)

- **Objectif** : ne proposer que les objets libres aux dates demandées.
- **Fichiers touchés** :
  - `backend/app/schemas/item.py`
  - `backend/app/routers/items.py`
  - `backend/app/services/item.py`
  - `backend/app/repositories/item.py`
  - `backend/app/repositories/reservation.py`
  - `backend/tests/test_recherche.py`
- **Changements** :
  - `date_debut` et `date_fin` dans `ItemRecherche`, contrôlées ensemble.
  - La condition de chevauchement devient une fonction partagée.
  - Avec des dates, un objet marqué indisponible est écarté.
- **Tests à écrire** :
  - `test_ac_01_1_objet_reserve_ecarte` : prêt identique, à cheval, inclus et englobant
  - `test_ac_01_2_objet_sans_pret_propose`
  - `test_ac_01_3_creneaux_qui_se_touchent` : avant et après
  - `test_ac_01_4_pret_annule_ou_termine_ne_bloque_pas`
  - `test_ac_01_5_objet_marque_indisponible_ecarte`
  - `test_ac_01_6_mot_et_dates`
  - `test_ac_01_9_anonyme_et_connecte_meme_resultat`
  - `test_ac_01_10_mon_objet_est_propose`
  - `test_ac_01_11_une_seule_date_422`
  - `test_ac_01_12_creneau_invalide_422` : fin égale au début, fin avant
- **Critères d'acceptation couverts** : AC-01.1 à AC-01.6, AC-01.9 à AC-01.12
- **Vérification** :

  ```powershell
  docker compose run --rm backend pytest
  ```

### Étape 3 — Formulaire de recherche (frontend)

- **Objectif** : chercher depuis la liste des objets.
- **Fichiers touchés** :
  - `frontend/app/api_client.py`
  - `frontend/app/routers/items.py`
  - `frontend/app/templates/items/list.html`
- **Changements** :
  - `ApiClient.list_items` transmet les critères remplis et demande 100 objets.
  - Un formulaire garde la saisie et affiche les erreurs.
  - Un message quand aucun objet ne correspond.
- **Tests à écrire** : aucun, voir section 2.
- **Critères d'acceptation couverts** : affichage de US-01
- **Vérification** : réponse 422 et message, car il manque une date.

  ```powershell
  curl.exe -s -w "%{http_code}" "http://localhost:8080/items?date_debut=2027-03-01"
  ```

## 4. Traçabilité critères → tests

| Critère | Test | Étape |
|---|---|---|
| AC-01.1 | `test_ac_01_1_objet_reserve_ecarte` | 2 |
| AC-01.2 | `test_ac_01_2_objet_sans_pret_propose` | 2 |
| AC-01.3 | `test_ac_01_3_creneaux_qui_se_touchent` | 2 |
| AC-01.4 | `test_ac_01_4_pret_annule_ou_termine_ne_bloque_pas` | 2 |
| AC-01.5 | `test_ac_01_5_objet_marque_indisponible_ecarte` | 2 |
| AC-01.6 | `test_ac_01_6_mot_et_dates` | 2 |
| AC-01.7 | `test_ac_01_7_mot_du_titre` | 1 |
| AC-01.8 | `test_ac_01_8_sans_critere_tous_les_objets` | 1 |
| AC-01.9 | `test_ac_01_9_anonyme_et_connecte_meme_resultat` | 2 |
| AC-01.10 | `test_ac_01_10_mon_objet_est_propose` | 2 |
| AC-01.11 | `test_ac_01_11_une_seule_date_422` | 2 |
| AC-01.12 | `test_ac_01_12_creneau_invalide_422` | 2 |
| AC-01.13 | `test_ac_01_13_mot_invalide_422` | 1 |
| AC-01.14 | `test_ac_01_14_pourcent_cherche_tel_quel` | 1 |

## 5. Migration et retour arrière

- Aucune migration, aucune donnée modifiée.
- Pour annuler la feature : `git revert` de la fusion suffit.

## 6. Recette manuelle

1. Sans se connecter, ouvrir `/items` : tous les objets et le formulaire s'affichent.
2. Chercher un mot du titre : seuls les objets correspondants restent.
3. Réserver un objet, puis chercher sur ce créneau : il n'est plus proposé.
4. Chercher un créneau qui commence le jour où ce prêt finit : il est proposé.
5. Annuler la réservation, puis refaire la recherche de l'étape 3 : il est proposé.
6. Ne donner qu'une date : un message explique qu'il faut les deux, et la saisie est conservée.
