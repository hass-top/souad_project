-- ============================================================
--  Comptes utilisateurs + rôles (user / admin)
--  Script idempotent : peut être relancé sans perte de données.
-- ============================================================

CREATE TABLE IF NOT EXISTS users (
    id            SERIAL PRIMARY KEY,
    full_name     VARCHAR(150) NOT NULL,
    email         VARCHAR(150) NOT NULL UNIQUE,      -- toujours en minuscules
    phone         VARCHAR(40),
    city          VARCHAR(100),
    password_hash VARCHAR(255) NOT NULL,
    role          VARCHAR(10)  NOT NULL DEFAULT 'user' CHECK (role IN ('user', 'admin')),
    is_active     BOOLEAN      NOT NULL DEFAULT TRUE,
    lang          VARCHAR(2)   NOT NULL DEFAULT 'ar',
    created_at    TIMESTAMP    NOT NULL DEFAULT NOW(),
    last_login    TIMESTAMP
);

-- Bases créées par d'anciennes versions (db.create_all) : rétablir les
-- valeurs par défaut côté serveur, sans lesquelles l'inscription échoue.
ALTER TABLE users ALTER COLUMN role       SET DEFAULT 'user';
ALTER TABLE users ALTER COLUMN is_active  SET DEFAULT TRUE;
ALTER TABLE users ALTER COLUMN lang       SET DEFAULT 'ar';
ALTER TABLE users ALTER COLUMN created_at SET DEFAULT NOW();

DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conname = 'users_role_check') THEN
        ALTER TABLE users ADD CONSTRAINT users_role_check
            CHECK (role IN ('user', 'admin'));
    END IF;
END $$;

-- Lien des messages et des candidatures avec le compte qui les a envoyés
ALTER TABLE contact_messages ADD COLUMN IF NOT EXISTS user_id    INT REFERENCES users(id) ON DELETE SET NULL;
ALTER TABLE contact_messages ADD COLUMN IF NOT EXISTS reply      TEXT;
ALTER TABLE contact_messages ADD COLUMN IF NOT EXISTS replied_at TIMESTAMP;

ALTER TABLE volunteers ADD COLUMN IF NOT EXISTS user_id    INT REFERENCES users(id) ON DELETE SET NULL;
ALTER TABLE volunteers ADD COLUMN IF NOT EXISTS status     VARCHAR(10) NOT NULL DEFAULT 'pending';
ALTER TABLE volunteers ADD COLUMN IF NOT EXISTS updated_at TIMESTAMP;

DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conname = 'volunteers_status_check') THEN
        ALTER TABLE volunteers ADD CONSTRAINT volunteers_status_check
            CHECK (status IN ('pending', 'accepted', 'rejected'));
    END IF;
END $$;

CREATE INDEX IF NOT EXISTS idx_messages_user   ON contact_messages(user_id);
CREATE INDEX IF NOT EXISTS idx_volunteers_user ON volunteers(user_id);
