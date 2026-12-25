CREATE TABLE industries (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL UNIQUE,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

ALTER TABLE applications ADD COLUMN industry_id INTEGER REFERENCES industries(id);

CREATE INDEX idx_applications_industry ON applications (industry_id);