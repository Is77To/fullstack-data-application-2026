# Fiche feature — Recherche d'un objet disponible

**Statut** : validée
**Auteurs** : Is77To
**Date** : 2026-12-21

## 1. Le problème

- **Problème** : un emprunteur ne sait pas quels objets sont libres aux dates qui l'intéressent. Il
  découvre qu'un objet est pris seulement en essayant de le réserver, puis recommence avec un autre.
- **Signal** : constat fait en utilisant le site, pas une enquête. La liste des objets n'a aucun champ
  de recherche, et un créneau pris n'est signalé qu'après l'envoi de la réservation.

## 2. L'hypothèse et la métrique

Si nous permettons de chercher les objets libres sur un créneau, alors les emprunteurs réserveront
avec moins d'essais refusés.

- **Métrique** : la part des demandes de réservation refusées car le créneau est déjà pris, avant et
  après la mise en ligne.

## 3. Les utilisateurs concernés

- **Emprunteur** : il veut voir seulement les objets qu'il peut vraiment réserver à ses dates.
- **Visiteur sans compte** : il veut savoir si le site a ce qu'il cherche avant de s'inscrire.

## 4. User stories et critères d'acceptation

Un objet est « libre » sur un créneau si son propriétaire le propose et si aucun prêt en cours ne
chevauche ce créneau.

### US-01 — Chercher un objet

En tant qu'emprunteur, je veux chercher par dates et par mot du titre afin de ne voir que les objets
que je peux réserver.

```text
AC-01.1  Given un objet a un prêt en cours qui chevauche mes dates
         When  je cherche à ces dates
         Then  cet objet n'est pas proposé

AC-01.2  Given un objet n'a aucun prêt à mes dates
         When  je cherche à ces dates
         Then  cet objet est proposé

AC-01.3  Given le prêt d'un objet se termine le jour où mon créneau commence
         When  je cherche à mes dates
         Then  cet objet est proposé

AC-01.4  Given le seul prêt d'un objet à mes dates est annulé ou terminé
         When  je cherche à ces dates
         Then  cet objet est proposé

AC-01.5  Given un propriétaire a marqué son objet indisponible
         When  je cherche à des dates où il n'a aucun prêt
         Then  cet objet n'est pas proposé

AC-01.6  Given plusieurs objets sont libres à mes dates
         When  je cherche un mot du titre à ces dates
         Then  seuls les objets libres dont le titre contient ce mot sont proposés

AC-01.7  Given je ne donne pas de dates
         When  je cherche un mot du titre
         Then  tous les objets dont le titre contient ce mot sont affichés

AC-01.8  Given je ne donne ni dates ni mot
         When  j'affiche la liste
         Then  tous les objets sont affichés, comme aujourd'hui

AC-01.9  Given je ne suis pas connecté
         When  je cherche un objet
         Then  j'obtiens les mêmes résultats qu'une personne connectée

AC-01.10 Given je suis connecté et mon propre objet est libre à ces dates
         When  je cherche à ces dates
         Then  mon objet est proposé comme les autres

AC-01.11 Given je ne donne qu'une seule des deux dates
         When  je lance la recherche
         Then  la recherche est refusée car il faut les deux dates

AC-01.12 Given ma date de fin n'est pas après ma date de début
         When  je lance la recherche
         Then  la recherche est refusée car le créneau est invalide

AC-01.13 Given le mot cherché contient un caractère illisible ou dépasse 120 caractères
         When  je lance la recherche
         Then  la recherche est refusée car le mot est invalide

AC-01.14 Given un seul objet a le signe % dans son titre
         When  je cherche « % »
         Then  seul cet objet est affiché
```

## 5. Hors périmètre

- Recherche dans la description, par prix, par lieu ou par note du prêteur.
- Tri des résultats et pagination.
- Calendrier des disponibilités d'un objet.
- Blocage des dates passées : la réservation les accepte aussi aujourd'hui.

## 6. Évaluation technique

### 6.1. Impacts par couche

| Couche | Impact |
|---|---|
| Base de données (tables, contraintes, migration) | Aucun, donc pas de migration. L'index sur l'objet réservé existe déjà (`backend/app/models/reservation.py:30`). |
| Modèle métier (règles, où elles sont vérifiées) | La règle de chevauchement doit être la même que pour réserver (`backend/app/repositories/reservation.py:24-31`), sinon un objet proposé pourrait être refusé ensuite. |
| API (routes, codes de statut) | Deux dates facultatives de plus sur la liste des objets, qui filtre déjà par titre et par disponibilité (`backend/app/routers/items.py:19-27`). |
| Autorisation (qui a le droit de quoi) | Aucune : la liste est publique et le reste. |
| Frontend (écrans, formulaires) | Un formulaire sur la liste des objets, qui n'en a pas (`frontend/app/templates/items/list.html:5-8`). |
| Prérequis absents de l'existant | Aucun écran n'utilise la recherche par titre : le client ne transmet pas le mot (`frontend/app/api_client.py:72-73`). |

### 6.2. Risques

- **Sécurité** : la recherche par titre est publique et contrôle mal le mot reçu
  (`backend/app/routers/items.py:24`). Un caractère nul provoque une erreur du serveur, et `%` est
  compris comme « n'importe quoi » (`backend/app/repositories/item.py:25`). Les deux ont été
  reproduits ; AC-01.13 et AC-01.14 les corrigent.
- **Données existantes** : aucune modification.
- **Performance** : vérifier les prêts objet par objet multiplierait les requêtes : le filtre doit se
  faire en une seule. La page n'affiche que 20 objets (`frontend/app/api_client.py:72`), donc des
  résultats pourraient manquer sans prévenir.

### 6.3. Taille estimée

**S** : un filtre de plus sur une liste existante et un formulaire. Le point délicat est de garder la
même règle de chevauchement que la réservation.

## 7. Options et compromis

| Question | Option A | Option B | Décision et raison |
|---|---|---|---|
| Sur quoi porte la recherche ? | Dates et mot du titre, facultatifs : plus utile, un peu plus de cas à tester. | Dates seulement : plus court, mais on ne peut pas chercher « perceuse » sur un créneau. | **A** : les deux se combinent, et la recherche par titre existe déjà dans l'API. |
| Affiche-t-on ses propres objets ? | Oui : même résultat pour tous, mais l'emprunteur voit des objets qu'il possède. | Non : plus ciblé, mais le résultat dépend de la connexion. | **A** : la recherche reste publique et simple à expliquer. |
| Combien de résultats afficher ? | 100, le maximum accepté par l'API : peu de risque d'en manquer. | 20, comme aujourd'hui : page plus courte, mais des objets peuvent être cachés. | **A** : 100, pour ne pas cacher d'objet sans prévenir. |

## 8. MVP et itérations suivantes

- **MVP** : US-01.
- **V2** : pagination et tri.
- **Plus tard / backlog** : filtres par prix et par note du prêteur, calendrier de l'objet.

## 9. Questions ouvertes

Aucune ne bloque le plan.

- Quel objectif chiffré pour la baisse des réservations refusées ? Les refus ne sont pas enregistrés
  aujourd'hui : la métrique demanderait de les compter.
