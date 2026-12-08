import csv

from catalog.coverage import coverage, format_report, read_catalog_csv
from catalog.schema import CarVariant
from tests.test_catalog_schema import EV, PETROL


def write_csv(path, rows):
    fields = list(CarVariant.model_fields)
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        for row in rows:
            writer.writerow({k: ("" if row.get(k) is None else row[k]) for k in fields})


def test_counts_per_segment_and_fuel(tmp_path):
    rows = [{**PETROL, "variant": f"V{i}"} for i in range(15)] + [EV, {**EV, "variant": "LR"}]
    write_csv(tmp_path / "cat.csv", rows)

    cars, errors = read_catalog_csv(tmp_path / "cat.csv")
    report = coverage(cars)

    assert errors == []
    assert report["by_segment"]["Hatchback"] == 15
    assert report["by_segment_fuel"][("EV", "Electric")] == 2
    assert "Hatchback" not in report["short"]
    assert report["short"]["EV"] == 13
    assert report["short"]["Sedan"] == 15


def test_bad_rows_are_reported_with_line_numbers(tmp_path):
    write_csv(tmp_path / "cat.csv", [PETROL, {**PETROL, "power_bhp": "eighty"}])

    cars, errors = read_catalog_csv(tmp_path / "cat.csv")
    text = format_report(cars, errors)

    assert len(cars) == 1
    assert errors[0][0] == 3
    assert "line 3:" in text and "1 rejected" in text
