from datetime import datetime

from rejected.exceptions import ValidationError

SUPPORTED_DATE_FORMATS = (
    "%Y-%m-%d",
    "%m/%d/%Y",
)


def normalize_date(date_str: str) -> str:
    for date_format in SUPPORTED_DATE_FORMATS:
        try:
            return datetime.strptime(date_str, date_format).date().isoformat()
        except ValueError:
            continue
    raise ValidationError(
        f"Invalid date '{date_str}'. Expected YYYY-MM-DD or MM/DD/YYYY."
    )
