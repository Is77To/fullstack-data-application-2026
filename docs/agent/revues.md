# Revues de code

Chaque fonctionnalité a été relue par l'agent [relecteur](../../.claude/agents/relecteur.md), dans une
conversation neuve : il ne voit que le code, la fiche et le plan. Chaque défaut a ensuite été contrôlé
avant d'être corrigé ou écarté. Le projet étant fait seul, il n'y a pas eu de relecture par un tiers.

## Avis sur les prêteurs (PR 1)

Aucun défaut bloquant, huit mineurs. Corrections dans `35a3010`.

| Défaut | Décision |
|---|---|
| Un caractère nul dans un commentaire provoque une erreur 500 | Corrigé : refus 422 |
| Aucun test sur l'annulation d'un prêt déjà terminé | Test ajouté |
| Aucun test sur un statut non prévu | Test ajouté |
| Aucun test sur l'ordre des refus (droit avant état) | Tests ajoutés |
| Aucun test sur la suppression d'un avis avec son prêt, en base | Test ajouté |
| Aucun test contre les requêtes répétées (N+1) | Tests ajoutés |
| `ReservationUpdate` ignore un champ en trop | Écarté : antérieur, sans faille |
| `test_auth.py` n'est pas dans le plan | Écarté : voulu, commit séparé |

## Mes emprunts (PR 3)

Aucun défaut bloquant. Corrections dans `f4af076`.

| Défaut | Décision |
|---|---|
| Un `skip` démesuré provoque une erreur 500 | Corrigé : borne haute |
| L'ordre de deux prêts du même jour n'est pas testé | Test ajouté |
| Au-delà de 100 prêts, la liste est coupée sans prévenir | Message ajouté |
| Imports en double retirés, hors du plan | Écarté : sans effet |

## Recherche (PR 4)

Aucun défaut bloquant. Corrections dans `bf25be4`.

| Défaut | Décision |
|---|---|
| Un `skip` démesuré provoque une erreur 500 | Corrigé : borne haute |
| Messages de format en anglais | Corrigé pour la recherche |
| Titre « Objets disponibles » devenu « Objets » | Écarté : la liste montre aussi des objets indisponibles |

## Gérer mes objets, Mes prêts, Coût total

Un seul relecteur pour les trois branches, avec leurs interactions. Corrections dans `fe1358f` et
`9009b2d`.

| Défaut | Décision |
|---|---|
| **Bloquant** : le test du tri de « Mes prêts » reste vert sans tri par date | Test corrigé, puis vérifié en retirant le tri |
| Un titre fait seulement d'espaces est accepté | Corrigé : refus 422 |
| Coût total | Aucun défaut trouvé |

## Vérifier que les tests servent à quelque chose

Un test vert ne prouve rien s'il reste vert quand le code est faux. Des règles ont donc été cassées
exprès dans une copie : retirer un filtre, inverser un tri, accepter une date égale. Au moins un test
devait échouer à chaque fois.

## Limites connues

- Deux envois simultanés du même avis : pas de doublon, mais une erreur 500 pour le second.
- `GET /reservations` accepte encore un `skip` démesuré, qui provoque une erreur 500.
- La page d'un objet montre ses 100 réservations les plus anciennes, pas les plus récentes.
- Supprimer un objet supprime ses avis : un prêteur peut effacer ainsi une mauvaise note.
- Le coût d'un prêt suit le tarif actuel de l'objet, même après la fin du prêt.
- Les pages du site n'ont pas de tests automatiques.
