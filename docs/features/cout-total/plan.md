# Plan d'implémentation — Coût total d'un prêt

**Fiche** : [fiche.md](fiche.md)
**Statut** : validé

## 1. Rappel du périmètre

- User stories couvertes par ce plan : US-01, soit 6 critères.
- Hors plan (renvoyé à une itération suivante) : toute la section 5 de la fiche.

## 2. Décisions retenues

- **Calcul en `Decimal`** sur le modèle, à côté de `avis_depose` : pas d'erreur d'arrondi.
- **Nouveau champ `cout_total`** dans `GET /reservations/mes-emprunts` seulement ; `null` pour un prêt
  annulé.
- **Un test existant change** : `test_ac_01_1_emprunt_avec_objet_preteur_dates_et_etat` compare toute
  la réponse, donc il doit contenir le nouveau champ. C'est le format qui s'enrichit, pas un défaut
  caché.
- **Pas de test automatique du frontend** : l'affichage est vérifié par la recette.

## 3. Étapes

### Étape 1 — Calculer le coût (API)

- **Objectif** : chaque emprunt porte son coût.
- **Fichiers touchés** :
  - `backend/app/models/reservation.py`
  - `backend/app/schemas/reservation.py`
  - `backend/tests/test_cout_total.py` (nouveau)
  - `backend/tests/test_emprunts.py`
- **Tests à écrire** : ceux de la section 4.
- **Critères d'acceptation couverts** : tous
- **Vérification** : `docker compose run --rm backend pytest`

### Étape 2 — Afficher le coût (frontend)

- **Objectif** : une colonne « Coût estimé » dans « Mes emprunts ».
- **Fichiers touchés** :
  - `frontend/app/templates/reservations/mes_emprunts.html`
- **Tests à écrire** : aucun, voir section 2.
- **Critères d'acceptation couverts** : affichage de US-01
- **Vérification** : la recette de la section 6.

## 4. Traçabilité critères → tests

| Critère | Test | Étape |
|---|---|---|
| AC-01.1 | `test_ac_01_1_deux_jours` | 1 |
| AC-01.2 | `test_ac_01_2_un_jour` | 1 |
| AC-01.3 | `test_ac_01_3_centimes_exacts` | 1 |
| AC-01.4 | `test_ac_01_4_pret_annule_sans_cout` | 1 |
| AC-01.5 | `test_ac_01_5_suit_le_tarif_actuel` | 1 |
| AC-01.6 | `test_ac_01_6_anonyme_401` | 1 |

## 5. Migration et retour arrière

- Aucune migration. Pour annuler la feature : `git revert` de la fusion.

## 6. Recette manuelle

1. Réserver un objet à 5 € du 1er au 5 mars : « Mes emprunts » affiche 20,00 €.
2. Annuler ce prêt : un tiret remplace le coût.
