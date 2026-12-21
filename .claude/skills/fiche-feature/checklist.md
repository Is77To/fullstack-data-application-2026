# Relecture d'une fiche feature

Chaque case doit être vraie avant de demander la validation.

- [ ] Le problème est formulé comme un problème, pas comme une solution.
- [ ] L'hypothèse suit « Si nous …, alors … » et la métrique est mesurable.
- [ ] Chaque user story suit « En tant que …, je veux … afin de … ».
- [ ] Chaque user story a au moins un critère de refus.
- [ ] Les refus pertinents sont couverts : non connecté, pas le droit, ressource absente,
      doublon, donnée invalide, mauvais état.
- [ ] Aucun critère ne cite une route, un code HTTP, une table ou une classe.
- [ ] Chaque critère est au format Given / When / Then et ne décrit qu'un comportement.
- [ ] Les numéros US-xx et AC-xx.y se suivent, sans trou ni doublon.
- [ ] La section « Hors périmètre » contient au moins une ligne.
- [ ] Chaque constat de la section 6 cite un `fichier:ligne` réellement lu.
- [ ] Les prérequis absents de l'existant sont listés (ou « aucun », vérifié).
- [ ] La colonne « Décision et raison » de la section 7 est vide.
- [ ] Le MVP est marqué « proposition, à valider » et liste les stories incluses.
- [ ] Rien n'est inventé : toute incertitude est dans « Questions ouvertes ».
- [ ] Seul `docs/features/<nom>/fiche.md` a été créé ou modifié.
