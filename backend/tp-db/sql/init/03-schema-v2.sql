
-- GearShare : évolution du schéma
-- PostgreSQL 16

-- =========================================================
-- 1. AVIS
-- =========================================================

CREATE TABLE avis (
    id BIGINT GENERATED ALWAYS AS IDENTITY,
    reservation_id BIGINT NOT NULL,
    note SMALLINT NOT NULL,
    commentaire TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    CONSTRAINT avis_pkey PRIMARY KEY (id),

    CONSTRAINT avis_reservation_id_fkey
        FOREIGN KEY (reservation_id)
        REFERENCES reservations(id)
        ON DELETE CASCADE,

    CONSTRAINT avis_reservation_id_key
        UNIQUE (reservation_id),

    CONSTRAINT avis_note_check
        CHECK (note BETWEEN 1 AND 5)
);

-- L'index sur reservation_id est déjà couvert par la contrainte
-- UNIQUE, qui crée un index B-tree automatiquement.


-- =========================================================
-- 2. TAGS ET TABLE DE LIAISON
-- =========================================================

CREATE TABLE tags (
    id BIGINT GENERATED ALWAYS AS IDENTITY,
    libelle VARCHAR(50) NOT NULL,

    CONSTRAINT tags_pkey PRIMARY KEY (id),

    CONSTRAINT tags_libelle_key UNIQUE (libelle),

    CONSTRAINT tags_libelle_minuscules_check
        CHECK (libelle = LOWER(libelle))
);

CREATE TABLE item_tags (
    item_id BIGINT NOT NULL,
    tag_id BIGINT NOT NULL,

    CONSTRAINT item_tags_pkey
        PRIMARY KEY (item_id, tag_id),

    CONSTRAINT item_tags_item_id_fkey
        FOREIGN KEY (item_id)
        REFERENCES items(id)
        ON DELETE CASCADE,

    CONSTRAINT item_tags_tag_id_fkey
        FOREIGN KEY (tag_id)
        REFERENCES tags(id)
        ON DELETE CASCADE
);

-- La clé primaire composite indexe (item_id, tag_id).
-- On ajoute un index pour les recherches par tag_id.
CREATE INDEX idx_item_tags_tag_id
    ON item_tags(tag_id);


-- =========================================================
-- 3. INTERDIRE LE CHEVAUCHEMENT DES RÉSERVATIONS ACTIVES
-- =========================================================

-- Nécessaire pour utiliser l'opérateur = sur item_id
-- dans une contrainte GiST.
CREATE EXTENSION IF NOT EXISTS btree_gist;

ALTER TABLE reservations
    ADD CONSTRAINT reservations_actives_sans_chevauchement
    EXCLUDE USING gist (
        item_id WITH =,
        daterange(date_debut, date_fin, '[)') WITH &&
    )
    WHERE (statut = 'active');


-- =========================================================
-- 4. INDEX SUR LES CLÉS ÉTRANGÈRES
-- =========================================================

-- Clés étrangères déjà présentes dans les tables existantes.
CREATE INDEX IF NOT EXISTS idx_items_owner_id
    ON items(owner_id);

CREATE INDEX IF NOT EXISTS idx_reservations_item_id
    ON reservations(item_id);

CREATE INDEX IF NOT EXISTS idx_reservations_borrower_id
    ON reservations(borrower_id);

-- avis.reservation_id n'a pas besoin d'un index supplémentaire :
-- sa contrainte UNIQUE en crée déjà un.
-- item_tags.item_id est couvert par la clé primaire composite.
-- item_tags.tag_id est couvert par idx_item_tags_tag_id.
