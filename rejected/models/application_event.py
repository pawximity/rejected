from dataclasses import dataclass


@dataclass
class ApplicationEvent:
    id: int
    application_id: int
    event_type: str
    occurred_at: str
    notes: str | None
    created_at: str
    updated_at: str
