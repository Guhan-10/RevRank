from bson import ObjectId
from bson.errors import InvalidId
from flask import Blueprint, jsonify, request
from service.performance import performance_score
from utils.validation import validate_car
from data_base import cars
car_bp = Blueprint("cars", __name__)

# Set by the server, never taken from the request body.
COMPUTED_FIELDS = ("_id", "performance_score")


def error(message, status):
    """Every error response has the same shape: {"error": "<message>"}."""
    return jsonify({"error": message}), status


def serialize(car):
    car["_id"] = str(car["_id"])
    return car


def parse_id(car_id):
    try:
        return ObjectId(car_id)
    except (InvalidId, TypeError):
        return None


def read_car_body():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return None
    return {k: v for k, v in data.items() if k not in COMPUTED_FIELDS}


@car_bp.route("/add-car", methods=["POST"])
def add_car():
    data = read_car_body()
    if data is None:
        return error("Request body must be a JSON object", 400)
    valid, msg = validate_car(data)
    if not valid:
        return error(msg, 400)
    data["performance_score"] = performance_score(data)
    cars.insert_one(data)
    return {"message": "car added successfully :)", "car": serialize(data)}, 201


@car_bp.route("/cars", methods=["GET"])
def get_cars():
    return {"cars": [serialize(car) for car in cars.find()]}


@car_bp.route("/delete-car/<car_id>", methods=["DELETE"])
def delete_car(car_id):
    oid = parse_id(car_id)
    if oid is None:
        return error("Invalid car id", 400)
    result = cars.delete_one({"_id": oid})
    if result.deleted_count == 0:
        return error("Car not found", 404)
    return {"message": "car deleted successfully :)"}


@car_bp.route("/update-car/<car_id>", methods=["PUT"])
def update_car(car_id):
    oid = parse_id(car_id)
    if oid is None:
        return error("Invalid car id", 400)
    changes = read_car_body()
    if changes is None:
        return error("Request body must be a JSON object", 400)
    car = cars.find_one({"_id": oid})
    if car is None:
        return error("Car not found", 404)

    # Validate the car as it will be after the edit, then re-score it,
    # so a partial edit can't leave bad data or a stale score behind.
    updated = {k: v for k, v in car.items() if k not in COMPUTED_FIELDS}
    updated.update(changes)
    valid, msg = validate_car(updated)
    if not valid:
        return error(msg, 400)
    updated["performance_score"] = performance_score(updated)
    cars.update_one({"_id": oid}, {"$set": updated})
    return {"message": "car updated successfully :)", "car": serialize({"_id": oid, **updated})}


@car_bp.route("/top-cars")
def top_cars():
    result = cars.find().sort("performance_score", -1).limit(5)
    return {"top_cars": [serialize(car) for car in result]}


def compare_label(car, other):
    # Same name on both sides: add brand and year so the message says which is which.
    if car["car_name"] == other["car_name"]:
        return f"{car['car_name']} ({car['brand']}, {car['year']})"
    return car["car_name"]


@car_bp.route("/car-compare/<car_id1>/<car_id2>", methods=["GET"])
def car_compare(car_id1, car_id2):
    oid1, oid2 = parse_id(car_id1), parse_id(car_id2)
    if oid1 is None or oid2 is None:
        return error("Invalid car id", 400)
    if oid1 == oid2:
        return error("Pick two different cars to compare", 400)
    car1 = cars.find_one({"_id": oid1})
    car2 = cars.find_one({"_id": oid2})
    if not car1 or not car2:
        return error("One or both cars not found", 404)

    name1, name2 = compare_label(car1, car2), compare_label(car2, car1)
    score1 = car1.get("performance_score", 0)
    score2 = car2.get("performance_score", 0)
    if score1 > score2:
        return {"message": f"{name1} is better than {name2}", "winner_id": car_id1}
    if score1 < score2:
        return {"message": f"{name2} is better than {name1}", "winner_id": car_id2}
    return {"message": f"{name1} and {name2} are equally good :)", "winner_id": None}
