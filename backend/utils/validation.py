import math
from datetime import date

TEXT_FIELDS = ["car_name", "brand", "vehicle_type", "engine_type", "transmission"]
NUMBER_FIELDS = ["engine_cc", "horsepower", "mileage", "price", "year", "torque"]


def max_year():
    # Next year's models are on sale before the year starts.
    return date.today().year + 1


def is_number(value):
    # bool is a subclass of int in Python, so rule it out explicitly.
    return (isinstance(value, (int, float)) and not isinstance(value, bool)
            and math.isfinite(value))


def validate_car(data):
    required_fields = ["car_name", "brand", "vehicle_type", "engine_type",
                       "engine_cc", "horsepower", "mileage", "price", "transmission", "year", "torque"]
    for field in required_fields:
        if field not in data:
            return False, f"Missing field: {field}"
    for field in TEXT_FIELDS:
        if not isinstance(data[field], str) or not data[field].strip():
            return False, f"{field} must be non-empty text"
    for field in NUMBER_FIELDS:
        if not is_number(data[field]):
            return False, f"{field} must be a number"
    if data["price"] <= 0:
        return False, "Price must be greater than 0"
    if data["engine_cc"] <= 0:
        return False, "Engine CC must be positive"
    if data["horsepower"] <= 0:
        return False, "Horsepower must be positive"
    if data["mileage"] < 0:
        return False, "Mileage cannot be negative"
    if data["year"] != int(data["year"]):
        return False, "Year must be a whole number"
    if data["year"] < 1886 or data["year"] > max_year():
        return False, f"Year must be between 1886 and {max_year()}"
    if data["torque"] <= 0:
        return False, "Torque must be positive"
    return True, "Valid data"
