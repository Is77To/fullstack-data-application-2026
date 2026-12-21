# Plan d'implémentation — Mes emprunts

**Fiche** : [fiche.md](fiche.md)
**Statut** : validé

## 1. Rappel du périmètre

- User stories couvertes par ce plan : US-01, soit 7 critères.
- Hors plan (renvoyé à une itération suivante) : toute la section 5 de la fiche, dont les prêts
  accordés par le prêteur.

## 2. Décisions retenues

**Reprises de la section 7 de la fiche**

- Tous les prêts sont affichés : en cours, terminés et annulés.
- On agit sur un prêt depuis la page de l'objet, atteinte par un lien.

**Prises en écrivant le plan**

- **Route** : `GET /reservations/mes-emprunts`, déclarée avant `/reservations/{reservation_id}`,
  sinon « mes-emprunts » serait lu comme un numéro.
- **Aucun paramètre d'emprunteur** : il vient du jeton. On ne peut donc pas demander les prêts d'un
  autre.
- **`GET /reservations` ne change pas** : ajouter l'objet et le prêteur à son format chargerait des
  données inutiles sur la page d'un objet.
- **Tri** : date de début décroissante, puis `id` décroissant à date égale.
- **Limite** : `skip` et `limit` comme les autres listes. La page demande 100 prêts, le maximum ; les
  plus récents sont donc toujours visibles.
- **Page** : `/mes-emprunts`. Un visiteur est envoyé vers la connexion, puis ramené sur la page.
- **Pas de test automatique du frontend** : l'affichage est vérifié par la recette.

## 3. Étapes

### Étape 1 — Lister ses emprunts (API)

- **Objectif** : la personne connectée obtient ses prêts, avec l'objet et le prêteur.
- **Fichiers touchés** :
  - `backend/app/repositories/reservation.py`
  - `backend/app/services/reservation.py`
  - `backend/app/schemas/reservation.py`
  - `backend/app/routers/reservations.py`
  - `backend/tests/test_emprunts.py` (nouveau)
  - `backend/tests/test_requetes.py`
- **Changements** :
  - `ReservationRepository.list_par_emprunteur(borrower_id, ...)`, avec `selectinload` sur l'objet,
    son propriétaire et l'avis.
  - `ReservationService.lister_emprunts(borrower_id, ...)`.
  - `EmpruntRead` : `ReservationRead` plus l'objet (`id`, `titre`, nom du propriétaire).
- **Tests à écrire** :
  - `test_ac_01_1_emprunt_avec_objet_preteur_dates_et_etat` : aucun email dans la réponse
  - `test_ac_01_2_tous_les_etats`
  - `test_ac_01_3_plus_recent_en_premier`
  - `test_ac_01_4_anonyme_401`
  - `test_ac_01_5_pas_les_emprunts_des_autres`
  - `test_ac_01_6_pas_les_prets_accordes`
  - `test_ac_01_7_liste_vide`
  - `test_mes_emprunts_sans_n_plus_1`, dans `test_requetes.py`
- **Critères d'acceptation couverts** : AC-01.1 à AC-01.7
- **Vérification** :

  ```powershell
  docker compose run --rm backend pytest
  ```

### Étape 2 — Page « Mes emprunts » (frontend)

- **Objectif** : la personne connectée ouvre sa liste depuis le menu.
- **Fichiers touchés** :
  - `frontend/app/api_client.py`
  - `frontend/app/routers/reservations.py`
  - `frontend/app/templates/base.html`
  - `frontend/app/templates/reservations/mes_emprunts.html` (nouveau)
- **Changements** :
  - `ApiClient.list_mes_emprunts(token)`.
  - Un tableau : objet (lien), prêteur, dates, état écrit en français.
  - Un message quand la liste est vide.
- **Tests à écrire** : aucun, voir section 2.
- **Critères d'acceptation couverts** : affichage de AC-01.1 à AC-01.4 et AC-01.7
- **Vérification** : sans jeton, la réponse est 303 vers `/connexion?suivant=%2Fmes-emprunts`.

  ```powershell
  curl.exe -s -o NUL -w "%{http_code} %{redirect_url}" http://localhost:8080/mes-emprunts
  ```

## 4. Traçabilité critères → tests

| Critère | Test | Étape |
|---|---|---|
| AC-01.1 | `test_ac_01_1_emprunt_avec_objet_preteur_dates_et_etat` | 1 |
| AC-01.2 | `test_ac_01_2_tous_les_etats` | 1 |
| AC-01.3 | `test_ac_01_3_plus_recent_en_premier` | 1 |
| AC-01.4 | `test_ac_01_4_anonyme_401` | 1 |
| AC-01.5 | `test_ac_01_5_pas_les_emprunts_des_autres` | 1 |
| AC-01.6 | `test_ac_01_6_pas_les_prets_accordes` | 1 |
| AC-01.7 | `test_ac_01_7_liste_vide` | 1 |

## 5. Migration et retour arrière

- Aucune migration, aucune donnée modifiée.
- Pour annuler la feature : `git revert` de la fusion suffit.

## 6. Recette manuelle

1. Déconnecté, ouvrir `/mes-emprunts` : la page de connexion s'affiche, puis ramène à la liste.
2. Avec un compte neuf : un message dit qu'il n'y a aucun emprunt.
3. Réserver l'objet d'un autre : le prêt apparaît « en cours », avec le nom du prêteur.
4. Suivre le lien de l'objet, annuler, revenir : le prêt est « annulé ».
5. Se connecter comme prêteur : ce prêt n'est pas dans sa liste.
