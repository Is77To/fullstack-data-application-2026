# Traces de prompts

Agent utilisé : Claude Code. Projet réalisé seul. Les prompts sont cités tels qu'ils ont été
envoyés, fautes comprises. Les énoncés du cours collés dans la conversation sont résumés entre
crochets.

La plupart des prompts sont courts : les consignes détaillées sont dans les fichiers du dépôt
([AGENTS.md](../../AGENTS.md), [skill](../../.claude/skills/fiche-feature/SKILL.md),
[agents](../../.claude/agents/), fiches et plans). Le prompt lance ou arrête une étape, le fichier dit
comment la faire.

## Avis sur les prêteurs

| Étape | Prompt | Ce que l'agent a fait | Itération |
|---|---|---|---|
| Instructions | « explique ce que tu fais et ta démarche simplement quand tu executes des taches » [+ étape 0] | Écrit `AGENTS.md` et signalé que `test_auth.py` était une copie de `test_items.py` | « Écris les tests » : vrais tests de connexion |
| Fiche | [étape 3] puis réponses aux séries de questions du skill, dont « je ne sais pas » | Rédigé un brouillon ; l'inconnu est allé dans « Questions ouvertes » | Voir la ligne suivante |
| Contrôle | « La fiche est rédigée ( mais pas encore validée ) compare là avec la checklist de l'énoncé » | Trouvé deux écarts : la story « clôturer un prêt » manquait, et « modifier mon avis » était en trop | Fiche corrigée |
| Contrôle | « Est-ce que mtn c'est bon ? » | Trouvé trois raisons trop faibles et six questions à trancher | « Applique et valide » |
| Commit | « Attends à la fin de l'étape 3 on me dit de commiter donc c'ets ce qu'on va faire » | Commité la fiche | Correction d'une consigne donnée plus tôt |
| Code | [étape 5] | Codé la première étape, puis demandé s'il fallait commiter | « non va jusqu'au bout du plan avant de commiter » |
| Revue | [étape 6] | Lancé le relecteur, puis vérifié chaque défaut | « ok » : six corrections |

## Projet évalué

| Étape | Prompt | Ce que l'agent a fait | Itération |
|---|---|---|---|
| Cadrage | « je veux que tu fasses le plus simple et rapide possible tout en respectant les consignes » [+ consignes] | Comparé le dépôt aux consignes et testé un clone neuf | Trois lots proposés |
| Conformité | « ok commençons par la pr1 » | PostgreSQL 17, base de test automatique, README | « je n'ai pas de binome donc ignore les consignes sur ça » |
| Fiches | « passons à la PR 2 » | Posé quatre questions avant d'écrire, puis deux fiches | « Je valide » |
| Plans et code | « oui vas y » | Deux plans, puis un commit par étape sur deux branches | |
| Revue | « oui » | Lancé un relecteur par branche et reproduit les défauts | « oui corrige commite et pousse » |
| Clôture | « Je veux maintenant rajouter 3 fonctionnalités supplémentaires qui soient rapides à implementer, efficaces et simples puis cloturer le projet » | Proposé quatre fonctionnalités à choisir, puis enchaîné fiches, plans, code et revue | Trois choisies ; l'auteur a accepté de valider fiches et plans dans les PR |

## Les questions posées par l'agent avant « Mes emprunts » et la recherche

| Question | Réponse choisie |
|---|---|
| Que doit montrer « Mes emprunts » ? | Tout l'historique |
| Sur quoi porte la recherche ? | Dates et mot du titre |
| Affiche-t-on ses propres objets ? | Oui, comme les autres |
| Une PR par fonctionnalité ou une seule ? | Une par fonctionnalité |
