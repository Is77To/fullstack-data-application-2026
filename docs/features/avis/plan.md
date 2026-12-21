# Plan d'implémentation — Avis sur les prêteurs

**Fiche** : [fiche.md](fiche.md)
**Statut** : validé

## 1. Rappel du périmètre

- User stories couvertes par ce plan : US-01 (laisser un avis), US-02 (clôturer un prêt), US-03 (voir la réputation avant de réserver), soit 29 critères.
- Hors plan (renvoyé à une itération suivante) :
  - toute la section 5 de la fiche, dont la modification d'un avis (V2) et la page prêteur ;
  - la date de création d'une réservation : la fiche la signale comme manquante pour la métrique, mais aucune story du MVP ne la demande. **Conséquence : sans elle, la comparaison avant/après de la section 2 de la fiche reste impossible** ;
  - le bouton « Annuler », affiché aujourd'hui sur toutes les réservations actives : comportement existant, inchangé.

## 2. Décisions retenues

**Reprises de la section 7 de la fiche**

- Un prêt est terminé quand le prêteur le clôture, même avant la date de fin ; le créneau redevient alors réservable.
- La moyenne est celle du prêteur, sur tous ses objets, calculée à chaque lecture et affichée avec une décimale.
- Les 20 commentaires les plus récents sont affichés, avec le nom de l'auteur et jamais son email. La moyenne et le nombre portent sur tous les avis.
- Un commentaire fait 1 000 caractères au plus.
- Pas d'avis sur un prêt annulé ni sur son propre matériel. Aucun délai limite après la clôture.
- Les réservations à des dates passées restent permises.
- Les avis disparaissent avec l'objet.
- L'avis se laisse sur la page de l'objet.

**Prises en écrivant le plan**

- **Routes** :

  | Route | Accès | Succès |
  |---|---|---|
  | `PATCH /reservations/{reservation_id}` avec `{"statut": "terminee"}` (route existante, étendue) | propriétaire du matériel | 200 |
  | `POST /reservations/{reservation_id}/avis` | emprunteur du prêt | 201 |
  | `GET /items/{item_id}/reputation` | public | 200 |

- **Réputation séparée de `ItemRead`** : la liste des objets n'est pas modifiée et ne déclenche aucun calcul par objet.
- **Ni auteur ni prêteur dans la table `avis`** : ils se déduisent du prêt (`reservation.borrower`, `reservation.item.owner_id`) et ne peuvent donc pas le contredire.
- **Ordre des contrôles d'un avis** : 404 prêt introuvable, 403 pas l'emprunteur, 403 propre matériel, 409 annulé, 409 pas terminé, 409 avis existant. Une entrée invalide donne 422 avant ces contrôles.
- **Ordre des contrôles de la clôture** : 404, 403, 409 annulé, 409 déjà terminé.
- **Aucune nouvelle exception** : `RessourceIntrouvable`, `AccesRefuse` et `ConflitMetier` suffisent. `STATUS_PAR_EXCEPTION` ne change pas.
- **Note stricte** : `4.5`, `"4"` et `true` sont refusés.
- **Commentaire vide ou fait d'espaces** : enregistré comme absent (`NULL`).
- **Arrondi fait en SQL** (`round(avg(note), 1)`) : 4,25 donne 4,3, alors que `round()` de Python peut donner 4,2.
- **À date égale**, les commentaires sont départagés par `id` décroissant.
- **Deux envois simultanés du même avis** : `UNIQUE` empêche le doublon, mais le second reçoit une erreur 500 au lieu de 409. C'est déjà le comportement du code existant (inscription, créneaux) ; accepté pour la V1.
- **Le frontend n'a pas d'infrastructure de test** : les critères sont testés sur l'API, l'affichage est vérifié par `curl.exe` et par la recette. Le plan n'ajoute pas d'outil de test.

## 3. Étapes

Les commandes utilisent l'utilisateur et la base de `.env.example` (`gearshare`). À adapter si votre `.env` diffère.

### Étape 1 — Prérequis : clôturer un prêt (API)

- **Objectif** : le propriétaire du matériel peut faire passer un prêt actif à « terminée ».
- **Fichiers touchés** :
  - `backend/app/schemas/reservation.py`
  - `backend/app/services/reservation.py`
  - `backend/app/routers/reservations.py`
  - `backend/tests/test_reservations.py`
- **Changements** :
  - `ReservationUpdate.statut` accepte `"annulee"` ou `"terminee"`, rien d'autre.
  - `ReservationService.cloturer(reservation_id, *, current_user_id)`, à côté de `annuler` : réservé au propriétaire, sans contrôle de date.
  - `ReservationService.changer_statut(reservation_id, statut, *, current_user_id)` appelle `annuler` ou `cloturer`. Le router n'appelle plus que cette méthode.
  - Pas de migration : `terminee` est déjà autorisé en base.
- **Tests à écrire** :
  - `test_ac_02_1_cloturer_son_pret` : Alice clôture, 200 et statut `terminee`
  - `test_ac_02_2_cloturer_anonyme_401`
  - `test_ac_02_3_cloturer_sans_etre_proprietaire_403` : paramétré sur Bob (emprunteur) et Carol (tiers) ; le statut reste `active`
  - `test_ac_02_4_cloturer_pret_introuvable_404`
  - `test_ac_02_5_cloturer_pret_annule_409` : le message parle d'annulation
  - `test_ac_02_6_cloturer_pret_deja_termine_409` : le message dit que le prêt est déjà terminé
  - `test_ac_02_7_cloturer_avant_la_date_de_fin` : dates calculées depuis `date.today()` ; 200, puis le même créneau est de nouveau réservable (201)
- **Critères d'acceptation couverts** : AC-02.1 à AC-02.7
- **Vérification** :

  ```powershell
  docker compose run --rm backend pytest -k "ac_02"
  docker compose run --rm backend pytest
  ```

### Étape 2 — Table `avis` et migration

- **Objectif** : la base sait stocker un avis et refuse d'elle-même un doublon ou une note hors bornes.
- **Fichiers touchés** :
  - `backend/app/models/avis.py` (nouveau)
  - `backend/app/models/reservation.py`
  - `backend/app/models/__init__.py`
  - `backend/alembic/versions/<revision>_table_avis.py` (nouveau, identifiant généré par Alembic)
  - `backend/tests/conftest.py`
  - `backend/tests/test_avis_base.py` (nouveau)
- **Changements** :
  - Modèle `Avis`, table `avis` :

    | Colonne | Type | Règle |
    |---|---|---|
    | `id` | `BigInteger`, `Identity(always=True)` | clé primaire |
    | `reservation_id` | `BigInteger`, non nul | clé étrangère vers `reservations.id`, `ON DELETE CASCADE` ; `UNIQUE` nommé `avis_reservation_id_key` |
    | `note` | `Integer`, non nul | `CHECK` nommé `avis_note_check` : entre 1 et 5 |
    | `commentaire` | `Text`, nullable | `CHECK` nommé `avis_commentaire_longueur_check` : `char_length` ≤ 1000 |
    | `created_at` | `DateTime(timezone=True)`, non nul | `server_default` `now()` |

  - Relation un à un `Reservation.avis` / `Avis.reservation`, avec `cascade="all, delete-orphan"` côté réservation. Sans cette cascade, supprimer un objet ferait tenter à l'ORM de mettre `reservation_id` à `NULL`, et la suppression échouerait.
  - `Avis` est exporté dans `models/__init__.py`, sinon ni Alembic ni les tests ne voient la table.
  - Migration générée par `--autogenerate`, `down_revision = 'd4239d88cabe'`, puis relue : les deux `CHECK`, le `UNIQUE` et la cascade y sont. `downgrade` supprime la table `avis` et rien d'autre.
  - Fixtures ajoutées : `reservation_terminee` (Bob a emprunté le vélo d'Alice, dates passées) et `avis_bob` (note et commentaire sur ce prêt).
- **Tests à écrire** :
  - `test_ac_01_8_base_refuse_deux_avis_sur_un_pret` : `IntegrityError` sur `avis_reservation_id_key`
  - `test_ac_01_9_base_refuse_un_avis_sans_note` : `IntegrityError`
  - `test_ac_01_10_base_refuse_une_note_hors_bornes` : 0 et 6, sur `avis_note_check`
  - `test_ac_01_11_base_refuse_un_commentaire_trop_long` : 1 001 caractères
  - `test_supprimer_un_objet_supprime_ses_avis` : `DELETE /items/{id}` par Alice renvoie 204 et l'avis n'existe plus (décision de la section 7, sans critère)
- **Critères d'acceptation couverts** : aucun en entier ; protection en base de AC-01.8 à AC-01.11, terminés à l'étape 3
- **Vérification** : `--no-deps` évite que le service `migrate` réapplique la migration entre deux commandes.

  ```powershell
  docker compose run --rm backend alembic revision --autogenerate -m "table avis"
  # Relire le fichier généré avant de continuer
  docker compose run --rm --no-deps backend alembic upgrade head
  docker compose exec db psql -U gearshare -d gearshare -c "\d avis"
  docker compose run --rm --no-deps backend alembic downgrade -1
  docker compose exec db psql -U gearshare -d gearshare -c "\dt"
  docker compose run --rm --no-deps backend alembic upgrade head
  docker compose run --rm --no-deps backend alembic check
  docker compose run --rm backend pytest
  ```

  Attendu : `\d avis` montre les contraintes nommées ; après le `downgrade`, `\dt` ne montre plus `avis` mais garde `users`, `items` et `reservations` ; `alembic check` ne trouve aucune différence.

### Étape 3 — Laisser un avis (métier et API)

- **Objectif** : l'emprunteur d'un prêt terminé enregistre un avis, et tous les cas interdits sont refusés.
- **Fichiers touchés** :
  - `backend/app/schemas/avis.py` (nouveau)
  - `backend/app/repositories/avis.py` (nouveau)
  - `backend/app/services/avis.py` (nouveau)
  - `backend/app/routers/avis.py` (nouveau)
  - `backend/app/api/deps.py`
  - `backend/app/main.py`
  - `backend/tests/test_avis.py` (nouveau)
- **Changements** :
  - `AvisCreate` (`extra="forbid"`) : `note` entier strict de 1 à 5, obligatoire ; `commentaire` facultatif, espaces de bord retirés, 1 000 caractères au plus, vide ramené à `None`.
  - `AvisRead` (`from_attributes=True`) : `id`, `reservation_id`, `note`, `commentaire`, `created_at`.
  - `AvisRepository` : `get_by_reservation(reservation_id)` et `add(avis)` (`flush()`, jamais `commit()`).
  - `AvisService.creer(*, reservation_id, auteur_id, note, commentaire)` applique les contrôles dans l'ordre de la section 2. L'existence d'un avis se vérifie par le repository.
  - `AvisServiceDep` dans `deps.py` ; route `POST /reservations/{reservation_id}/avis` avec `CurrentUser`. Le router ne pose pas l'authentification sur toutes ses routes, car l'étape 4 y ajoute une route publique.
  - `main.py` : seulement l'inclusion du router.
- **Tests à écrire** :
  - `test_ac_01_1_avis_sans_commentaire` : notes 1 et 5, 201, commentaire nul
  - `test_ac_01_2_avis_avec_commentaire` : 201, note et commentaire relus en base
  - `test_ac_01_3_second_avis_sur_un_autre_pret_du_meme_preteur` : 201
  - `test_ac_01_4_avis_anonyme_401`
  - `test_ac_01_5_avis_sur_le_pret_d_un_autre_403` : paramétré sur Alice (prêteuse) et Carol (tiers)
  - `test_ac_01_6_avis_sur_pret_introuvable_404`
  - `test_ac_01_7_avis_sur_pret_non_cloture_409` : prêt actif dont la date de fin est passée
  - `test_ac_01_8_second_avis_sur_le_meme_pret_409` : un seul avis reste en base
  - `test_ac_01_9_avis_sans_note_422`
  - `test_ac_01_10_note_invalide_422` : 0, 6, 4.5, `"4"`, `true`
  - `test_ac_01_11_commentaire_trop_long_422` : 1 001 refusés, et 1 000 acceptés (201)
  - `test_ac_01_12_avis_sur_pret_annule_409` : le message parle d'annulation
  - `test_ac_01_13_avis_sur_son_propre_materiel_403` : Alice, emprunteuse de son vélo, prêt terminé
  - `test_commentaire_vide_enregistre_comme_absent` : décision technique
  - `test_identite_dans_le_corps_refusee_422` : un `borrower_id` dans le corps est refusé
- **Critères d'acceptation couverts** : AC-01.1 à AC-01.13
- **Vérification** :

  ```powershell
  docker compose run --rm backend pytest -k "ac_01"
  docker compose run --rm backend pytest
  ```

### Étape 4 — Lire la réputation d'un prêteur (métier et API)

- **Objectif** : tout le monde peut lire la moyenne, le nombre d'avis et les commentaires du prêteur d'un objet.
- **Fichiers touchés** :
  - `backend/app/schemas/avis.py`
  - `backend/app/repositories/avis.py`
  - `backend/app/services/avis.py`
  - `backend/app/routers/avis.py`
  - `backend/app/api/deps.py` (si `AvisService` ne reçoit pas encore `ItemRepository`)
  - `backend/tests/test_reputation.py` (nouveau)
- **Changements** :
  - `ReputationRead` : `note_moyenne` (`float` ou nul), `nombre_avis`, `commentaires`.
  - `CommentaireRead` : `note`, `commentaire`, `created_at`, `auteur` limité à `display_name`.
  - Repository : `stats_du_preteur(owner_id)` (moyenne arrondie et nombre, en une requête) et `commentaires_du_preteur(owner_id, *, limit=20)`. Cette dernière ne garde que les avis commentés, trie par `created_at` puis `id` décroissants, et charge l'auteur par `selectinload` (pas de N+1).
  - `AvisService.reputation_pour_item(item_id)` : 404 si l'objet n'existe pas.
  - Route publique `GET /items/{item_id}/reputation`.
- **Tests à écrire** :
  - `test_ac_03_1_moyenne_de_quatre_et_cinq` : 4.5
  - `test_ac_03_2_nombre_d_avis` : 2
  - `test_ac_03_3_avis_de_tous_les_objets_du_preteur` : même réputation sur ses deux objets, et l'avis reçu par un autre prêteur n'est pas compté
  - `test_ac_03_4_meme_reputation_anonyme_et_connecte` : réponses identiques en anonyme, Alice et Bob
  - `test_ac_03_5_preteur_sans_avis` : moyenne nulle, 0 avis, liste vide
  - `test_ac_03_6_objet_introuvable_404`
  - `test_ac_03_7_commentaire_lisible` : le texte est présent ; un avis sans commentaire est compté mais pas listé
  - `test_ac_03_8_auteur_sans_email` : « Bob » présent, son email absent de toute la réponse
  - `test_ac_03_9_commentaires_du_plus_recent_au_plus_ancien` : `created_at` fixés à la main, car `now()` est identique pendant toute la transaction du test
  - `test_reputation_limitee_aux_vingt_commentaires_recents` : 21 avis, 20 commentaires, `nombre_avis` à 21
  - `test_moyenne_arrondie_a_une_decimale` : 4, 4, 4, 5 donnent 4.3
- **Critères d'acceptation couverts** : AC-03.1 à AC-03.9 côté API ; affichage à l'étape 8
- **Vérification** :

  ```powershell
  docker compose run --rm backend pytest -k "ac_03 or reputation or moyenne"
  docker compose run --rm backend pytest
  docker compose up -d --build
  curl.exe -s -w "%{http_code}" http://localhost:8000/items/999999/reputation
  ```

  Attendu pour `curl.exe` : 404, sans jeton.

### Étape 5 — Savoir si un prêt a déjà un avis (API)

- **Objectif** : la liste des réservations indique si un avis existe, pour que la page ne propose pas un formulaire voué au refus.
- **Fichiers touchés** :
  - `backend/app/models/reservation.py`
  - `backend/app/schemas/reservation.py`
  - `backend/app/repositories/reservation.py`
  - `backend/tests/test_reservations.py`
- **Changements** :
  - Propriété `Reservation.avis_depose` (booléen), sans nouvelle colonne ni migration.
  - Champ `avis_depose: bool` dans `ReservationRead`. Le contenu de l'avis n'y figure pas.
  - `ReservationRepository.list` charge `Reservation.avis` par `selectinload`.
- **Tests à écrire** :
  - `test_liste_reservations_indique_si_un_avis_existe` : faux pour un prêt sans avis, vrai avec `avis_bob`
- **Critères d'acceptation couverts** : aucun nouveau ; prépare l'écran de US-01
- **Vérification** :

  ```powershell
  docker compose run --rm backend pytest -k "indique_si_un_avis_existe"
  docker compose run --rm backend pytest
  ```

### Étape 6 — Frontend : identité et bouton de clôture

- **Objectif** : le propriétaire, et lui seul, voit un bouton « Clôturer » sur les prêts actifs de son objet.
- **Fichiers touchés** :
  - `frontend/app/api_client.py`
  - `frontend/app/routers/items.py`
  - `frontend/app/routers/reservations.py`
  - `frontend/app/templates/items/detail.html`
- **Changements** :
  - `ApiClient.get_me(token)` appelle `GET /auth/me`.
  - `list_reservations` demande `limit=100`, le maximum de l'API. Avec les 20 par défaut, triées de la plus ancienne à la plus récente, les nouveaux prêts d'un objet très emprunté n'apparaîtraient pas. Au-delà de 100, la limite demeure.
  - `render_item_detail` passe `moi` au template (`None` sans jeton).
  - Bouton « Clôturer » (`statut=terminee`) si `moi` est le propriétaire et si le prêt est actif. Ce n'est que de l'affichage : le backend reste seul juge.
  - `changer_statut` redirige (303) vers `?cloture=ok` ou `?annulation=ok` selon l'action, et le template affiche le message correspondant.
- **Tests à écrire** : aucun test automatisé (pas d'infrastructure côté frontend) ; la règle est couverte par `test_ac_02_*`.
- **Critères d'acceptation couverts** : écran de AC-02.1 et AC-02.7
- **Vérification** : garder la même fenêtre PowerShell pour les étapes 6 à 8. Les comptes sont fictifs.

  ```powershell
  docker compose up -d --build
  $site = "http://localhost:8080"
  $mdp = "motdepasse-de-recette"
  foreach ($nom in "alice", "bob") {
    curl.exe -s -o NUL -d "email=$nom-recette@esiee.fr" -d "display_name=$nom" -d "password=$mdp" "$site/inscription"
    curl.exe -s -o NUL -c "$env:TEMP\$nom.txt" -d "email=$nom-recette@esiee.fr" -d "password=$mdp" "$site/connexion"
  }
  $objet = curl.exe -s -o NUL -w "%{redirect_url}" -b "$env:TEMP\alice.txt" -d "titre=Perceuse" -d "tarif_jour=5" -d "disponible=true" "$site/items"
  $id = ($objet -split "/")[-1]
  curl.exe -s -o NUL -b "$env:TEMP\bob.txt" -d "date_debut=2027-03-01" -d "date_fin=2027-03-05" "$objet/reservations"

  # Alice voit le bouton (1), Bob ne le voit pas (0)
  (curl.exe -s -b "$env:TEMP\alice.txt" $objet | Select-String 'value="terminee"').Count
  (curl.exe -s -b "$env:TEMP\bob.txt" $objet | Select-String 'value="terminee"').Count

  # Clôture : l'adresse affichée se termine par ?cloture=ok
  $page = curl.exe -s -b "$env:TEMP\alice.txt" $objet | Out-String
  $resa = [regex]::Match($page, 'action="/reservations/(\d+)"').Groups[1].Value
  curl.exe -s -o NUL -w "%{redirect_url}" -b "$env:TEMP\alice.txt" -d "statut=terminee" -d "item_id=$id" "$site/reservations/$resa"
  ```

### Étape 7 — Frontend : formulaire d'avis

- **Objectif** : l'emprunteur laisse son avis depuis la page de l'objet.
- **Fichiers touchés** :
  - `frontend/app/api_client.py`
  - `frontend/app/routers/avis.py` (nouveau)
  - `frontend/app/main.py`
  - `frontend/app/templates/items/detail.html`
- **Changements** :
  - `ApiClient.create_avis(token, reservation_id, note, commentaire)`.
  - Route `POST /reservations/{reservation_id}/avis` : 303 vers `/items/{item_id}?avis=ok` ; sur 409 ou 422, la page est réaffichée avec l'erreur et la saisie ; les autres erreurs suivent le traitement existant (401 vers la connexion, 403 et 404 vers la page d'erreur).
  - Une note absente est transmise à l'API, qui la refuse : le frontend ne décide pas de la règle.
  - Les retours à la ligne `\r\n` du navigateur sont convertis en `\n` avant l'envoi. Sinon chacun compterait pour deux caractères, et un texte accepté par `maxlength="1000"` pourrait être refusé par l'API.
  - Un formulaire par prêt où `moi` est l'emprunteur, non propriétaire de l'objet, avec un statut `terminee` et `avis_depose` faux. Note par liste de 1 à 5, commentaire facultatif, identifiants HTML uniques par prêt.
  - La saisie réaffichée utilise une variable distincte de `saisie`, déjà prise par le formulaire de réservation.
- **Tests à écrire** : aucun test automatisé (même raison) ; règles couvertes par `test_ac_01_*`.
- **Critères d'acceptation couverts** : écran de AC-01.1, AC-01.2 et AC-01.3
- **Vérification** (suite de l'étape 6) :

  ```powershell
  # Formulaire : visible pour Bob (1), pas pour Alice (0)
  (curl.exe -s -b "$env:TEMP\bob.txt" $objet | Select-String 'name="note"').Count
  (curl.exe -s -b "$env:TEMP\alice.txt" $objet | Select-String 'name="note"').Count
  # Sans note : 422
  curl.exe -s -o NUL -w "%{http_code}" -b "$env:TEMP\bob.txt" -d "item_id=$id" "$site/reservations/$resa/avis"
  # Avis valide : l'adresse se termine par ?avis=ok
  curl.exe -s -o NUL -w "%{redirect_url}" -b "$env:TEMP\bob.txt" -d "item_id=$id" -d "note=4" -d "commentaire=Materiel en bon etat" "$site/reservations/$resa/avis"
  # Second avis : 409, et le formulaire a disparu (0)
  curl.exe -s -o NUL -w "%{http_code}" -b "$env:TEMP\bob.txt" -d "item_id=$id" -d "note=5" "$site/reservations/$resa/avis"
  (curl.exe -s -b "$env:TEMP\bob.txt" $objet | Select-String 'name="note"').Count
  ```

### Étape 8 — Frontend : réputation du prêteur

- **Objectif** : la page de l'objet montre la réputation du prêteur à tous, avant le formulaire de réservation.
- **Fichiers touchés** :
  - `frontend/app/api_client.py`
  - `frontend/app/routers/items.py`
  - `frontend/app/templates/items/detail.html`
  - `frontend/app/static/style.css`
- **Changements** :
  - `ApiClient.get_reputation(item_id)`, sans jeton, appelé par `render_item_detail`.
  - Près du nom du propriétaire : moyenne à une décimale avec une virgule (« 4,5 / 5 ») et nombre d'avis, ou « aucun avis ».
  - Liste des commentaires : auteur, note, date et texte, dans l'ordre reçu de l'API.
  - L'échappement automatique de Jinja2 reste actif : jamais de `|safe` sur un commentaire, qui est un texte public.
- **Tests à écrire** : aucun test automatisé (même raison) ; données couvertes par `test_ac_03_*`.
- **Critères d'acceptation couverts** : écran de AC-03.1 à AC-03.9
- **Vérification** (suite de l'étape 7, sans cookie donc en visiteur) :

  ```powershell
  curl.exe -s $objet | Select-String "4,0", "1 avis", "Materiel en bon etat"
  # L'email n'apparait pas (0)
  (curl.exe -s $objet | Select-String "bob-recette@esiee.fr").Count
  # Objet d'un preteur sans avis
  $autre = curl.exe -s -o NUL -w "%{redirect_url}" -b "$env:TEMP\bob.txt" -d "titre=Echelle" -d "tarif_jour=3" -d "disponible=true" "$site/items"
  curl.exe -s $autre | Select-String "aucun avis"
  # Objet inexistant : 404
  curl.exe -s -o NUL -w "%{http_code}" "$site/items/999999"
  docker compose run --rm backend pytest
  ```

## 4. Traçabilité critères → tests

« 3 (+7) » : testé à l'étape 3, visible à l'écran à l'étape 7.

| Critère | Test | Étape |
|---|---|---|
| AC-01.1 | `test_ac_01_1_avis_sans_commentaire` | 3 (+7) |
| AC-01.2 | `test_ac_01_2_avis_avec_commentaire` | 3 (+7) |
| AC-01.3 | `test_ac_01_3_second_avis_sur_un_autre_pret_du_meme_preteur` | 3 (+7) |
| AC-01.4 | `test_ac_01_4_avis_anonyme_401` | 3 |
| AC-01.5 | `test_ac_01_5_avis_sur_le_pret_d_un_autre_403` | 3 |
| AC-01.6 | `test_ac_01_6_avis_sur_pret_introuvable_404` | 3 |
| AC-01.7 | `test_ac_01_7_avis_sur_pret_non_cloture_409` | 3 |
| AC-01.8 | `test_ac_01_8_second_avis_sur_le_meme_pret_409`, `test_ac_01_8_base_refuse_deux_avis_sur_un_pret` | 3, 2 |
| AC-01.9 | `test_ac_01_9_avis_sans_note_422`, `test_ac_01_9_base_refuse_un_avis_sans_note` | 3, 2 |
| AC-01.10 | `test_ac_01_10_note_invalide_422`, `test_ac_01_10_base_refuse_une_note_hors_bornes` | 3, 2 |
| AC-01.11 | `test_ac_01_11_commentaire_trop_long_422`, `test_ac_01_11_base_refuse_un_commentaire_trop_long` | 3, 2 |
| AC-01.12 | `test_ac_01_12_avis_sur_pret_annule_409` | 3 |
| AC-01.13 | `test_ac_01_13_avis_sur_son_propre_materiel_403` | 3 |
| AC-02.1 | `test_ac_02_1_cloturer_son_pret` | 1 (+6) |
| AC-02.2 | `test_ac_02_2_cloturer_anonyme_401` | 1 |
| AC-02.3 | `test_ac_02_3_cloturer_sans_etre_proprietaire_403` | 1 |
| AC-02.4 | `test_ac_02_4_cloturer_pret_introuvable_404` | 1 |
| AC-02.5 | `test_ac_02_5_cloturer_pret_annule_409` | 1 |
| AC-02.6 | `test_ac_02_6_cloturer_pret_deja_termine_409` | 1 |
| AC-02.7 | `test_ac_02_7_cloturer_avant_la_date_de_fin` | 1 (+6) |
| AC-03.1 | `test_ac_03_1_moyenne_de_quatre_et_cinq` | 4 (+8) |
| AC-03.2 | `test_ac_03_2_nombre_d_avis` | 4 (+8) |
| AC-03.3 | `test_ac_03_3_avis_de_tous_les_objets_du_preteur` | 4 (+8) |
| AC-03.4 | `test_ac_03_4_meme_reputation_anonyme_et_connecte` | 4 (+8) |
| AC-03.5 | `test_ac_03_5_preteur_sans_avis` | 4 (+8) |
| AC-03.6 | `test_ac_03_6_objet_introuvable_404` | 4 (+8) |
| AC-03.7 | `test_ac_03_7_commentaire_lisible` | 4 (+8) |
| AC-03.8 | `test_ac_03_8_auteur_sans_email` | 4 (+8) |
| AC-03.9 | `test_ac_03_9_commentaires_du_plus_recent_au_plus_ancien` | 4 (+8) |

## 5. Migration et retour arrière

- **Réversible** : oui. `upgrade` crée la table `avis` ; `downgrade` la supprime, **avec tous les avis, définitivement**.
- **Données existantes** : aucune ligne n'est modifiée. Les réservations déjà en base restent actives ou annulées ; aucune ne donne droit à un avis avant d'être clôturée.
- **Annuler la feature après livraison** :
  1. Sauvegarder les avis si l'on veut les garder : `docker compose exec db pg_dump -U gearshare -d gearshare -t avis -f /tmp/avis.sql`, puis `docker compose cp db:/tmp/avis.sql .`
  2. Lancer `docker compose run --rm --no-deps backend alembic downgrade d4239d88cabe` **tant que le fichier de migration est encore présent** ; sans lui, Alembic ne saurait plus revenir en arrière.
  3. Annuler les commits, puis `docker compose up -d --build`. Ne pas relancer Compose entre 2 et 3 : le service `migrate` recréerait la table.
- **Ce qui reste** : les prêts clôturés gardent le statut `terminee`, déjà valide avant la feature. Ne pas les repasser à `active` : leur créneau a pu être réservé depuis.

## 6. Recette manuelle

Avec trois comptes : Alice (prêteuse), Bob et Carol (emprunteurs).

1. Alice publie deux objets. Sans être connecté, ouvrir le premier : « aucun avis » s'affiche.
2. Bob réserve le premier objet à des dates futures. Il ne voit ni bouton « Clôturer » ni formulaire d'avis.
3. Alice ouvre l'objet et clôture le prêt avant sa date de fin : message de succès, statut « terminee », bouton disparu.
4. Carol réserve le même créneau : c'est accepté.
5. Bob ouvre l'objet et donne 4 avec un commentaire de plusieurs lignes : message de succès, formulaire disparu.
6. Carol réserve le second objet, Alice clôture ce prêt, Carol donne 5 avec un commentaire.
7. Se déconnecter et ouvrir chacun des deux objets : « 4,5 », 2 avis, le commentaire de Carol avant celui de Bob, leurs noms, aucun email.
8. Bob réserve de nouveau, Alice clôture, Bob laisse un avis contenant `<b>test</b>` : les balises s'affichent comme du texte.
9. Alice réserve son propre objet et le clôture : aucun formulaire d'avis ne lui est proposé.
10. Bob réserve puis annule : aucun formulaire d'avis pour ce prêt.
11. Ouvrir `/items/999999` : la page est annoncée comme introuvable.
12. Alice supprime un objet par l'API (`DELETE /items/{id}` dans `http://localhost:8000/docs`) : ses avis disparaissent de la réputation, risque accepté dans la fiche.
