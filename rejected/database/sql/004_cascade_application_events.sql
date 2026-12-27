CREATE TABLE application_events_new (
    id INTEGER PRIMARY KEY,
    application_id INTEGER NOT NULL,
    event_type TEXT NOT NULL,
    occurred_at TEXT NOT NULL,
    notes TEXT,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (application_id)
        REFERENCES applications(id)
        ON DELETE CASCADE
);

INSERT INTO application_events_new (
    id,
    application_id,
    event_type,
    occurred_at,
    notes,
    created_at,
    updated_at
)
SELECT
    id,
    application_id,
    event_type,
    occurred_at,
    notes,
    created_at,
    updated_at
FROM application_events;

DROP TABLE application_events;

ALTER TABLE application_events_new RENAME TO application_events;

CREATE INDEX idx_application_events_application ON application_events (application_id);