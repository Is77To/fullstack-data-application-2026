# Fiche feature — Avis sur les prêteurs

**Statut** : validée
**Auteurs** : Is77To
**Date** : 2026-12-21

## 1. Le problème

- **Problème** : un emprunteur hésite à réserver du matériel chez un prêteur qu'il ne connaît pas,
  car rien ne lui permet de savoir comment se sont passés les prêts précédents. De son côté, un
  prêteur sérieux n'a aucun moyen de le montrer.
- **Signal** : dans une enquête auprès des utilisateurs de GearShare, six sur dix disent hésiter à
  emprunter à quelqu'un qu'ils ne connaissent pas. Plusieurs prêteurs regrettent de ne pas pouvoir
  « se faire une réputation ». Ce sont des déclarations : la taille et la date de l'enquête ne sont
  pas connues (voir section 9).

## 2. L'hypothèse et la métrique

Si nous montrons, au moment de réserver, les notes et les commentaires que d'anciens emprunteurs ont
laissés sur le prêteur, alors les emprunteurs réserveront plus souvent chez des prêteurs
qu'ils ne connaissent pas.

- **Métrique** : la part des réservations faites chez un prêteur à qui l'emprunteur n'avait encore
  jamais emprunté, comparée avant et après la mise en ligne. L'objectif chiffré, le délai et le
  seuil d'échec restent à fixer (section 9).

## 3. Les utilisateurs concernés

- **Emprunteur** (prioritaire) : il veut savoir si un prêteur inconnu est fiable avant de réserver,
  en s'appuyant sur l'expérience d'autres emprunteurs.
- **Prêteur** : il veut que ses prêts réussis se voient et construisent sa réputation.
- **Visiteur sans compte** : il consulte la réputation d'un prêteur sans devoir s'inscrire.

## 4. User stories et critères d'acceptation

Un prêt est dit « terminé » quand le prêteur l'a clôturé (US-02). Tant qu'il ne l'a pas fait, un
prêt non annulé est « en cours », même si sa date de fin est passée.

### US-01 — Laisser un avis après un prêt

En tant qu'emprunteur, je veux noter un prêteur après un prêt terminé, avec un commentaire si je le
souhaite, afin de partager mon expérience avec les prochains emprunteurs.

```text
AC-01.1  Given je suis connecté et j'ai emprunté du matériel dont le prêt est terminé
         When  je donne une note de 1 à 5 sans commentaire
         Then  mon avis est enregistré

AC-01.2  Given je suis connecté et j'ai emprunté du matériel dont le prêt est terminé
         When  je donne une note de 1 à 5 avec un commentaire
         Then  mon commentaire est enregistré avec ma note

AC-01.3  Given j'ai déjà donné un avis sur un premier prêt d'un prêteur
         When  je donne un avis sur un autre prêt terminé du même prêteur
         Then  ce second avis est enregistré

AC-01.4  Given je ne suis pas connecté
         When  j'essaie de laisser un avis
         Then  la demande est refusée car il faut être connecté

AC-01.5  Given je suis connecté et le prêt a été fait par une autre personne
         When  j'essaie de laisser un avis sur ce prêt
         Then  la demande est refusée car je ne suis pas l'emprunteur

AC-01.6  Given je suis connecté
         When  j'essaie de laisser un avis sur un prêt qui n'existe pas
         Then  la demande est refusée car le prêt est introuvable

AC-01.7  Given je suis l'emprunteur d'un prêt que le prêteur n'a pas encore clôturé
         When  j'essaie de laisser un avis sur ce prêt
         Then  la demande est refusée car le prêt n'est pas terminé

AC-01.8  Given j'ai déjà laissé un avis sur ce prêt
         When  j'essaie d'en laisser un second sur le même prêt
         Then  la demande est refusée car un avis existe déjà pour ce prêt

AC-01.9  Given je suis l'emprunteur d'un prêt terminé
         When  j'envoie un avis sans note
         Then  la demande est refusée car la note est obligatoire

AC-01.10 Given je suis l'emprunteur d'un prêt terminé
         When  j'envoie une note qui n'est pas un nombre entier de 1 à 5
         Then  la demande est refusée car la note est invalide

AC-01.11 Given je suis l'emprunteur d'un prêt terminé
         When  j'envoie un commentaire de plus de 1 000 caractères
         Then  la demande est refusée car le commentaire est trop long

AC-01.12 Given je suis l'emprunteur d'un prêt annulé
         When  j'essaie de laisser un avis sur ce prêt
         Then  la demande est refusée car le prêt a été annulé

AC-01.13 Given j'ai réservé mon propre matériel et ce prêt est terminé
         When  j'essaie de laisser un avis sur ce prêt
         Then  la demande est refusée car je ne peux pas me noter moi-même
```

### US-02 — Clôturer un prêt

En tant que prêteur, je veux clôturer un prêt quand mon matériel m'a été rendu afin que l'emprunteur
puisse laisser un avis qui construira ma réputation.

```text
AC-02.1  Given je suis connecté et un prêt de mon matériel est en cours
         When  je clôture ce prêt
         Then  le prêt est terminé

AC-02.2  Given je ne suis pas connecté
         When  j'essaie de clôturer un prêt
         Then  la demande est refusée car il faut être connecté

AC-02.3  Given je suis connecté et le matériel prêté ne m'appartient pas
         When  j'essaie de clôturer ce prêt
         Then  la demande est refusée car je ne suis pas le propriétaire du matériel

AC-02.4  Given je suis connecté
         When  j'essaie de clôturer un prêt qui n'existe pas
         Then  la demande est refusée car le prêt est introuvable

AC-02.5  Given un prêt de mon matériel a été annulé
         When  j'essaie de le clôturer
         Then  la demande est refusée car le prêt a été annulé

AC-02.6  Given un prêt de mon matériel est déjà terminé
         When  j'essaie de le clôturer à nouveau
         Then  la demande est refusée car le prêt est déjà terminé

AC-02.7  Given un prêt de mon matériel est en cours et sa date de fin n'est pas passée
         When  je le clôture
         Then  le prêt est terminé
```

### US-03 — Voir la réputation du prêteur avant de réserver

En tant qu'emprunteur, je veux voir sur la page d'un objet la note moyenne du prêteur, son nombre
d'avis et les commentaires reçus afin de décider si je lui fais confiance.

```text
AC-03.1  Given un prêteur a reçu deux avis, notés 4 et 5
         When  je consulte la page d'un de ses objets
         Then  je vois une note moyenne de 4,5 pour ce prêteur

AC-03.2  Given un prêteur a reçu deux avis
         When  je consulte la page d'un de ses objets
         Then  je vois que sa note repose sur 2 avis

AC-03.3  Given un prêteur a reçu un avis pour chacun de ses deux objets
         When  je consulte la page de l'un des deux
         Then  les deux avis sont pris en compte dans sa réputation

AC-03.4  Given un prêteur a reçu des avis et je n'ai pas de compte
         When  je consulte la page d'un de ses objets
         Then  je vois la même réputation qu'une personne connectée

AC-03.5  Given un prêteur n'a reçu aucun avis
         When  je consulte la page d'un de ses objets
         Then  je vois la mention « aucun avis » à la place d'une note

AC-03.6  Given un objet n'existe pas
         When  j'essaie de consulter sa page pour voir la réputation du prêteur
         Then  la page est annoncée comme introuvable

AC-03.7  Given un emprunteur a laissé un commentaire sur un prêteur
         When  je consulte la page d'un objet de ce prêteur
         Then  je peux lire ce commentaire

AC-03.8  Given un emprunteur a laissé un commentaire sur un prêteur
         When  je consulte la page d'un objet de ce prêteur
         Then  je vois le nom affiché de l'auteur, jamais son adresse email

AC-03.9  Given un prêteur a reçu plusieurs commentaires à des moments différents
         When  je consulte la page d'un de ses objets
         Then  les commentaires sont présentés du plus récent au plus ancien
```

## 5. Hors périmètre

Ce que cette version ne fait **pas**, volontairement :

- l'avis du prêteur sur l'emprunteur (envisagé plus tard) ;
- la réponse du prêteur à un avis ;
- le signalement et la modération des avis abusifs ;
- la note de l'objet lui-même : l'avis porte sur la personne qui prête ;
- le tri ou le filtre des annonces selon la note ;
- les notifications ou rappels pour laisser un avis ;
- les photos dans les avis ;
- les badges, du type « prêteur de confiance » ;
- la modification d'un avis par son auteur (envisagée plus tard) ;
- la suppression d'un avis par son auteur ;
- une page consacrée au prêteur.

## 6. Évaluation technique

### 6.1. Impacts par couche

| Couche | Impact |
|---|---|
| Base de données (tables, contraintes, migration) | Une nouvelle table pour les avis, liée au prêt, et une nouvelle migration après la seule existante (`backend/alembic/versions/d4239d88cabe_schema_initial.py:15`). Les règles « un avis par prêt » et « note de 1 à 5 » doivent aussi exister en base. La clôture ne demande pas de nouvelle colonne : le statut « terminée » est déjà autorisé (`backend/app/models/reservation.py:19`). |
| Modèle métier (règles, où elles sont vérifiées) | Un nouveau service vérifie que le prêt existe, que la personne en est l'emprunteur sans être le propriétaire du matériel, que le prêt est terminé et qu'il n'a pas déjà d'avis. La clôture s'ajoute au service des réservations, à côté de l'annulation (`backend/app/services/reservation.py:51-62`). L'emprunteur, l'objet et le statut sont déjà connus (`backend/app/models/reservation.py:34-40`), ainsi que le prêteur via l'objet (`backend/app/models/item.py:26`). |
| API (routes, codes de statut) | De quoi créer un avis, clôturer un prêt, et lire la réputation et les commentaires du prêteur. La modification d'une réservation n'accepte aujourd'hui que l'annulation (`backend/app/schemas/reservation.py:21-22`, `backend/app/routers/reservations.py:45-52`). Les exceptions existantes couvrent les refus 403, 404 et 409 (`backend/app/main.py:12-17`). |
| Autorisation (qui a le droit de quoi) | Créer un avis : l'emprunteur du prêt. Clôturer : le propriétaire du matériel seulement, alors que l'annulation est aussi ouverte à l'emprunteur (`backend/app/services/reservation.py:55`). Lire la réputation : tout le monde, comme la page d'un objet (`backend/app/routers/items.py:30-32`). L'identité vient du jeton (`backend/app/api/deps.py:46-59`). |
| Frontend (écrans, formulaires) | La page de l'objet affiche la réputation près du nom du propriétaire (`frontend/app/templates/items/detail.html:26`). Il faut aussi la liste des commentaires, un formulaire d'avis, un bouton de clôture et de nouveaux appels dans le client (`frontend/app/api_client.py:78-102`). |
| Prérequis absents de l'existant | Voir la liste ci-dessous. |

**Prérequis absents de l'existant :**

- **Fin d'un prêt** : le statut « terminée » est autorisé en base
  (`backend/app/models/reservation.py:19`), mais rien ne l'attribue. La seule modification possible
  est l'annulation (`backend/app/schemas/reservation.py:21-22`). US-02 comble ce manque, et US-01 en
  dépend.
- **Accès à ses propres prêts** : aucun écran ne liste les prêts de la personne connectée. La liste
  existante se filtre par objet, pas par emprunteur (`backend/app/routers/reservations.py:30-37`).
- **Identité côté frontend** : l'API sait dire qui est connecté (`backend/app/routers/auth.py:41-43`),
  mais le client du frontend n'appelle pas cette route (`frontend/app/api_client.py:54-65`). La page
  ne peut donc pas savoir à qui proposer le formulaire d'avis ou le bouton de clôture. Le bouton
  « Annuler » s'affiche d'ailleurs sur toutes les réservations actives
  (`frontend/app/templates/items/detail.html:46`).
- **Date de création d'une réservation** : elle n'est pas enregistrée
  (`backend/app/models/reservation.py:33-40`). La métrique de la section 2 ne peut donc pas comparer
  un « avant » et un « après » en l'état.

### 6.2. Risques

- **Sécurité** :
  - *Réservation dans le passé* : seul l'ordre des dates est contrôlé
    (`backend/app/schemas/reservation.py:14-18`), et le service n'ajoute pas de contrôle
    (`backend/app/services/reservation.py:30-49`). Un faux avis reste possible, mais seulement si le
    prêteur accepte de clôturer le faux prêt.
  - *Auto-évaluation* : rien n'interdit de réserver son propre matériel
    (`backend/app/services/reservation.py:30-39`), puis de clôturer
    ce prêt. Le refus de l'avis (AC-01.13) est donc nécessaire.
  - *Avis bloqué par le prêteur* : un prêteur qui craint une mauvaise note peut ne jamais clôturer le
    prêt, ou l'annuler, ce qui empêche l'avis. La réputation affichée peut donc être trop flatteuse.
  - *Contenu* : les commentaires sont publics et sans modération : un commentaire abusif ne peut
    pas être retiré par l'application.
- **Données existantes** :
  - Supprimer un objet supprime ses réservations (`backend/app/models/reservation.py:34-36`,
    `backend/app/models/item.py:38-40`). Les avis disparaîtront avec elles : un prêteur
    peut effacer ainsi ses mauvaises notes. Ce risque est accepté pour la V1 (section 7).
  - Les réservations passées déjà en base sont actives ou annulées, jamais terminées : aucune ne
    donnera droit à un avis tant que le prêteur ne l'aura pas clôturée.
- **Performance** : la moyenne, calculée à la lecture, porte sur tous les objets du prêteur. La liste et le détail des objets
  partagent le même format de réponse (`backend/app/routers/items.py:19` et `:30`) : y ajouter la
  réputation sans précaution déclencherait un calcul par objet affiché dans la liste.

### 6.3. Taille estimée

**M** : une table, un service et un formulaire nouveaux, sur une architecture et des droits d'accès
déjà en place. La clôture s'appuie sur un statut déjà prévu en base, ce qui limite son coût. La taille
vient surtout des prérequis (savoir qui est connecté, retrouver ses propres prêts). Elle passerait à L
avec une page prêteur ou de la modération.

## 7. Options et compromis

| Question | Option A | Option B | Décision et raison |
|---|---|---|---|
| Quand un prêt est-il terminé ? | Quand sa date de fin est passée : aucune étape à créer, mais rien ne prouve que le prêt a eu lieu. | Quand le prêteur confirme le retour : plus fiable, mais il faut un nouvel écran, et un prêteur mécontent peut bloquer l'avis. | **B** : la clôture est une action explicite, simple à tester, et seul le prêteur sait si le matériel est revenu. |
| La moyenne est-elle calculée ou stockée ? | Calculée à chaque lecture : toujours juste, mais un calcul à chaque affichage. | Stockée et mise à jour à chaque avis : lecture plus rapide, mais elle peut se désynchroniser, par exemple quand un objet est supprimé. | **A** : il y a peu d'avis, donc le calcul coûte peu, et la moyenne ne peut jamais être fausse. |
| La moyenne est-elle celle de l'objet ou du prêteur ? | De l'objet : renseigne sur le matériel, mais repart de zéro à chaque nouvelle annonce. | Du prêteur, affichée sur l'annonce : une réputation commune à tous ses objets, mais elle ne dit rien de l'état d'un objet précis. | **B** : du prêteur, car l'hésitation porte sur la personne. |
| Le commentaire est-il affiché ? | Le garder sans l'afficher : MVP léger, mais on demande un texte que les autres ne liront pas. | L'afficher sur la page de l'objet : répond mieux au besoin de lire l'expérience des autres, mais expose à des contenus abusifs sans modération. Une variante est de le retirer du MVP. | **B** : l'afficher, sinon on demande un texte que personne ne lit. |
| Peut-on laisser un avis sur un prêt annulé ? | Non : seuls les prêts maintenus comptent, mais une annulation de dernière minute par le prêteur reste invisible. | Oui : l'annulation peut être signalée, mais on note un prêt qui n'a pas eu lieu. | **A** : le prêt n'a pas eu lieu, il n'y a donc rien à noter. |
| Comment empêcher un prêteur de se noter ? | Refuser l'avis sur son propre matériel : règle limitée à cette feature. | Refuser la réservation de son propre matériel : règle le problème à la source, mais change une fonction existante. | **A** : refuser l'avis. La clôture ne suffit pas, car un prêteur peut réserver son objet, clôturer, puis se noter. |
| Que faire des réservations à des dates passées ? | Interdire d'en créer : ferme le contournement, mais change une fonction existante. | Ne rien changer : aucun travail, mais de faux avis restent possibles si le prêteur est complice. | **B** : ne rien changer, car la clôture limite déjà les faux avis. |
| Que deviennent les avis si l'objet est supprimé ? | Ils disparaissent avec le prêt : simple, mais le prêteur peut effacer ses mauvaises notes. | Ils sont conservés : réputation fiable, mais il faut garder le lien avec le prêteur ou empêcher la suppression. | **A** : les avis disparaissent avec l'objet, risque accepté pour la V1. |
| Où laisser son avis ? | Sur la page de l'objet : écran existant, mais il faut y reconnaître ses propres prêts. | Sur une page « Mes emprunts » : plus facile à trouver, mais c'est un écran de plus. | **A** : sur la page de l'objet, qui existe déjà. |
| Le prêteur peut-il clôturer avant la date de fin ? | Oui, sans contrôle de date : simple, et le créneau restant redevient réservable, mais un prêt pas encore commencé peut aussi être clôturé. | Non, seulement après la date de fin : plus strict, mais un retour anticipé reste bloqué. | **A** : un retour anticipé est normal et doit libérer le créneau. |
| Quelle longueur maximale pour un commentaire ? | 1 000 caractères : de quoi raconter un prêt, sans envahir la page. | Aucune limite : plus libre, mais expose à des textes démesurés. | **A** : 1 000 caractères suffisent pour un avis. |
| Que montre-t-on de l'auteur d'un commentaire ? | Son nom affiché : l'avis est plus crédible, mais il n'est pas anonyme. | Rien : l'auteur est protégé, mais l'avis paraît moins crédible. | **A** : un avis signé inspire plus confiance. L'email n'est jamais montré. |
| Combien de commentaires affiche-t-on ? | Les 20 plus récents : la page reste courte, mais les anciens ne se voient plus. | Tous : complet, mais la page grossit sans fin. | **A** : les avis récents sont les plus utiles. La moyenne et le nombre d'avis portent, eux, sur tous les avis. |
| Avec quelle précision affiche-t-on la moyenne ? | Une décimale : lisible. | Deux décimales ou plus : précision trompeuse avec peu d'avis. | **A** : une décimale (4,5) suffit pour comparer. |
| Un avis peut-il être laissé longtemps après la clôture ? | Oui, sans limite : aucune règle à ajouter. | Non, délai limité : avis plus frais, mais une règle et un refus de plus. | **A** : aucune limite pour la V1, la mesure dira si c'est un problème. |

## 8. MVP et itérations suivantes

- **MVP** : US-01 (laisser un avis), US-02 (clôturer un prêt) et US-03 (voir la réputation avant de
  réserver). Les trois sont nécessaires : sans clôture, aucun avis n'est possible.
- **V2** : modification d'un avis par son auteur.
- **Plus tard / backlog** : avis du prêteur sur l'emprunteur, réponse du prêteur, signalement et
  modération, tri des annonces par note, rappels, page prêteur.

## 9. Questions ouvertes

Aucune ne bloque le plan d'implémentation.

- Enquête : combien de personnes ont répondu, et quand ? Existe-t-il un signal autre que déclaratif ?
- De quoi les emprunteurs ont-ils peur concrètement, et renoncent-ils vraiment à réserver ?
- Métrique : quel objectif chiffré, dans quel délai, et quel résultat ferait abandonner l'idée ?
- Que faire si le prêteur ne clôture jamais le prêt ?
