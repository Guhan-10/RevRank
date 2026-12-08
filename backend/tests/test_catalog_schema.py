from datetime import date

import pytest
from pydantic import ValidationError

from catalog.schema import CarVariant

PETROL = {
    "brand": "Maruti Suzuki", "model": "Swift", "variant": "ZXi AMT", "model_year": 2025,
    "segment": "Hatchback", "body_type": "Hatchback", "fuel_type": "Petrol", "transmission": "AMT",
    "engine_cc": 1197, "power_bhp": 80.5, "torque_nm": 111.7, "kerb_weight_kg": 925,
    "arai_mileage": 25.75, "price_inr": 845000, "price_city": "Delhi", "price_date": "2026-12-01",
    "ncap_program": "Global NCAP", "ncap_stars": 4,
    "source_url": "https://www.marutisuzuki.com/swift", "collected_on": "2026-12-08",
}

EV = {
    **{k: v for k, v in PETROL.items() if k not in ("engine_cc", "arai_mileage")},
    "brand": "Tata", "model": "Nexon EV", "variant": "Empowered 45", "segment": "EV",
    "body_type": "SUV", "fuel_type": "Electric", "transmission": "Automatic",
    "range_km": 489, "battery_kwh": 46.08, "price_inr": 1699000, "kerb_weight_kg": 1550,
    "power_bhp": 142, "torque_nm": 215, "ncap_program": "Bharat NCAP", "ncap_stars": 5,
    "source_url": "https://ev.tata.cars/nexon/ev.html",
}


def test_valid_petrol_and_ev_rows():
    assert CarVariant(**PETROL).price_inr == 845000
    assert CarVariant(**EV).range_km == 489


def test_csv_style_strings_are_converted():
    row = {k: str(v) for k, v in PETROL.items()}
    car = CarVariant(**row)
    assert car.engine_cc == 1197 and car.collected_on == date(2026, 12, 8)


def test_untested_car_has_no_ncap_fields():
    row = {k: v for k, v in PETROL.items() if not k.startswith("ncap")}
    assert CarVariant(**row).ncap_stars is None


@pytest.mark.parametrize("field", ["brand", "variant", "power_bhp", "price_inr", "source_url", "collected_on"])
def test_missing_field_is_rejected(field):
    with pytest.raises(ValidationError):
        CarVariant(**{k: v for k, v in PETROL.items() if k != field})


@pytest.mark.parametrize("change", [
    {"power_bhp": "eighty"},
    {"engine_cc": "1.2 L"},
    {"price_inr": "₹8.45 lakh"},
    {"ncap_stars": "4 stars"},
    {"price_date": "Dec 2026"},
    {"source_url": "marutisuzuki dot com"},
    {"fuel_type": "Gasoline"},
    {"segment": "Crossover"},
    {"transmission": "Auto"},
])
def test_wrong_type_or_value_is_rejected(change):
    with pytest.raises(ValidationError):
        CarVariant(**{**PETROL, **change})


@pytest.mark.parametrize("change", [
    {"price_inr": 250000},        # under ₹3 lakh
    {"price_inr": 60_000_000},    # over ₹5 crore
    {"arai_mileage": 45},         # over 40 kmpl
    {"arai_mileage": 4},          # under 5 kmpl
    {"ncap_stars": 6},
    {"model_year": 2019},
    {"model_year": date.today().year + 2},
    {"collected_on": "2099-01-01"},
])
def test_out_of_range_is_rejected(change):
    with pytest.raises(ValidationError):
        CarVariant(**{**PETROL, **change})


def test_misspelt_column_is_rejected():
    row = {k: v for k, v in PETROL.items() if k != "torque_nm"}
    with pytest.raises(ValidationError, match="torque"):
        CarVariant(**{**row, "torqe_nm": 111.7})


@pytest.mark.parametrize("row, message", [
    ({**EV, "range_km": None}, "EVs need range_km and battery_kwh"),
    ({**EV, "engine_cc": 1200}, "EVs have no engine_cc"),
    ({**PETROL, "arai_mileage": None}, "need engine_cc and arai_mileage"),
    ({**PETROL, "range_km": 400}, "for EVs only"),
    ({**PETROL, "segment": "EV"}, "Electric cars go in the EV segment"),
    ({**EV, "segment": "SUV"}, "Electric cars go in the EV segment"),
    ({**PETROL, "ncap_stars": None}, "both ncap_program and ncap_stars"),
])
def test_fields_must_agree(row, message):
    with pytest.raises(ValidationError, match=message):
        CarVariant(**row)
