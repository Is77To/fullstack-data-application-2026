# Fiche feature — Mes prêts accordés

**Statut** : validée
**Auteurs** : Is77To
**Date** : 2026-12-21

## 1. Le problème

- **Problème** : un prêteur ne sait pas qui a réservé ses objets. Il doit ouvrir chaque objet un par
  un, et il n'y voit même pas le nom de l'emprunteur.
- **Signal** : constat fait en utilisant le site, pas une enquête. La fiche « Mes emprunts » avait
  prévu ce côté prêteur pour sa V2.

## 2. L'hypothèse et la métrique

Si nous montrons à un prêteur tous les prêts de ses objets, alors il clôturera plus de prêts, ce qui
permettra plus d'avis.

- **Métrique** : la part des prêts dont la date de fin est passée et que le prêteur a clôturés.

## 3. Les utilisateurs concernés

- **Prêteur** : il veut savoir qui emprunte quoi, et quand.
- **Emprunteur** : il profite indirectement de prêts clôturés, donc d'avis possibles.

## 4. User stories et critères d'acceptation

### US-01 — Suivre les prêts de mes objets

En tant que prêteur, je veux voir les prêts de tous mes objets afin de savoir qui les a et quoi
clôturer.

```text
AC-01.1  Given une personne a réservé un de mes objets
         When  j'ouvre la liste de mes prêts
         Then  je vois ce prêt avec l'objet, le nom de l'emprunteur, les dates et l'état du prêt

AC-01.2  Given mes objets ont un prêt en cours, un prêt terminé et un prêt annulé
         When  j'ouvre la liste de mes prêts
         Then  les trois prêts sont affichés

AC-01.3  Given mes objets ont plusieurs prêts
         When  j'ouvre la liste de mes prêts
         Then  celui qui commence le plus tard est affiché en premier

AC-01.4  Given je ne suis pas connecté
         When  j'essaie de voir la liste de mes prêts
         Then  la demande est refusée car il faut être connecté

AC-01.5  Given une personne a réservé l'objet de quelqu'un d'autre
         When  j'ouvre la liste de mes prêts
         Then  ce prêt n'est pas affiché

AC-01.6  Given j'ai emprunté l'objet d'une autre personne
         When  j'ouvre la liste de mes prêts
         Then  mon emprunt n'est pas affiché

AC-01.7  Given aucun de mes objets n'a été réservé
         When  j'ouvre la liste de mes prêts
         Then  la liste est vide
```

## 5. Hors périmètre

- Clôturer ou annuler depuis la liste : on passe par la page de l'objet.
- L'email ou le téléphone de l'emprunteur.
- Rappels, filtres et pagination.

## 6. Évaluation technique

### 6.1. Impacts par couche

| Couche | Impact |
|---|---|
| Base de données (tables, contraintes, migration) | Aucun, donc pas de migration. Les index utiles existent (`backend/app/models/item.py:22`, `backend/app/models/reservation.py:30`). |
| Modèle métier (règles, où elles sont vérifiées) | Lister les prêts dont l'objet appartient à une personne. |
| API (routes, codes de statut) | Une lecture, sur le modèle de « Mes emprunts » (`backend/app/routers/reservations.py:42-50`). |
| Autorisation (qui a le droit de quoi) | Chacun voit seulement les prêts de ses objets. L'identité vient du jeton. |
| Frontend (écrans, formulaires) | Une page et un lien dans le menu. |
| Prérequis absents de l'existant | Aucun. |

### 6.2. Risques

- **Sécurité** : montrer l'email de l'emprunteur ou les prêts d'un autre prêteur.
- **Données existantes** : aucune modification.
- **Performance** : lire l'objet et l'emprunteur de chaque prêt un par un.

### 6.3. Taille estimée

**S** : une lecture et une page, sur un modèle qui existe.

## 7. Options et compromis

Pour ces trois dernières features, l'auteur a choisi les fonctionnalités et a demandé à l'agent de
prendre les options les plus simples. Elles sont soumises à sa relecture dans la pull request.

| Question | Option A | Option B | Décision et raison |
|---|---|---|---|
| Une page à part ou commune avec « Mes emprunts » ? | À part : un lien de plus dans le menu. | Commune : un seul lien, mais deux rôles mélangés. | **A** : prêter et emprunter sont deux besoins différents. |
| Que montre-t-on de l'emprunteur ? | Son nom affiché : suffit pour le reconnaître. | Son email : pratique pour le contacter, mais c'est une donnée personnelle. | **A** : l'email n'est jamais montré, comme pour les avis. |

## 8. MVP et itérations suivantes

- **MVP** : US-01.
- **V2** : clôturer depuis la liste.
- **Plus tard / backlog** : rappel quand la date de fin est passée.

## 9. Questions ouvertes

Aucune ne bloque le plan.
