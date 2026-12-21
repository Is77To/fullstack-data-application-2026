# Fiche feature — Coût total d'un prêt

**Statut** : validée
**Auteurs** : Is77To
**Date** : 2026-12-21

## 1. Le problème

- **Problème** : un emprunteur ne sait pas combien un prêt va lui coûter. Le site n'affiche que le
  tarif par jour, et il doit compter les jours lui-même.
- **Signal** : constat fait en utilisant le site, pas une enquête.

## 2. L'hypothèse et la métrique

Si nous affichons le coût de chaque prêt, alors les emprunteurs annuleront moins de prêts après
coup.

- **Métrique** : la part des prêts annulés, avant et après la mise en ligne.

## 3. Les utilisateurs concernés

- **Emprunteur** : il veut connaître son coût sans calculer.

## 4. User stories et critères d'acceptation

### US-01 — Connaître le coût de mes emprunts

En tant qu'emprunteur, je veux voir le coût de chaque emprunt afin de suivre mon budget.

```text
AC-01.1  Given j'ai réservé un objet à 8,50 € par jour, du 10 au 12
         When  j'ouvre la liste de mes emprunts
         Then  le coût affiché est de 17 €, soit deux jours

AC-01.2  Given j'ai réservé un objet du 10 au 11
         When  j'ouvre la liste de mes emprunts
         Then  le coût affiché est celui d'un jour

AC-01.3  Given j'ai réservé un objet à 0,10 € par jour pendant trois jours
         When  j'ouvre la liste de mes emprunts
         Then  le coût affiché est exactement de 0,30 €

AC-01.4  Given mon prêt est annulé
         When  j'ouvre la liste de mes emprunts
         Then  aucun coût n'est affiché pour ce prêt

AC-01.5  Given le prêteur a changé son tarif après ma réservation
         When  j'ouvre la liste de mes emprunts
         Then  le coût est calculé avec le tarif actuel

AC-01.6  Given je ne suis pas connecté
         When  j'essaie de voir le coût d'un emprunt
         Then  la demande est refusée car il faut être connecté
```

## 5. Hors périmètre

- Le paiement en ligne, les remises, les cautions et les frais.
- Garder le tarif du jour de la réservation (voir section 7).
- Le coût dans la liste du prêteur et le total de tous les prêts.

## 6. Évaluation technique

### 6.1. Impacts par couche

| Couche | Impact |
|---|---|
| Base de données (tables, contraintes, migration) | Aucun : le coût est calculé, pas enregistré. |
| Modèle métier (règles, où elles sont vérifiées) | Nombre de jours multiplié par le tarif. Le jour de fin n'est pas compté, comme pour les créneaux (`backend/app/models/reservation.py:25`). |
| API (routes, codes de statut) | Une donnée de plus dans la liste des emprunts (`backend/app/schemas/reservation.py:47-48`). |
| Autorisation (qui a le droit de quoi) | Inchangée : chacun voit ses emprunts. |
| Frontend (écrans, formulaires) | Une colonne dans « Mes emprunts ». |
| Prérequis absents de l'existant | Le tarif au moment de la réservation n'est pas enregistré (`backend/app/models/reservation.py:34-41`). |

### 6.2. Risques

- **Sécurité** : aucun nouvel accès.
- **Données existantes** : aucune modification. Si le prêteur change son tarif, le coût affiché change
  aussi : la page parle donc de coût « estimé ».
- **Performance** : aucune requête de plus, l'objet est déjà lu avec le prêt.

### 6.3. Taille estimée

**S** : un calcul et une colonne.

## 7. Options et compromis

Pour ces trois dernières features, l'auteur a choisi les fonctionnalités et a demandé à l'agent de
prendre les options les plus simples. Elles sont soumises à sa relecture dans la pull request.

| Question | Option A | Option B | Décision et raison |
|---|---|---|---|
| Quel tarif utiliser ? | Le tarif actuel : aucun changement en base, mais le coût peut changer après la réservation. | Celui de la réservation : exact, mais il faut une nouvelle colonne et une migration. | **A** : l'auteur a choisi une version sans changement de la base. Le mot « estimé » évite de promettre un prix. |
| Où faire le calcul ? | Dans le backend : une seule règle, testée. | Dans la page : rapide, mais une règle métier sortirait du backend. | **A** : le frontend ne décide d'aucune règle. |

## 8. MVP et itérations suivantes

- **MVP** : US-01.
- **V2** : enregistrer le tarif au moment de la réservation.
- **Plus tard / backlog** : coût affiché avant de réserver, total par mois.

## 9. Questions ouvertes

Aucune ne bloque le plan.

- Un prêt rendu plus tôt doit-il coûter moins cher ? Le coût porte aujourd'hui sur les dates réservées.
