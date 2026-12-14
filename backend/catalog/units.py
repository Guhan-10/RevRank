"""Unit converters for catalogue data entry (Stage 2.5).

Brochures publish power in PS, bhp or kW and torque in Nm or kgm, often with the
rpm after it ("118 PS @ 6000 rpm"). Data entry copies the value as published; these
functions turn it into the stored units (bhp, Nm, whole rupees).
"""
import re

PS_TO_BHP = 0.986
KW_TO_BHP = 1.341
KGM_TO_NM = 9.807

# Keys are lower case; the names in error messages are spelt as brochures print them.
POWER_UNITS = {"bhp": 1.0, "hp": 1.0, "ps": PS_TO_BHP, "kw": KW_TO_BHP}
TORQUE_UNITS = {"nm": 1.0, "kgm": KGM_TO_NM}
UNIT_NAMES = {"bhp": "bhp", "hp": "hp", "ps": "PS", "kw": "kW", "nm": "Nm", "kgm": "kgm"}
PRICE_UNITS = {"lakh": 100_000, "lakhs": 100_000, "crore": 10_000_000, "crores": 10_000_000}

# "118 PS", "88.5bhp", "11.5 kgm @ 4400 rpm", "113 Nm @ 4,400 rpm"
_VALUE_WITH_UNIT = re.compile(r"^\s*(\d+(?:\.\d+)?)\s*([a-zA-Z]+)\s*(?:@.*)?$")


def _convert(text, units, what):
    match = _VALUE_WITH_UNIT.match(str(text))
    names = ", ".join(UNIT_NAMES[u] for u in units)
    if not match:
        raise ValueError(f"{what} must be a number and a unit ({names}), e.g. '118 PS', not {text!r}")
    value, unit = float(match.group(1)), match.group(2).lower()
    if unit not in units:
        raise ValueError(f"{what} unit must be one of {names}, not {match.group(2)!r}")
    return round(value * units[unit], 1)


def power_to_bhp(text):
    """'118 PS @ 6000 rpm' -> 116.3"""
    return _convert(text, POWER_UNITS, "power")


def torque_to_nm(text):
    """'11.5 kgm' -> 112.8"""
    return _convert(text, TORQUE_UNITS, "torque")


def price_to_inr(text):
    """'₹6,49,000', '649000', '6.49 lakh' or '1.2 crore' -> whole rupees."""
    cleaned = str(text).replace("₹", "").replace("Rs.", "").replace("Rs", "").replace(",", "").strip().lower()
    match = re.fullmatch(r"(\d+(?:\.\d+)?)\s*([a-z]*)", cleaned)
    if not match or (match.group(2) and match.group(2) not in PRICE_UNITS):
        raise ValueError(f"price must be rupees or lakh/crore, e.g. '849000' or '8.49 lakh', not {text!r}")
    value = float(match.group(1)) * PRICE_UNITS.get(match.group(2), 1)
    return round(value)
