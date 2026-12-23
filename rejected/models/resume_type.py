from dataclasses import dataclass


@dataclass
class ResumeType:
    id: int
    name: str
    created_at: str
    updated_at: str
