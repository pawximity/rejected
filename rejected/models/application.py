from dataclasses import dataclass


@dataclass
class Application:
    id: int
    company: str
    role: str
    applied_at: str | None
    resume_type_id: int
    source: str
    created_at: str
    updated_at: str
