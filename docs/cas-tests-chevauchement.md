# Cas de tests : chevauchement de réservations

## Décision métier

Deux réservations jointives (l'une finit le jour où l'autre commence) ne sont **pas** en
conflit : la date de fin est le jour du retour, le créneau est l'intervalle `[debut, fin)`.

Condition de conflit, dans `ReservationRepository.find_chevauchements` :

    existant.date_debut < demande.date_fin  ET  existant.date_fin > demande.date_debut

Elle s'obtient en niant les deux seuls cas sans conflit (« la demande finit avant le début
de l'existant » ou « la demande commence après la fin de l'existant »). Les inégalités
strictes traduisent la décision sur le cas jointif, et sont cohérentes avec la contrainte
`EXCLUDE ... daterange(date_debut, date_fin, '[)')` en base. Seules les réservations au
statut `active` sont prises en compte.

## Cas testés

Réservation existante (active) : **2026-09-01 → 2026-09-05**, sur le même item.
Tests rejoués un par un depuis `/docs` (`POST /reservations`). Après chaque 201, la
réservation créée a été annulée (`PATCH`) pour ne pas influencer les cas suivants.

| # | Cas | Créneau demandé | Code attendu | Code obtenu |
|---|---|---|---|---|
| 1 | Avant | 2026-08-28 → 2026-08-31 | 201 | 201 |
| 2 | Après | 2026-09-06 → 2026-09-08 | 201 | 201 |
| 3 | Chevauchement partiel au début | 2026-08-30 → 2026-09-03 | 409 | 409 « Ce créneau est déjà réservé » |
| 4 | Chevauchement partiel à la fin | 2026-09-03 → 2026-09-08 | 409 | 409 « Ce créneau est déjà réservé » |
| 5 | Englobant | 2026-08-30 → 2026-09-10 | 409 | 409 « Ce créneau est déjà réservé » |
| 6 | Jointif | 2026-09-05 → 2026-09-08 | 201 | 201 |

Les six cas donnent le résultat attendu. Ce tableau sert de plan de tests pour le service :
il pourra être automatisé avec `pytest.mark.parametrize` sur la base de test.