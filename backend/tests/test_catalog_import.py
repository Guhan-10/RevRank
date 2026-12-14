import csv
import io

import mongomock
import pytest

from catalog.importer import TEMPLATE_COLUMNS, CatalogImportError, parse_csv, run_import
from tests.test_catalog_schema import EV, PETROL


def template_row(car):
    """A schema-style test row written the way data entry fills the template."""
    row = {k: v for k, v in car.items() if k not in ("power_bhp", "torque_nm")}
    row["power"] = f"{car['power_bhp']} bhp"
    row["torque"] = f"{car['torque_nm']} Nm"
    return row


def to_csv(rows, columns=TEMPLATE_COLUMNS):
    out = io.StringIO()
    writer = csv.DictWriter(out, fieldnames=columns, extrasaction="ignore")
    writer.writeheader()
    for row in rows:
        writer.writerow({k: ("" if row.get(k) is None else row[k]) for k in columns})
    return out.getvalue()


@pytest.fixture
def collection():
    return mongomock.MongoClient().db.catalog


def test_template_file_matches_columns():
    from pathlib import Path
    header = (Path(__file__).resolve().parents[1] / "catalog" / "template.csv").read_text().strip()
    assert header.split(",") == TEMPLATE_COLUMNS


def test_published_units_are_converted_and_kept():
    row = {**template_row(PETROL), "power": "82 PS @ 5700 rpm", "torque": "11.4 kgm", "price_inr": "8.45 lakh"}
    cars, errors = parse_csv(to_csv([row]))
    assert errors == []
    car = cars[0]
    assert car.power_bhp == 80.9 and car.torque_nm == 111.8 and car.price_inr == 845000
    assert car.power_published == "82 PS @ 5700 rpm" and car.torque_published == "11.4 kgm"


def test_bad_rows_are_listed_by_line_with_field_names():
    rows = [template_row(PETROL),
            {**template_row(PETROL), "variant": "VXi", "power": "82"},
            {**template_row(PETROL), "variant": "LXi", "price_inr": "2 lakh"},
            {**template_row(EV), "arai_mileage": 20}]
    cars, errors = parse_csv(to_csv(rows))
    assert len(cars) == 1
    assert [line for line, _ in errors] == [3, 4, 5]
    assert errors[0][1].startswith("power: power must be a number and a unit")
    assert "power_bhp" not in errors[0][1]  # not reported twice
    assert errors[1][1].startswith("price_inr:")
    assert "EVs have no engine_cc or arai_mileage" in errors[2][1]


def test_duplicates_ignore_case_and_spaces():
    dupe = {**template_row(PETROL), "brand": "maruti  suzuki", "variant": " zxi amt "}
    cars, errors = parse_csv(to_csv([template_row(PETROL), dupe]))
    assert errors == [(3, "duplicate of line 2 (same brand, model, variant and year)")]


def test_same_variant_different_year_is_not_a_duplicate():
    _, errors = parse_csv(to_csv([template_row(PETROL), {**template_row(PETROL), "model_year": 2024}]))
    assert errors == []


def test_header_problems_are_reported_once():
    columns = [c for c in TEMPLATE_COLUMNS if c != "torque"] + ["colour"]
    cars, errors = parse_csv(to_csv([template_row(PETROL)], columns))
    assert cars == []
    assert errors == [(1, "Header doesn't match catalog/template.csv: missing columns: torque; unknown columns: colour")]


def test_blank_lines_and_excel_bom_are_fine():
    text = "﻿" + to_csv([template_row(PETROL)]) + ",,,,,,,,,,,,,,,,,,,,,\n\n"
    cars, errors = parse_csv(text)
    assert errors == [] and len(cars) == 1


def test_empty_csv_is_an_error():
    assert parse_csv(to_csv([]))[1] == [(1, "The CSV has no car rows")]


def test_extra_cells_are_an_error():
    text = to_csv([template_row(PETROL)]).rstrip("\r\n") + ",surprise\r\n"
    assert parse_csv(text)[1] == [(2, "row has more cells than the header")]


def test_one_bad_row_blocks_the_whole_import(collection):
    text = to_csv([template_row(PETROL), {**template_row(EV), "battery_kwh": None}])
    with pytest.raises(CatalogImportError) as e:
        run_import(text, collection)
    assert e.value.errors[0][0] == 3
    assert collection.count_documents({}) == 0


def test_import_is_repeatable_and_mirrors_the_csv(collection):
    text = to_csv([template_row(PETROL), template_row(EV)])
    _, first = run_import(text, collection)
    assert first == {"inserted": 2, "updated": 0, "unchanged": 0, "removed": 0, "total": 2}
    swift_id = collection.find_one({"model": "Swift"})["_id"]

    _, again = run_import(text, collection)
    assert again == {"inserted": 0, "updated": 0, "unchanged": 2, "removed": 0, "total": 2}

    cheaper = {**template_row(PETROL), "price_inr": "8.29 lakh"}
    _, edit = run_import(to_csv([cheaper]), collection)
    assert edit == {"inserted": 0, "updated": 1, "unchanged": 0, "removed": 1, "total": 1}
    swift = collection.find_one({"model": "Swift"})
    assert swift["_id"] == swift_id and swift["price_inr"] == 829000
    assert collection.count_documents({}) == 1


def test_dry_run_writes_nothing(collection):
    _, counts = run_import(to_csv([template_row(PETROL)]), collection, dry_run=True)
    assert counts["inserted"] == 1
    assert collection.count_documents({}) == 0


def test_stored_row_uses_plain_json_values(collection):
    run_import(to_csv([template_row(EV)]), collection)
    row = collection.find_one({})
    assert row["collected_on"] == "2026-12-08"
    assert row["source_url"] == "https://ev.tata.cars/nexon/ev.html"
    assert row["catalog_key"] == "tata | nexon ev | empowered 45 | 2025"


# --- HTTP endpoint ---

TOKEN = "test-token"


@pytest.fixture
def token(monkeypatch):
    monkeypatch.setenv("CATALOG_IMPORT_TOKEN", TOKEN)


def post_csv(client, text, token=TOKEN, query=""):
    headers = {"Content-Type": "text/csv"}
    if token:
        headers["X-Import-Token"] = token
    return client.post("/catalog/import" + query, data=text.encode("utf-8"), headers=headers)


def test_import_is_off_without_a_token_setting(client, monkeypatch):
    monkeypatch.delenv("CATALOG_IMPORT_TOKEN", raising=False)
    res = post_csv(client, to_csv([template_row(PETROL)]))
    assert res.status_code == 403 and "turned off" in res.get_json()["error"]


def test_import_needs_the_right_token(client, token):
    assert post_csv(client, to_csv([template_row(PETROL)]), token=None).status_code == 401
    assert post_csv(client, to_csv([template_row(PETROL)]), token="wrong").status_code == 401


def test_import_endpoint_and_list(client, mongo, token):
    res = post_csv(client, to_csv([template_row(PETROL), template_row(EV)]))
    assert res.status_code == 200
    assert res.get_json()["inserted"] == 2 and res.get_json()["dry_run"] is False

    listed = client.get("/catalog").get_json()
    assert listed["count"] == 2
    assert [c["model"] for c in listed["cars"]] == ["Swift", "Nexon EV"]
    assert "catalog_key" not in listed["cars"][0] and isinstance(listed["cars"][0]["_id"], str)


def test_import_endpoint_accepts_a_file_upload(client, mongo, token):
    data = {"file": (io.BytesIO(to_csv([template_row(PETROL)]).encode()), "catalog.csv")}
    res = client.post("/catalog/import?dry_run=1", data=data, headers={"X-Import-Token": TOKEN},
                      content_type="multipart/form-data")
    assert res.status_code == 200 and res.get_json()["dry_run"] is True
    assert mongo.test_db.catalog.count_documents({}) == 0


def test_import_endpoint_reports_row_errors(client, mongo, token):
    res = post_csv(client, to_csv([template_row(PETROL), {**template_row(PETROL), "kerb_weight_kg": 90}]))
    body = res.get_json()
    assert res.status_code == 400
    assert "nothing was imported" in body["error"]
    assert body["row_errors"][0]["line"] == 3 and body["row_errors"][0]["message"].startswith("kerb_weight_kg:")
    assert mongo.test_db.catalog.count_documents({}) == 0


def test_import_endpoint_rejects_non_utf8(client, token):
    res = client.post("/catalog/import", data="brand\nCitroën".encode("latin-1"),
                      headers={"X-Import-Token": TOKEN, "Content-Type": "text/csv"})
    assert res.status_code == 400 and "UTF-8" in res.get_json()["error"]
