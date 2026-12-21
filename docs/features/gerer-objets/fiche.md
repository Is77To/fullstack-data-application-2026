# Fiche feature — Gérer mes objets

**Statut** : validée
**Auteurs** : Is77To
**Date** : 2026-12-21

## 1. Le problème

- **Problème** : un prêteur ne peut plus rien changer après avoir publié un objet. Une faute, un tarif
  à revoir ou un objet cassé restent en ligne.
- **Signal** : constat fait en utilisant le site, pas une enquête. L'API permet déjà de modifier et de
  supprimer un objet, mais aucun écran ne le propose.

## 2. L'hypothèse et la métrique

Si nous permettons à un prêteur de modifier ou de retirer ses objets, alors les annonces resteront à
jour.

- **Métrique** : la part des objets modifiés ou retirés au moins une fois par leur propriétaire.

## 3. Les utilisateurs concernés

- **Prêteur** : il veut corriger ou retirer son annonce.
- **Emprunteur** : il veut que l'objet qu'il a réservé ne disparaisse pas.

## 4. User stories et critères d'acceptation

### US-01 — Modifier mon objet

En tant que prêteur, je veux modifier mon objet afin de garder une annonce exacte.

```text
AC-01.1  Given je suis connecté et l'objet m'appartient
         When  je change son titre, sa description, son tarif ou sa disponibilité
         Then  l'annonce affiche les nouvelles valeurs

AC-01.2  Given je ne suis pas connecté
         When  j'essaie de modifier un objet
         Then  la demande est refusée car il faut être connecté

AC-01.3  Given l'objet appartient à une autre personne
         When  j'essaie de le modifier
         Then  la demande est refusée car je n'en suis pas le propriétaire

AC-01.4  Given l'objet n'existe pas
         When  j'essaie de le modifier
         Then  la demande est refusée car l'objet est introuvable

AC-01.5  Given l'objet m'appartient
         When  je donne une valeur vide, trop courte, négative ou illisible
         Then  la demande est refusée car la valeur est invalide
```

### US-02 — Supprimer mon objet

En tant que prêteur, je veux supprimer mon objet afin de ne plus le proposer.

```text
AC-02.1  Given je suis connecté, l'objet m'appartient et aucun prêt n'est en cours
         When  je le supprime
         Then  il n'est plus affiché

AC-02.2  Given je ne suis pas connecté
         When  j'essaie de supprimer un objet
         Then  la demande est refusée car il faut être connecté

AC-02.3  Given l'objet appartient à une autre personne
         When  j'essaie de le supprimer
         Then  la demande est refusée car je n'en suis pas le propriétaire

AC-02.4  Given l'objet n'existe pas
         When  j'essaie de le supprimer
         Then  la demande est refusée car l'objet est introuvable

AC-02.5  Given mon objet a un prêt en cours
         When  j'essaie de le supprimer
         Then  la demande est refusée car un prêt est en cours
```

## 5. Hors périmètre

- Une page « Mes objets ».
- Photos, catégories et historique des modifications.
- Conserver les avis d'un objet supprimé.

## 6. Évaluation technique

### 6.1. Impacts par couche

| Couche | Impact |
|---|---|
| Base de données (tables, contraintes, migration) | Aucun, donc pas de migration. |
| Modèle métier (règles, où elles sont vérifiées) | Refuser la suppression pendant un prêt : aujourd'hui, elle est acceptée et efface le prêt (`backend/app/services/item.py:69-70`). |
| API (routes, codes de statut) | Les routes existent (`backend/app/routers/items.py:29-49`). |
| Autorisation (qui a le droit de quoi) | Déjà en place : le propriétaire seul (`backend/app/services/item.py:39-43`). |
| Frontend (écrans, formulaires) | Un formulaire de modification, une page de confirmation et deux liens. |
| Prérequis absents de l'existant | Un contrôle correct des saisies : une valeur vide ou un caractère nul provoque une erreur du serveur (`backend/app/schemas/item.py:49-53`). |

### 6.2. Risques

- **Sécurité** : modifier l'objet d'un autre ; l'API reste seule juge.
- **Données existantes** : supprimer un objet efface ses prêts passés et leurs avis. La page de
  confirmation le dit.
- **Performance** : aucun.

### 6.3. Taille estimée

**S** : les routes existent ; il manque les écrans et deux contrôles.

## 7. Options et compromis

Pour ces trois dernières features, l'auteur a choisi les fonctionnalités et a demandé à l'agent de
prendre les options les plus simples. Elles sont soumises à sa relecture dans la pull request.

| Question | Option A | Option B | Décision et raison |
|---|---|---|---|
| Peut-on supprimer un objet pendant un prêt ? | Non : le prêteur doit d'abord clôturer ou annuler. | Oui : plus simple, mais le prêt de l'emprunteur disparaît sans explication. | **A** : l'emprunteur compte sur ce prêt. |
| Comment confirmer une suppression ? | Une page de confirmation : une étape de plus. | Aucune confirmation : un clic de trop efface tout. | **A** : la suppression est définitive. |

## 8. MVP et itérations suivantes

- **MVP** : US-01 et US-02.
- **V2** : une page « Mes objets ».
- **Plus tard / backlog** : photos, archivage à la place de la suppression.

## 9. Questions ouvertes

Aucune ne bloque le plan.
