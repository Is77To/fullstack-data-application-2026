# Plan d'implémentation — Mes prêts accordés

**Fiche** : [fiche.md](fiche.md)
**Statut** : validé

## 1. Rappel du périmètre

- User stories couvertes par ce plan : US-01, soit 7 critères.
- Hors plan (renvoyé à une itération suivante) : toute la section 5 de la fiche.

## 2. Décisions retenues

- **Route** : `GET /reservations/mes-prets`, avant `/reservations/{reservation_id}`. Le prêteur vient
  du jeton, jamais d'un paramètre.
- **Même tri et mêmes limites que « Mes emprunts »** : date de début décroissante, puis `id`
  décroissant ; 100 prêts au plus, avec un message.
- **Page** : `/mes-prets`.
- **Pas de test automatique du frontend** : l'affichage est vérifié par la recette.

## 3. Étapes

### Étape 1 — Lister les prêts de ses objets (API)

- **Objectif** : la personne connectée obtient les prêts de ses objets, avec l'emprunteur.
- **Fichiers touchés** :
  - `backend/app/repositories/reservation.py`
  - `backend/app/services/reservation.py`
  - `backend/app/schemas/reservation.py`
  - `backend/app/routers/reservations.py`
  - `backend/tests/test_prets.py` (nouveau)
  - `backend/tests/test_requetes.py`
- **Changements** :
  - `ReservationRepository.list_par_preteur(owner_id, ...)` et `ReservationService.lister_prets`.
  - `PretRead` : `ReservationRead` plus l'objet et le nom de l'emprunteur.
- **Tests à écrire** : ceux de la section 4, plus `test_mes_prets_sans_n_plus_1`.
- **Critères d'acceptation couverts** : tous
- **Vérification** : `docker compose run --rm backend pytest`

### Étape 2 — Page « Mes prêts » (frontend)

- **Objectif** : le prêteur ouvre sa liste depuis le menu.
- **Fichiers touchés** :
  - `frontend/app/api_client.py`
  - `frontend/app/routers/reservations.py`
  - `frontend/app/templates/base.html`
  - `frontend/app/templates/reservations/mes_prets.html` (nouveau)
- **Tests à écrire** : aucun, voir section 2.
- **Critères d'acceptation couverts** : affichage de US-01
- **Vérification** : la recette de la section 6.

## 4. Traçabilité critères → tests

| Critère | Test | Étape |
|---|---|---|
| AC-01.1 | `test_ac_01_1_pret_avec_objet_emprunteur_dates_et_etat` | 1 |
| AC-01.2 | `test_ac_01_2_tous_les_etats` | 1 |
| AC-01.3 | `test_ac_01_3_plus_recent_en_premier` | 1 |
| AC-01.4 | `test_ac_01_4_anonyme_401` | 1 |
| AC-01.5 | `test_ac_01_5_pas_les_prets_des_autres` | 1 |
| AC-01.6 | `test_ac_01_6_pas_mes_emprunts` | 1 |
| AC-01.7 | `test_ac_01_7_liste_vide` | 1 |

## 5. Migration et retour arrière

- Aucune migration. Pour annuler la feature : `git revert` de la fusion.

## 6. Recette manuelle

1. Déconnecté, ouvrir `/mes-prets` : la page de connexion s'affiche.
2. Prêteur sans réservation : un message dit qu'aucun objet n'a été réservé.
3. Un autre compte réserve un objet : le prêt apparaît, avec le nom de l'emprunteur.
4. Suivre le lien, clôturer, revenir : le prêt est « Terminé ».
