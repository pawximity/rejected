CREATE TABLE applications_new (
    id INTEGER PRIMARY KEY,
    company TEXT NOT NULL,
    role TEXT NOT NULL,
    applied_at TEXT,
    resume_type_id INTEGER,
    source TEXT,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (resume_type_id) REFERENCES resume_types(id)
);

INSERT INTO applications_new (
    id,
    company,
    role,
    applied_at,
    resume_type_id,
    source,
    created_at,
    updated_at
)
SELECT
    id,
    company,
    role,
    applied_at,
    resume_type_id,
    source,
    created_at,
    updated_at
FROM applications;

DROP TABLE applications;

ALTER TABLE applications_new RENAME TO applications;

CREATE INDEX idx_applications_resume_type ON applications (resume_type_id);