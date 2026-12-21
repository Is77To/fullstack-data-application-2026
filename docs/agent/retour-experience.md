# Retour d'expérience sur l'agent

Les faits de ce document sont vérifiables dans l'historique du dépôt, les
[prompts](prompts.md) et les [revues](revues.md).

## Où l'agent s'est trompé

| Erreur | Comment elle a été vue | Correction |
|---|---|---|
| **Fiche des avis incomplète.** La story « clôturer un prêt » manquait : l'agent déduisait la fin du prêt de sa date. | En comparant la fiche à la checklist de l'énoncé avant de la valider | Story ajoutée. Sans elle, aucun avis n'aurait dépendu d'un vrai retour du matériel. |
| **Erreur 500 sur un caractère nul** dans un commentaire, alors que tous les tests passaient. | Par le relecteur, dans une conversation neuve | Refus 422 et test |
| **Même genre de bug recopié.** L'API acceptait un `skip` démesuré ; l'agent a repris ce défaut dans la nouvelle route « Mes emprunts ». | Le relecteur l'a noté « à vérifier » ; l'essai a donné une erreur 500 | Borne haute sur les deux routes et tests |
| **Des tests qui ne protégeaient rien.** Le tri des prêts du même jour pouvait être supprimé sans faire échouer un test. | En supprimant le tri exprès | Test ajouté |
| **La même erreur, une seconde fois.** Pour « Mes prêts », l'agent a écrit un test de tri qui restait vert sans tri par date : les prêts étaient créés dans l'ordre attendu. | Par le relecteur, puis en retirant le tri | Test corrigé |
| **Des commandes données trop tôt.** Revenir sur `main` avant la fusion a empêché le site de démarrer : la base connaissait une migration absente du code. | En lançant `docker compose up` : `Can't locate revision` | Retour sur la branche, fusion, puis `main` |
| **« Tous les tests passent », mais pas sur un clone neuf.** 116 tests sur 132 y échouaient, car la base de test n'existait pas. | En testant une copie neuve du dépôt | La base de test est créée automatiquement |
| **Fausses erreurs de tests.** Deux relecteurs lancés en même temps utilisaient la même base de test. | Erreurs différentes à chaque lancement | Suites relancées une par une |

## Ce qui a bien marché

- **Décider avant de coder.** Les fiches ont fait apparaître les vraies questions, comme « qui clôture
  un prêt ? », quand elles ne coûtaient encore rien.
- **Un relecteur qui n'a pas écrit le code.** Il a trouvé des défauts que l'auteur du code n'avait pas
  vus, alors que les tests étaient verts.
- **Essayer l'existant avant de construire dessus.** L'API de modification d'un objet n'avait jamais
  servi. L'essayer a montré cinq saisies qui donnaient une erreur 500, et la suppression possible d'un
  objet pendant un prêt.
- **Reproduire chaque défaut** au lieu de croire le relecteur : un point noté « à vérifier » était un
  vrai bug.

## Les limites de cette démarche

- L'auteur et le relecteur sont le même modèle : ils peuvent avoir les mêmes angles morts.
- Pour les trois dernières features, l'agent a pris les décisions les plus simples à la demande de
  l'auteur, qui les valide dans les pull requests.
- Le projet est fait seul, donc aucune autre personne n'a relu les PR.
- Les problèmes de départ des cinq dernières fiches viennent de l'usage du site, pas d'une enquête.
