---
name: fiche-feature
description: Rédige la fiche (PRD courte) d'une nouvelle fonctionnalité de GearShare dans
  docs/features/<nom>/fiche.md. À utiliser dès qu'on veut ajouter une feature et qu'on demande
  de la cadrer, la spécifier, écrire sa spec ou sa PRD, ses user stories ou ses critères
  d'acceptation (ex. « on va ajouter des avis, écris-moi la spec »), avant tout plan ou tout code.
  Pas pour le plan d'implémentation ni pour coder.
---

# Rédiger une fiche feature

Tu produis le **quoi** et le **pourquoi**, jamais le **comment**. Tu ne modifies qu'un seul
fichier : `docs/features/<nom>/fiche.md`. Aucun code, aucune migration, aucun plan.

## Procédure

1. **Ne rédige rien tout de suite.** Pose d'abord des questions, une série à la fois (3 à 5
   questions), et attends les réponses avant la série suivante :
   1. le problème et le signal qui le révèle, l'hypothèse et sa métrique ;
   2. les utilisateurs concernés et ce que chacun cherche ;
   3. les cas de refus : non connecté, pas le droit, ressource absente, doublon, donnée invalide,
      mauvais état (ex. prêt pas terminé) ;
   4. ce qui est hors périmètre, y compris ce qui serait tentant d'ajouter « pour bien faire ».

   Si on te donne une solution (« il faut des notes »), demande quel problème elle résout.
   Propose un nom de dossier court en kebab-case (ex. `avis`) et fais-le confirmer.

2. **Lis le code concerné** (`backend/app/models/`, `services/`, `routers/`, `schemas/`, la
   dernière migration dans `backend/alembic/versions/`, et les templates de
   `frontend/app/templates/` si un écran change) pour remplir la section 6. Cite chaque constat
   sous la forme `fichier:ligne`. Signale explicitement, dans la ligne « Prérequis absents de
   l'existant », tout ce dont la feature a besoin et qui n'existe pas encore (une route, un
   statut, une colonne).

3. **Remplis le template** `docs/templates/fiche-feature.md` (lis-le, ne le modifie pas) et écris
   le résultat dans `docs/features/<nom>/fiche.md`. Garde toutes ses sections et leur ordre ;
   supprime les consignes en italique et les citations `>` du template. `Statut : brouillon`.

4. **Section 7 « Options et compromis »** : propose au moins deux options par question, avec
   leurs conséquences, mais laisse la colonne « Décision et raison » **vide** : c'est à
   l'utilisateur de trancher. Section 8 : propose un MVP, en le marquant « proposition, à
   valider ».

## Règles de rédaction

- **Chaque user story a au moins un critère de refus**, en plus du cas nominal.
- **Les critères sont observables de l'extérieur** : ils ne mentionnent ni route, ni code HTTP,
  ni table, ni nom de classe. On écrit « la demande est refusée car le prêt n'est pas terminé »,
  pas « renvoie 409 ». Les détails techniques vont dans la section 6.
- **Numérotation stable** : `US-01`, `US-02`… et `AC-01.1`, `AC-01.2`… Ces numéros servent à
  nommer les tests (`test_ac_01_2_...`) : ne les renumérote jamais une fois la fiche validée,
  ajoute à la suite.
- **Un critère = un comportement.** Pas de « et » qui en cache deux dans le *Then*.
- **N'invente pas** : une information que tu n'as pas (une valeur, une règle, un chiffre) va dans
  la section 9 « Questions ouvertes », jamais dans le corps de la fiche.
- **Le hors périmètre n'est jamais vide.**
- Rédige en français.

## Fin de tâche

Avant de rendre la main, relis la fiche avec `checklist.md` (dans ce dossier) et corrige ce qui
ne passe pas. Termine par un résumé de cinq lignes au plus : stories, nombre de critères dont
refus, prérequis découverts, questions à trancher. Demande la validation de la fiche, et ne
démarre **pas** le plan d'implémentation sans accord explicite.
