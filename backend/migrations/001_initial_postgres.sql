-- PostgreSQL Initial Schema Migration for Petition Triage Engine
-- Run: psql -U postgres -d petition_triage -f 001_initial_postgres.sql

CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    full_name VARCHAR(150) NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    role VARCHAR(30) NOT NULL DEFAULT 'citizen',
    department VARCHAR(60),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_users_email ON users (email);

CREATE TABLE IF NOT EXISTS petitions (
    id SERIAL PRIMARY KEY,
    petition_id VARCHAR(32) UNIQUE NOT NULL,
    original_text TEXT NOT NULL,
    cleaned_text TEXT NOT NULL,
    language_hint VARCHAR(32),
    detected_language VARCHAR(32) NOT NULL DEFAULT 'en',
    language_name VARCHAR(64) NOT NULL DEFAULT 'English',
    language_confidence DOUBLE PRECISION NOT NULL DEFAULT 1.0,
    is_supported_language BOOLEAN NOT NULL DEFAULT TRUE,
    location VARCHAR(255) NOT NULL DEFAULT '',
    ward VARCHAR(80),
    city VARCHAR(80),
    lat DOUBLE PRECISION,
    lng DOUBLE PRECISION,
    citizen_name VARCHAR(120),
    citizen_contact VARCHAR(150),
    user_id INTEGER REFERENCES users(id) ON DELETE SET NULL,
    predicted_department VARCHAR(60) NOT NULL,
    department_confidence DOUBLE PRECISION NOT NULL,
    department_probabilities_json TEXT NOT NULL DEFAULT '{}',
    predicted_urgency VARCHAR(30) NOT NULL,
    urgency_confidence DOUBLE PRECISION NOT NULL,
    urgency_reason TEXT NOT NULL,
    summary TEXT NOT NULL,
    needs_human_review BOOLEAN NOT NULL DEFAULT FALSE,
    review_reasons_json TEXT NOT NULL DEFAULT '[]',
    model_mode VARCHAR(20) NOT NULL DEFAULT 'ml',
    assigned_department VARCHAR(60) NOT NULL,
    final_urgency VARCHAR(30) NOT NULL,
    assigned_officer VARCHAR(120),
    status VARCHAR(40) NOT NULL DEFAULT 'Submitted',
    embedding_json TEXT NOT NULL DEFAULT '[]',
    duplicate_of_id VARCHAR(32),
    duplicates_json TEXT NOT NULL DEFAULT '[]',
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_petitions_pid ON petitions (petition_id);
CREATE INDEX IF NOT EXISTS idx_petitions_dept ON petitions (assigned_department);
CREATE INDEX IF NOT EXISTS idx_petitions_urgency ON petitions (final_urgency);
CREATE INDEX IF NOT EXISTS idx_petitions_status ON petitions (status);
CREATE INDEX IF NOT EXISTS idx_petitions_review ON petitions (needs_human_review);

CREATE TABLE IF NOT EXISTS action_history (
    id SERIAL PRIMARY KEY,
    petition_id VARCHAR(32) NOT NULL REFERENCES petitions(petition_id) ON DELETE CASCADE,
    actor_email VARCHAR(255) NOT NULL,
    actor_role VARCHAR(30) NOT NULL,
    action_type VARCHAR(60) NOT NULL,
    old_value VARCHAR(255),
    new_value VARCHAR(255),
    note TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_action_history_pid ON action_history (petition_id);

CREATE TABLE IF NOT EXISTS notifications (
    id SERIAL PRIMARY KEY,
    petition_id VARCHAR(32) NOT NULL REFERENCES petitions(petition_id) ON DELETE CASCADE,
    recipient_contact VARCHAR(150),
    channel VARCHAR(40) NOT NULL DEFAULT 'in_app',
    message TEXT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_notifications_pid ON notifications (petition_id);
