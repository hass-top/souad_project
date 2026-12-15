-- ============================================================
--  Base de données NADA - جمعية ندى لتنمية الأسرة المغربية
--  PostgreSQL — script idempotent (aucune perte de données)
-- ============================================================

-- Informations générales de l'association (clé / valeur bilingue)
CREATE TABLE IF NOT EXISTS settings (
    key        VARCHAR(60) PRIMARY KEY,
    value_ar   TEXT NOT NULL,
    value_fr   TEXT NOT NULL
);

-- Objectifs de l'association
CREATE TABLE IF NOT EXISTS goals (
    id         SERIAL PRIMARY KEY,
    text_ar    TEXT NOT NULL,
    text_fr    TEXT NOT NULL,
    icon       VARCHAR(40) DEFAULT 'star',
    position   INT DEFAULT 0
);

-- Groupes cibles
CREATE TABLE IF NOT EXISTS target_groups (
    id         SERIAL PRIMARY KEY,
    name_ar    VARCHAR(150) NOT NULL,
    name_fr    VARCHAR(150) NOT NULL,
    icon       VARCHAR(40) DEFAULT 'users',
    position   INT DEFAULT 0
);

-- Projets
CREATE TABLE IF NOT EXISTS projects (
    id              SERIAL PRIMARY KEY,
    slug            VARCHAR(80) UNIQUE NOT NULL,
    title_ar        VARCHAR(200) NOT NULL,
    title_fr        VARCHAR(200) NOT NULL,
    description_ar  TEXT NOT NULL,
    description_fr  TEXT NOT NULL,
    icon            VARCHAR(40) DEFAULT 'heart',
    color           VARCHAR(20) DEFAULT '#1f9d55',
    is_active       BOOLEAN DEFAULT TRUE,
    position        INT DEFAULT 0,
    created_at      TIMESTAMP DEFAULT NOW()
);

-- Activités
CREATE TABLE IF NOT EXISTS activities (
    id         SERIAL PRIMARY KEY,
    title_ar   TEXT NOT NULL,
    title_fr   TEXT NOT NULL,
    icon       VARCHAR(40) DEFAULT 'book',
    position   INT DEFAULT 0
);

-- Services
CREATE TABLE IF NOT EXISTS services (
    id         SERIAL PRIMARY KEY,
    title_ar   TEXT NOT NULL,
    title_fr   TEXT NOT NULL,
    icon       VARCHAR(40) DEFAULT 'hand',
    position   INT DEFAULT 0
);

-- Messages du formulaire de contact
CREATE TABLE IF NOT EXISTS contact_messages (
    id         SERIAL PRIMARY KEY,
    full_name  VARCHAR(150) NOT NULL,
    email      VARCHAR(150) NOT NULL,
    phone      VARCHAR(40),
    subject    VARCHAR(200),
    message    TEXT NOT NULL,
    lang       VARCHAR(2) DEFAULT 'ar',
    is_read    BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Demandes de bénévolat / adhésion
CREATE TABLE IF NOT EXISTS volunteers (
    id         SERIAL PRIMARY KEY,
    full_name  VARCHAR(150) NOT NULL,
    email      VARCHAR(150) NOT NULL,
    phone      VARCHAR(40) NOT NULL,
    city       VARCHAR(100),
    project_id INT REFERENCES projects(id) ON DELETE SET NULL,
    motivation TEXT,
    lang       VARCHAR(2) DEFAULT 'ar',
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_messages_created ON contact_messages(created_at DESC);
CREATE INDEX IF NOT EXISTS idx_volunteers_created ON volunteers(created_at DESC);
