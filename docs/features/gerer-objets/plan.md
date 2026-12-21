# Plan d'implémentation — Gérer mes objets

**Fiche** : [fiche.md](fiche.md)
**Statut** : validé

## 1. Rappel du périmètre

- User stories couvertes par ce plan : US-01 et US-02, soit 10 critères.
- Hors plan (renvoyé à une itération suivante) : toute la section 5 de la fiche.

## 2. Décisions retenues

- **Aucune nouvelle route d'API** : `PUT /items/{item_id}` et `DELETE /items/{item_id}` existent.
- **Suppression pendant un prêt** : refus 409, après 404 et 403.
- **Saisies** : un champ obligatoire vide (`null`) ou un caractère nul donne 422 au lieu de 500, à la
  création comme à la modification.
- **Pas de contrainte en base** : une réservation créée au même instant qu'une suppression pourrait
  encore disparaître. Accepté, car l'empêcher demanderait une migration.
- **Sans JavaScript** : la confirmation est une page.
- **Pas de test automatique du frontend** : l'affichage est vérifié par la recette.

## 3. Étapes

### Étape 1 — Contrôler la modification et la suppression (API)

- **Objectif** : aucune erreur 500 sur une saisie, aucun prêt en cours effacé.
- **Fichiers touchés** :
  - `backend/app/schemas/item.py`
  - `backend/app/repositories/item.py`
  - `backend/app/services/item.py`
  - `backend/tests/test_gerer_objets.py` (nouveau)
- **Changements** :
  - Un contrôle commun du texte, et le refus de `null` sur les champs obligatoires.
  - `ItemRepository.a_un_pret_en_cours(item_id)`, utilisé par `ItemService.supprimer`.
- **Tests à écrire** : ceux du tableau de la section 4.
- **Critères d'acceptation couverts** : tous
- **Vérification** : `docker compose run --rm backend pytest`

### Étape 2 — Modifier et supprimer depuis le site (frontend)

- **Objectif** : le propriétaire gère son objet depuis sa page.
- **Fichiers touchés** :
  - `frontend/app/api_client.py`
  - `frontend/app/routers/items.py`
  - `frontend/app/templates/items/form.html`
  - `frontend/app/templates/items/detail.html`
  - `frontend/app/templates/items/list.html`
  - `frontend/app/templates/items/supprimer.html` (nouveau)
- **Changements** :
  - Le formulaire de création sert aussi à modifier.
  - Deux liens, visibles du propriétaire seulement.
- **Tests à écrire** : aucun, voir section 2.
- **Critères d'acceptation couverts** : affichage de US-01 et US-02
- **Vérification** : la recette de la section 6.

## 4. Traçabilité critères → tests

| Critère | Test | Étape |
|---|---|---|
| AC-01.1 | `test_ac_01_1_modifier_son_objet` | 1 |
| AC-01.2 | `test_ac_01_2_modifier_anonyme_401` | 1 |
| AC-01.3 | `test_ac_01_3_modifier_objet_d_un_autre_403` | 1 |
| AC-01.4 | `test_ac_01_4_modifier_objet_introuvable_404` | 1 |
| AC-01.5 | `test_ac_01_5_valeur_invalide_422` | 1 |
| AC-02.1 | `test_ac_02_1_supprimer_son_objet` | 1 |
| AC-02.2 | `test_ac_02_2_supprimer_anonyme_401` | 1 |
| AC-02.3 | `test_ac_02_3_supprimer_objet_d_un_autre_403` | 1 |
| AC-02.4 | `test_ac_02_4_supprimer_objet_introuvable_404` | 1 |
| AC-02.5 | `test_ac_02_5_supprimer_pendant_un_pret_409` | 1 |

## 5. Migration et retour arrière

- Aucune migration. Pour annuler la feature : `git revert` de la fusion.

## 6. Recette manuelle

1. Propriétaire, sur la page de son objet : cliquer sur « Modifier », changer le tarif, enregistrer.
2. Déconnecté ou avec un autre compte : les liens « Modifier » et « Supprimer » sont absents.
3. Avec une réservation en cours, supprimer : un message demande de clôturer ou d'annuler d'abord.
4. Annuler la réservation, puis supprimer : l'objet n'est plus dans la liste.
