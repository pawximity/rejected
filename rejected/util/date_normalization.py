from datetime import datetime

from exceptions import ValidationError


def normalize_date(date: str) -> str:
    try:
        return datetime.strptime(date, "%m/%d/%Y").date().isoformat()
    except ValueError as exc:
        raise ValidationError(f"Invalid date format {date}") from exc
