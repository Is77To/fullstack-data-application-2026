
CREATE TABLE users (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    email VARCHAR(255) NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    display_name VARCHAR(80) NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE items (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    owner_id BIGINT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    titre VARCHAR(120) NOT NULL,
    description TEXT,
    tarif_jour NUMERIC(10, 2) NOT NULL CHECK (tarif_jour > 0),
    disponible BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE reservations (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    item_id BIGINT NOT NULL REFERENCES items(id) ON DELETE CASCADE,
    borrower_id BIGINT NOT NULL REFERENCES users(id),
    date_debut DATE NOT NULL,
    date_fin DATE NOT NULL,
    statut VARCHAR(10) NOT NULL DEFAULT 'active'
        CHECK (statut IN ('active', 'annulee', 'terminee')),
    CONSTRAINT reservations_dates_valides
        CHECK (date_fin > date_debut)
);
