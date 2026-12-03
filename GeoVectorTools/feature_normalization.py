"""Independent, pure normalization of approved source attributes.

Unknown keys are preserved as text. Missing and invalid numeric values become
None, never zero; the caller records conversion failures separately.
"""
from __future__ import annotations
import re

_NUMBER = re.compile(r'^\s*([+-]?(?:\d+(?:\.\d*)?|\.\d+))\s*(m|metres?|meters?|ft|feet|\')?\s*$', re.I)
_HEIGHT_RANGE = re.compile(
    r'^\s*(\d+(?:\.\d+)?)\s*[-–]\s*(\d+(?:\.\d+)?)\s*'
    r'(m|metres?|meters?|ft|feet|\')?\s*$', re.I)


def _to_meters(amount: float, unit: str | None) -> float:
    return amount * 0.3048 if unit and unit.lower() in {'ft', 'feet', "'"} else amount


def normalize_field(name: str, value):
    """Return (canonical value, invalid_conversion)."""
    if value is None or value == '':
        return None, False
    if name in {'ele', 'geyser:height'}:
        raw = str(value)
        match = _NUMBER.fullmatch(raw)
        if match:
            return _to_meters(float(match.group(1)), match.group(2)), False
        if name == 'geyser:height':
            # A range gives potential eruption height; use its upper endpoint.
            match = _HEIGHT_RANGE.fullmatch(raw)
            if match:
                return _to_meters(float(match.group(2)), match.group(3)), False
        return None, True
    if name == 'population':
        cleaned = str(value).replace(',', '').strip()
        if not cleaned.isdigit():
            return None, True
        return int(cleaned), False
    return value, False
