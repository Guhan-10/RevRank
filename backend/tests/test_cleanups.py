from datetime import date

import data_base
from utils import validation


def test_next_model_year_is_allowed(client, sample_car):
    next_year = date.today().year + 1
    assert client.post("/add-car", json={**sample_car, "year": next_year}).status_code == 201
    assert client.post("/add-car", json={**sample_car, "year": next_year + 1}).status_code == 400


def test_year_limit_follows_the_date(client, sample_car, monkeypatch):
    class FakeDate(date):
        @classmethod
        def today(cls):
            return date(2030, 6, 1)

    monkeypatch.setattr(validation, "date", FakeDate)
    assert client.post("/add-car", json={**sample_car, "year": 2031}).status_code == 201
    res = client.post("/add-car", json={**sample_car, "year": 2032})
    assert res.get_json() == {"error": "Year must be between 1886 and 2031"}


def test_database_name_is_spelled_right():
    assert data_base.db.name == "car_performance_analyzer"


def test_readme_api_table_matches_the_routes():
    import re
    from pathlib import Path

    from app import app

    readme = (Path(__file__).resolve().parents[2] / "README.md").read_text()
    documented = set(re.findall(r"^\| (GET|POST|PUT|DELETE) +\| `([^`]+)`", readme, re.M))

    served = set()
    for rule in app.url_map.iter_rules():
        if rule.endpoint in ("static", "home"):
            continue
        path = re.sub(r"<(?:\w+:)?(\w+)>", r"<\1>", rule.rule)
        served |= {(m, path) for m in rule.methods - {"HEAD", "OPTIONS"}}

    assert documented == served
