"""Schema v2: one row of the Indian car catalogue (Stage 2.1).

One row = one variant of one model year, e.g. "Maruti Suzuki Swift ZXi AMT, 2025".
Field units and allowed values are listed in docs/catalog-fields.md.
"""
from datetime import date
from typing import Annotated, Literal, Optional

from pydantic import BaseModel, ConfigDict, Field, HttpUrl, model_validator

from utils.validation import max_year

Segment = Literal["Hatchback", "Sedan", "Compact SUV", "SUV", "MUV", "EV"]
BodyType = Literal["Hatchback", "Sedan", "SUV", "MUV"]
FuelType = Literal["Petrol", "Diesel", "CNG", "Hybrid", "Electric"]
Transmission = Literal["Manual", "AMT", "iMT", "Automatic", "CVT", "DCT"]
NcapProgram = Literal["Bharat NCAP", "Global NCAP"]

Text = Annotated[str, Field(min_length=1, max_length=80)]


class CarVariant(BaseModel):
    # extra="forbid" turns a misspelt CSV column into an error instead of silently dropping it.
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    brand: Text
    model: Text
    variant: Text
    model_year: int = Field(ge=2020)
    segment: Segment
    body_type: BodyType
    fuel_type: FuelType
    transmission: Transmission

    engine_cc: Optional[int] = Field(default=None, ge=600, le=5000)
    power_bhp: float = Field(ge=30, le=700)
    torque_nm: float = Field(ge=50, le=1000)
    # The figures as the source printed them ("118 PS @ 6000 rpm"), kept for the accuracy check.
    power_published: Optional[Text] = None
    torque_published: Optional[Text] = None
    kerb_weight_kg: int = Field(ge=500, le=3500)

    # ARAI-certified figure: km per litre, or km per kg for CNG. Not used for EVs.
    arai_mileage: Optional[float] = Field(default=None, ge=5, le=40)
    # EVs only: certified range and usable battery size.
    range_km: Optional[float] = Field(default=None, ge=100, le=1000)
    battery_kwh: Optional[float] = Field(default=None, ge=10, le=150)

    # Ex-showroom price in rupees, ₹3 lakh to ₹5 crore, in one reference city.
    price_inr: int = Field(ge=300_000, le=50_000_000)
    price_city: Text
    price_date: date

    # Adult occupant stars from the program that tested this model; both empty if untested.
    ncap_program: Optional[NcapProgram] = None
    ncap_stars: Optional[int] = Field(default=None, ge=0, le=5)

    source_url: HttpUrl
    collected_on: date

    @model_validator(mode="after")
    def check_consistency(self):
        electric = self.fuel_type == "Electric"
        if electric != (self.segment == "EV"):
            raise ValueError("Electric cars go in the EV segment, and only electric cars do")
        if electric:
            if self.range_km is None or self.battery_kwh is None:
                raise ValueError("EVs need range_km and battery_kwh")
            if self.engine_cc is not None or self.arai_mileage is not None:
                raise ValueError("EVs have no engine_cc or arai_mileage")
        else:
            if self.engine_cc is None or self.arai_mileage is None:
                raise ValueError(f"{self.fuel_type} cars need engine_cc and arai_mileage")
            if self.range_km is not None or self.battery_kwh is not None:
                raise ValueError("range_km and battery_kwh are for EVs only")
        if (self.ncap_program is None) != (self.ncap_stars is None):
            raise ValueError("Give both ncap_program and ncap_stars, or neither")
        if self.model_year > max_year():
            raise ValueError(f"model_year can't be later than {max_year()}")
        today = date.today()
        if self.collected_on > today or self.price_date > today:
            raise ValueError("collected_on and price_date can't be in the future")
        return self
