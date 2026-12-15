-- NADA Association - Database Schema
-- All tables required by the application (beyond the SQLAlchemy User model)
-- Compatible with both SQLite (testing) and PostgreSQL (production)

CREATE TABLE IF NOT EXISTS settings (
    id INTEGER PRIMARY KEY,
    key VARCHAR(100) UNIQUE NOT NULL,
    value_ar TEXT,
    value_fr TEXT
);

CREATE TABLE IF NOT EXISTS projects (
    id INTEGER PRIMARY KEY,
    slug VARCHAR(100) UNIQUE NOT NULL,
    title_ar VARCHAR(200) NOT NULL,
    title_fr VARCHAR(200) NOT NULL,
    description_ar TEXT,
    description_fr TEXT,
    icon VARCHAR(50) DEFAULT 'heart',
    color VARCHAR(7) DEFAULT '#1f9d55',
    position INTEGER DEFAULT 0,
    is_active BOOLEAN DEFAULT TRUE
);

CREATE TABLE IF NOT EXISTS target_groups (
    id INTEGER PRIMARY KEY,
    name_ar VARCHAR(200) NOT NULL,
    name_fr VARCHAR(200) NOT NULL,
    position INTEGER DEFAULT 0
);

CREATE TABLE IF NOT EXISTS activities (
    id INTEGER PRIMARY KEY,
    title_ar VARCHAR(200) NOT NULL,
    title_fr VARCHAR(200) NOT NULL,
    description_ar TEXT,
    description_fr TEXT,
    position INTEGER DEFAULT 0,
    is_active BOOLEAN DEFAULT TRUE
);

CREATE TABLE IF NOT EXISTS services (
    id INTEGER PRIMARY KEY,
    title_ar VARCHAR(200) NOT NULL,
    title_fr VARCHAR(200) NOT NULL,
    description_ar TEXT,
    description_fr TEXT,
    position INTEGER DEFAULT 0,
    is_active BOOLEAN DEFAULT TRUE
);

CREATE TABLE IF NOT EXISTS contact_messages (
    id INTEGER PRIMARY KEY,
    full_name VARCHAR(150) NOT NULL,
    email VARCHAR(150) NOT NULL,
    phone VARCHAR(40),
    subject VARCHAR(200),
    message TEXT NOT NULL,
    lang VARCHAR(2) DEFAULT 'ar',
    user_id INTEGER REFERENCES users(id),
    is_read BOOLEAN DEFAULT FALSE,
    reply TEXT,
    replied_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS volunteers (
    id INTEGER PRIMARY KEY,
    reference VARCHAR(50) UNIQUE NOT NULL,
    request_type VARCHAR(20) DEFAULT 'volunteer',
    full_name VARCHAR(150) NOT NULL,
    email VARCHAR(150),
    phone VARCHAR(40),
    city VARCHAR(100),
    project_id INTEGER REFERENCES projects(id),
    profession VARCHAR(120),
    skills TEXT,
    availability VARCHAR(150),
    motivation TEXT,
    lang VARCHAR(2) DEFAULT 'ar',
    user_id INTEGER REFERENCES users(id),
    status VARCHAR(20) DEFAULT 'pending',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS beneficiary_requests (
    id INTEGER PRIMARY KEY,
    reference VARCHAR(50) UNIQUE NOT NULL,
    full_name VARCHAR(150) NOT NULL,
    phone VARCHAR(40),
    email VARCHAR(150),
    city VARCHAR(100),
    address TEXT,
    target_group_id INTEGER REFERENCES target_groups(id),
    need_type VARCHAR(200),
    description TEXT,
    family_size INTEGER,
    children_ages VARCHAR(200),
    consent BOOLEAN DEFAULT FALSE,
    lang VARCHAR(2) DEFAULT 'ar',
    status VARCHAR(20) DEFAULT 'new',
    admin_notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS goals (
    id INTEGER PRIMARY KEY,
    title_ar VARCHAR(200) NOT NULL,
    title_fr VARCHAR(200) NOT NULL,
    description_ar TEXT,
    description_fr TEXT,
    position INTEGER DEFAULT 0
);

-- Indexes for common queries
CREATE INDEX IF NOT EXISTS idx_contact_messages_user_id ON contact_messages(user_id);
CREATE INDEX IF NOT EXISTS idx_contact_messages_created_at ON contact_messages(created_at);
CREATE INDEX IF NOT EXISTS idx_volunteers_user_id ON volunteers(user_id);
CREATE INDEX IF NOT EXISTS idx_volunteers_status ON volunteers(status);
CREATE INDEX IF NOT EXISTS idx_volunteers_project_id ON volunteers(project_id);
CREATE INDEX IF NOT EXISTS idx_beneficiary_requests_status ON beneficiary_requests(status);
CREATE INDEX IF NOT EXISTS idx_projects_slug ON projects(slug);
CREATE INDEX IF NOT EXISTS idx_projects_is_active ON projects(is_active);