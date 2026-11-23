def add(client, car):
    return client.post("/add-car", json=car).get_json()["car"]


def test_edit_horsepower_rescores(client, sample_car):
    car = add(client, sample_car)
    assert car["performance_score"] == 70.31

    res = client.put(f"/update-car/{car['_id']}", json={"horsepower": 120})
    assert res.status_code == 200
    # +39 hp * 0.4 = +15.6
    assert res.get_json()["car"]["performance_score"] == 85.91
    assert client.get("/cars").get_json()["cars"][0]["performance_score"] == 85.91


def test_partial_edit_keeps_other_fields(client, sample_car):
    car = add(client, sample_car)
    client.put(f"/update-car/{car['_id']}", json={"price": 700000})

    stored = client.get("/cars").get_json()["cars"][0]
    assert stored["price"] == 700000
    assert stored["car_name"] == "Swift"
    assert stored["horsepower"] == 81


def test_invalid_edit_is_rejected_and_car_unchanged(client, sample_car):
    car = add(client, sample_car)

    for bad in ({"horsepower": -5}, {"price": "cheap"}, {"brand": ""}):
        res = client.put(f"/update-car/{car['_id']}", json=bad)
        assert res.status_code == 400

    stored = client.get("/cars").get_json()["cars"][0]
    assert stored == car


def test_edit_cannot_set_score(client, sample_car):
    car = add(client, sample_car)
    res = client.put(f"/update-car/{car['_id']}", json={"performance_score": 9999})
    assert res.status_code == 200
    assert res.get_json()["car"]["performance_score"] == 70.31


def test_edited_car_moves_in_top_cars(client, sample_car):
    slow = add(client, {**sample_car, "car_name": "Slow", "horsepower": 60})
    add(client, {**sample_car, "car_name": "Fast", "horsepower": 150})

    client.put(f"/update-car/{slow['_id']}", json={"horsepower": 200})

    top = client.get("/top-cars").get_json()["top_cars"]
    assert [c["car_name"] for c in top] == ["Slow", "Fast"]
