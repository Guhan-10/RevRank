from service.performance import performance_score


def test_performance_score_formula(sample_car):
    # 81*0.4 + 112*0.3 + 24.8*0.2 - (649000/100000)*0.1
    assert performance_score(sample_car) == 70.31


def test_add_then_list_car(client, sample_car):
    res = client.post("/add-car", json=sample_car)
    assert res.status_code == 201
    assert res.get_json()["car"]["performance_score"] == 70.31

    cars = client.get("/cars").get_json()["cars"]
    assert len(cars) == 1
    assert cars[0]["car_name"] == "Swift"
    assert cars[0]["performance_score"] == 70.31


def test_client_cannot_set_score_or_id(client, sample_car):
    res = client.post("/add-car", json={**sample_car, "performance_score": 9999, "_id": "x"})
    assert res.status_code == 201
    assert res.get_json()["car"]["performance_score"] == 70.31


def test_delete_car(client, sample_car):
    car_id = client.post("/add-car", json=sample_car).get_json()["car"]["_id"]

    res = client.delete(f"/delete-car/{car_id}")
    assert res.status_code == 200
    assert client.get("/cars").get_json()["cars"] == []


def test_top_cars_sorted_by_score(client, sample_car):
    for name, hp in [("Slow", 60), ("Fast", 150), ("Mid", 100)]:
        client.post("/add-car", json={**sample_car, "car_name": name, "horsepower": hp})

    top = client.get("/top-cars").get_json()["top_cars"]
    assert [car["car_name"] for car in top] == ["Fast", "Mid", "Slow"]


def test_top_cars_empty_is_an_empty_list(client):
    res = client.get("/top-cars")
    assert res.status_code == 200
    assert res.get_json() == {"top_cars": []}


def add(client, car):
    return client.post("/add-car", json=car).get_json()["car"]["_id"]


def test_compare_by_id(client, sample_car):
    a = add(client, {**sample_car, "car_name": "A", "horsepower": 150})
    b = add(client, {**sample_car, "car_name": "B"})

    res = client.get(f"/car-compare/{a}/{b}")
    assert res.status_code == 200
    assert res.get_json() == {"message": "A is better than B", "winner_id": a}


def test_compare_two_cars_with_the_same_name(client, sample_car):
    old = add(client, {**sample_car, "year": 2019, "horsepower": 75})
    new = add(client, {**sample_car, "year": 2024, "horsepower": 89})

    body = client.get(f"/car-compare/{old}/{new}").get_json()
    assert body["winner_id"] == new
    assert body["message"] == ("Swift (Maruti Suzuki, 2024) is better than "
                               "Swift (Maruti Suzuki, 2019)")


def test_compare_names_with_a_slash(client, sample_car):
    a = add(client, {**sample_car, "car_name": "Model 3/Long Range", "horsepower": 150})
    b = add(client, {**sample_car, "car_name": "Swift"})

    body = client.get(f"/car-compare/{a}/{b}").get_json()
    assert body["message"] == "Model 3/Long Range is better than Swift"


def test_compare_equal_scores(client, sample_car):
    a = add(client, {**sample_car, "car_name": "A"})
    b = add(client, {**sample_car, "car_name": "B"})

    assert client.get(f"/car-compare/{a}/{b}").get_json()["winner_id"] is None
