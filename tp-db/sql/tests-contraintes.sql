
-- Tests des contraintes GearShare
-- À exécuter sur une base contenant la réservation terminée id = 1.

BEGIN;

-- Préparation : un avis valide, qui sera annulé à la fin du script.
INSERT INTO avis (reservation_id, note, commentaire)
VALUES (1, 5, 'Avis de préparation du test');

-- TEST 1 : une note à 6 doit échouer avec avis_note_check.
SAVEPOINT test_note;
INSERT INTO avis (reservation_id, note, commentaire)
VALUES (2, 6, 'Note invalide');
ROLLBACK TO SAVEPOINT test_note;

-- TEST 2 : un second avis sur la même réservation doit échouer
-- avec avis_reservation_id_key.
SAVEPOINT test_doublon;
INSERT INTO avis (reservation_id, note, commentaire)
VALUES (1, 4, 'Deuxième avis');
ROLLBACK TO SAVEPOINT test_doublon;

-- TEST 3 : un libellé de tag déjà utilisé doit échouer
-- avec tags_libelle_key.
INSERT INTO tags (libelle) VALUES ('velo');

SAVEPOINT test_tag;
INSERT INTO tags (libelle) VALUES ('velo');
ROLLBACK TO SAVEPOINT test_tag;

-- TEST 4 : une réservation inexistante doit échouer
-- avec avis_reservation_id_fkey.
SAVEPOINT test_fk;
INSERT INTO avis (reservation_id, note, commentaire)
VALUES (999999999, 3, 'Réservation inexistante');
ROLLBACK TO SAVEPOINT test_fk;

-- Annule aussi les données de préparation.
ROLLBACK;
