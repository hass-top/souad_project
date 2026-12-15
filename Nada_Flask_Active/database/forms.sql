-- ============================================================
--  Formulaires publics : demandes d'aide + bénévolat / adhésion
--  Script idempotent : peut être relancé sans perte de données.
-- ============================================================

-- Demandes de bénéficiaires (personnes souhaitant profiter des services)
CREATE TABLE IF NOT EXISTS beneficiary_requests (
    id              SERIAL PRIMARY KEY,
    reference       VARCHAR(30) NOT NULL UNIQUE,
    full_name       VARCHAR(150) NOT NULL,
    phone           VARCHAR(40) NOT NULL,
    email           VARCHAR(150),
    city            VARCHAR(100),
    address         TEXT,
    target_group_id INT REFERENCES target_groups(id) ON DELETE SET NULL,
    need_type       VARCHAR(200) NOT NULL,
    description     TEXT NOT NULL,
    family_size     INT,
    children_ages   VARCHAR(200),
    consent         BOOLEAN NOT NULL DEFAULT FALSE,
    status          VARCHAR(12) NOT NULL DEFAULT 'new',
    admin_notes     TEXT,
    lang            VARCHAR(2) DEFAULT 'ar',
    created_at      TIMESTAMP DEFAULT NOW(),
    updated_at      TIMESTAMP
);

DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conname = 'beneficiary_status_check') THEN
        ALTER TABLE beneficiary_requests ADD CONSTRAINT beneficiary_status_check
            CHECK (status IN ('new', 'studying', 'accepted', 'rejected'));
    END IF;
END $$;

CREATE INDEX IF NOT EXISTS idx_beneficiary_created ON beneficiary_requests(created_at DESC);
CREATE INDEX IF NOT EXISTS idx_beneficiary_status  ON beneficiary_requests(status);
CREATE INDEX IF NOT EXISTS idx_beneficiary_group   ON beneficiary_requests(target_group_id);

-- Candidatures bénévoles / adhésions : champs supplémentaires
ALTER TABLE volunteers ALTER COLUMN email DROP NOT NULL;

ALTER TABLE volunteers ADD COLUMN IF NOT EXISTS reference    VARCHAR(30);
ALTER TABLE volunteers ADD COLUMN IF NOT EXISTS request_type VARCHAR(12) NOT NULL DEFAULT 'volunteer';
ALTER TABLE volunteers ADD COLUMN IF NOT EXISTS profession   VARCHAR(120);
ALTER TABLE volunteers ADD COLUMN IF NOT EXISTS skills       TEXT;
ALTER TABLE volunteers ADD COLUMN IF NOT EXISTS availability VARCHAR(150);

DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conname = 'volunteers_type_check') THEN
        ALTER TABLE volunteers ADD CONSTRAINT volunteers_type_check
            CHECK (request_type IN ('volunteer', 'member'));
    END IF;
END $$;

-- Références pour les anciennes candidatures (s'il y en a)
UPDATE volunteers SET reference = 'VOL-LEGACY-' || id WHERE reference IS NULL;
ALTER TABLE volunteers ALTER COLUMN reference SET NOT NULL;
CREATE UNIQUE INDEX IF NOT EXISTS idx_volunteers_reference ON volunteers(reference);
