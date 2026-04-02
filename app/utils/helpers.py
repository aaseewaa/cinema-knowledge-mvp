from __future__ import annotations

from datetime import date
from typing import Any, Optional


def parse_date(value: Any) -> Optional[date]:
    if not value or value in {'N/A', ''}:
        return None
    if isinstance(value, date):
        return value
    try:
        return date.fromisoformat(str(value))
    except ValueError:
        return None


def parse_runtime_minutes(runtime_str: Optional[str]) -> Optional[int]:
    if not runtime_str or runtime_str == 'N/A':
        return None
    digits = ''.join(ch for ch in runtime_str if ch.isdigit())
    return int(digits) if digits else None


def safe_float(value: Any) -> Optional[float]:
    if value in (None, '', 'N/A'):
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None
