# Fiche feature — Mes emprunts

**Statut** : validée
**Auteurs** : Is77To
**Date** : 2026-12-21

## 1. Le problème

- **Problème** : un emprunteur ne peut pas retrouver ses prêts. Il doit se souvenir de l'objet, puis
  rouvrir sa page, pour revoir ses dates, annuler ou laisser un avis.
- **Signal** : constat fait en utilisant le site, pas une enquête. Aucun écran ne liste les prêts de
  la personne connectée ; la fiche des avis l'avait déjà relevé comme un manque.

## 2. L'hypothèse et la métrique

Si nous montrons à un emprunteur tous ses prêts sur une seule page, alors il laissera plus souvent un
avis sur ses prêts terminés.

- **Métrique** : la part des prêts terminés qui reçoivent un avis, avant et après la mise en ligne.

## 3. Les utilisateurs concernés

- **Emprunteur** : il veut retrouver ses prêts en cours et passés sans chercher chaque objet.
- **Prêteur** : non concerné par cette version, qui ne montre pas les prêts accordés.

## 4. User stories et critères d'acceptation

### US-01 — Retrouver mes emprunts

En tant qu'emprunteur, je veux voir la liste de mes emprunts afin de retrouver un prêt sans me
souvenir de l'objet.

```text
AC-01.1  Given je suis connecté et j'ai réservé un objet
         When  j'ouvre la liste de mes emprunts
         Then  je vois ce prêt avec l'objet, le nom du prêteur, les dates et l'état du prêt

AC-01.2  Given j'ai un prêt en cours, un prêt terminé et un prêt annulé
         When  j'ouvre la liste de mes emprunts
         Then  les trois prêts sont affichés

AC-01.3  Given j'ai plusieurs prêts
         When  j'ouvre la liste de mes emprunts
         Then  celui qui commence le plus tard est affiché en premier

AC-01.4  Given je ne suis pas connecté
         When  j'essaie de voir la liste de mes emprunts
         Then  la demande est refusée car il faut être connecté

AC-01.5  Given une autre personne a réservé un objet
         When  j'ouvre la liste de mes emprunts
         Then  son prêt n'est pas affiché

AC-01.6  Given une autre personne a réservé un objet qui m'appartient
         When  j'ouvre la liste de mes emprunts
         Then  ce prêt n'est pas affiché, car je suis le prêteur

AC-01.7  Given je suis connecté et je n'ai jamais rien réservé
         When  j'ouvre la liste de mes emprunts
         Then  la liste est vide
```

## 5. Hors périmètre

- Les prêts accordés par le prêteur (« Mes prêts »).
- Annuler ou laisser un avis directement depuis la liste : on passe par la page de l'objet.
- Filtres, pagination, export et rappels par email.

## 6. Évaluation technique

### 6.1. Impacts par couche

| Couche | Impact |
|---|---|
| Base de données (tables, contraintes, migration) | Aucun, donc pas de migration. L'index sur l'emprunteur existe déjà (`backend/app/models/reservation.py:31`). |
| Modèle métier (règles, où elles sont vérifiées) | Lister les prêts d'un emprunteur. La liste actuelle se filtre seulement par objet (`backend/app/repositories/reservation.py:17-22`). |
| API (routes, codes de statut) | Une lecture des prêts de la personne connectée, avec l'objet et le prêteur. Le format actuel ne donne que le numéro de l'objet (`backend/app/schemas/reservation.py:25-34`). |
| Autorisation (qui a le droit de quoi) | Chacun voit seulement ses emprunts. L'identité vient du jeton ; un visiteur est refusé (`backend/app/routers/reservations.py:12`). |
| Frontend (écrans, formulaires) | Une page et un lien dans le menu, visible une fois connecté (`frontend/app/templates/base.html:14`). |
| Prérequis absents de l'existant | Aucun : la liste par emprunteur est l'objet même de la feature. |

### 6.2. Risques

- **Sécurité** : montrer les prêts d'un autre. L'emprunteur ne doit donc jamais être un paramètre de
  la demande. À noter : toute personne connectée peut déjà lister toutes les réservations
  (`backend/app/routers/reservations.py:30-37`). C'est un comportement antérieur, non modifié ici.
- **Données existantes** : aucune modification. Un prêt disparaît si son objet est supprimé
  (`backend/app/models/reservation.py:35-37`), donc l'historique peut être incomplet.
- **Performance** : lire l'objet et le prêteur de chaque prêt un par un multiplierait les requêtes.

### 6.3. Taille estimée

**S** : une lecture et une page, sans règle métier nouvelle ni migration.

## 7. Options et compromis

| Question | Option A | Option B | Décision et raison |
|---|---|---|---|
| Quels prêts afficher ? | Tous : un vrai historique, mais une liste plus longue. | Masquer les annulés ou les terminés : plus court, mais on ne retrouve pas tout. | **A** : tout l'historique, pour ne perdre aucun prêt de vue. |
| Où agir sur un prêt ? | Sur la page de l'objet, par un lien : rien à refaire, mais un clic de plus. | Directement dans la liste : plus rapide, mais il faut dupliquer les boutons et le formulaire. | **A** : la page de l'objet fait déjà tout. |

## 8. MVP et itérations suivantes

- **MVP** : US-01.
- **V2** : les prêts accordés, côté prêteur.
- **Plus tard / backlog** : filtres par état, pagination, rappels.

## 9. Questions ouvertes

Aucune ne bloque le plan.

- Quel objectif chiffré pour la part de prêts terminés qui reçoivent un avis ?
