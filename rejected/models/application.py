from dataclasses import dataclass


@dataclass
class Application:
    id: int
    company: str
    role: str
    applied_at: str | None
    resume_type_id: int
    source: str
    industry_id: int | None
    created_at: str
    updated_at: str
