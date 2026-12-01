from datetime import date

import pytest
from bson import ObjectId

from routes import car_routes

MISSING_ID = str(ObjectId())


def assert_error(res, status):
    assert res.status_code == status
    body = res.get_json()
    assert list(body) == ["error"]
    assert isinstance(body["error"], str) and body["error"]


@pytest.mark.parametrize("change, message", [
    ({"price": None}, "price must be a number"),
    ({"horsepower": "81"}, "horsepower must be a number"),
    ({"horsepower": True}, "horsepower must be a number"),
    ({"brand": ""}, "brand must be non-empty text"),
    ({"car_name": 42}, "car_name must be non-empty text"),
    ({"price": 0}, "Price must be greater than 0"),
    ({"year": 2024.5}, "Year must be a whole number"),
    ({"year": 1800}, f"Year must be between 1886 and {date.today().year + 1}"),
])
def test_add_car_rejects_invalid_values(client, sample_car, change, message):
    res = client.post("/add-car", json={**sample_car, **change})
    assert_error(res, 400)
    assert res.get_json()["error"] == message


def test_add_car_rejects_missing_field(client, sample_car):
    del sample_car["torque"]
    res = client.post("/add-car", json=sample_car)
    assert_error(res, 400)
    assert res.get_json()["error"] == "Missing field: torque"


@pytest.mark.parametrize("kwargs", [
    {"data": "not json", "content_type": "text/plain"},
    {"data": "{bad json", "content_type": "application/json"},
    {"json": ["a", "list"]},
])
def test_add_car_rejects_non_object_body(client, kwargs):
    assert_error(client.post("/add-car", **kwargs), 400)


def test_delete_invalid_id(client):
    assert_error(client.delete("/delete-car/not-an-id"), 400)


def test_delete_missing_car(client):
    assert_error(client.delete(f"/delete-car/{MISSING_ID}"), 404)


def test_update_invalid_id(client, sample_car):
    assert_error(client.put("/update-car/not-an-id", json=sample_car), 400)


def test_update_missing_car(client, sample_car):
    assert_error(client.put(f"/update-car/{MISSING_ID}", json=sample_car), 404)


def test_update_non_object_body(client, sample_car):
    car_id = client.post("/add-car", json=sample_car).get_json()["car"]["_id"]
    assert_error(client.put(f"/update-car/{car_id}", json=[1, 2]), 400)


def test_compare_missing_car(client, sample_car):
    car_id = client.post("/add-car", json=sample_car).get_json()["car"]["_id"]
    assert_error(client.get(f"/car-compare/{car_id}/{MISSING_ID}"), 404)


def test_compare_invalid_id(client):
    assert_error(client.get(f"/car-compare/Swift/{MISSING_ID}"), 400)


def test_compare_same_car_twice(client):
    assert_error(client.get(f"/car-compare/{MISSING_ID}/{MISSING_ID}"), 400)


def test_compare_by_post_is_gone(client):
    assert_error(client.post(f"/car-compare/{MISSING_ID}/{str(ObjectId())}"), 405)


def test_unknown_route_is_json(client):
    assert_error(client.get("/no-such-route"), 404)


def test_wrong_method_is_json(client):
    assert_error(client.get("/add-car"), 405)


def test_crash_is_json_500(client, monkeypatch):
    def boom(*args, **kwargs):
        raise RuntimeError("db exploded")

    monkeypatch.setattr(car_routes.cars, "find", boom)
    res = client.get("/cars")
    assert_error(res, 500)
    assert res.get_json()["error"] == "Internal server error"
