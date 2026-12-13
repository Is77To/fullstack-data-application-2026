# Review de la verticale reservations

| Point de contrôle | OK / KO | Ce que j'ai corrigé |
|---|---|---|
| Aucun SQL ni requête SQLAlchemy dans le router | OK | — |
| Aucune HTTPException dans le service (uniquement les exceptions métier) | OK | — |
| Aucun commit() dans le repository | OK | — |
| response_model sur les 4 routes | OK | — |
| Schéma de lecture construit depuis l'objet SQLAlchemy, sans champ interne | OK | `ReservationRead` avec `from_attributes=True` ; il expose uniquement id, item_id, borrower_id, dates et statut. |
| La requête de chevauchement couvre les cinq cas, y compris l'englobant | OK | Condition `date_debut < fin ET date_fin > debut` ; les 6 cas de `docs/cas-tests-chevauchement.md` donnent le code attendu. |
| Pas de f-string dans une requête SQL | OK | — |
| Pas de N+1 sur GET /reservations (si la relation item est chargée) | Sans objet | `ReservationRead` n'inclut pas l'item : la relation n'est jamais lue à la sérialisation. |
| Migration relue, downgrade() testé | OK | Modèle `Reservation` inchangé depuis le schéma initial : la génération de contrôle était vide, aucune migration ajoutée. Le `downgrade()` de la migration initiale a été testé à l'étape 3. |
| Aucune dépendance ajoutée sans justification | OK | Aucune dépendance ajoutée pour cette verticale. |

## Problèmes rencontrés pendant l'écriture

- Le router `reservations` du backend n'avait pas été remplacé : les tests passaient par
  l'ancien stockage en mémoire (`FAKE_DB`) et acceptaient tous les chevauchements.
  Détecté parce que la table `reservations` restait vide en base.
- `TypeError: 'function' object is not subscriptable` dans `ReservationRepository` :
  la méthode `list` masquait le type `list` dans les annotations de la classe. Corrigé avec
  `from __future__ import annotations` (même correction préventive dans `ItemRepository`).
- `UserRepository` manquant et `ItemService` incomplet : la vérification du propriétaire
  de l'étape 4 n'avait pas été reportée. Corrigé. 