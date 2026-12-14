"""Catalogue import: spreadsheet -> CSV -> MongoDB (Stage 2.4).

The CSV is the source of truth. An import checks every row first and writes nothing
if any row fails, so bad rows get fixed in the spreadsheet instead of forced in.
When every row passes, the `catalog` collection is made to match the CSV: new rows
are added, changed rows updated (keeping their _id) and rows no longer in the CSV
removed. Running the same CSV twice changes nothing.

Run from backend/:  python -m catalog.importer catalog/catalog.csv [--dry-run]
"""
import csv
import io
import sys

from pydantic import ValidationError

from catalog.schema import CarVariant
from catalog.units import power_to_bhp, price_to_inr, torque_to_nm

# Column order of catalog/template.csv. `power` and `torque` are copied as published
# ("118 PS @ 6000 rpm"); `price_inr` may be "8.49 lakh" or "₹8,49,000".
TEMPLATE_COLUMNS = [
    "brand", "model", "variant", "model_year", "segment", "body_type", "fuel_type", "transmission",
    "engine_cc", "power", "torque", "kerb_weight_kg", "arai_mileage", "range_km", "battery_kwh",
    "price_inr", "price_city", "price_date", "ncap_program", "ncap_stars", "source_url", "collected_on",
]

CONVERTERS = {
    # CSV column: (stored field, converter, field that keeps the published text)
    "power": ("power_bhp", power_to_bhp, "power_published"),
    "torque": ("torque_nm", torque_to_nm, "torque_published"),
    "price_inr": ("price_inr", price_to_inr, None),
}


class CatalogImportError(Exception):
    """Raised by run_import when rows fail; .errors is [(line, message)]."""

    def __init__(self, errors):
        super().__init__(f"{len(errors)} problem(s) in the CSV")
        self.errors = errors


def catalog_key(car):
    """Duplicate key: brand + model + variant + model year, ignoring case and extra spaces."""
    parts = [" ".join(str(p).split()).casefold() for p in (car.brand, car.model, car.variant)]
    return " | ".join(parts + [str(car.model_year)])


def _row_to_variant(row):
    """Convert one CSV row (empty cells already None) into a CarVariant. Returns (car, errors)."""
    data, errors, failed_fields = {}, [], set()
    for column, value in row.items():
        if column not in CONVERTERS:
            data[column] = value
            continue
        field, convert, published_field = CONVERTERS[column]
        if published_field:
            data[published_field] = value
        try:
            data[field] = None if value is None else convert(value)
        except ValueError as e:
            errors.append(f"{column}: {e}")
            failed_fields.add(field)
    try:
        car = CarVariant(**data)
    except ValidationError as e:
        for err in e.errors():
            field = str(err["loc"][0]) if err["loc"] else ""
            if field in failed_fields:
                continue  # already reported by the converter
            message = err["msg"].removeprefix("Value error, ")
            errors.append(f"{field}: {message}" if field else message)
        car = None
    return (None if errors else car), errors


def parse_csv(text):
    """Check a whole CSV. Returns (cars, errors); errors is [(line number, message)]."""
    reader = csv.DictReader(io.StringIO(text.lstrip("﻿")))
    header = [h.strip() for h in (reader.fieldnames or [])]
    missing = [c for c in TEMPLATE_COLUMNS if c not in header]
    unknown = [h for h in header if h not in TEMPLATE_COLUMNS]
    if missing or unknown:
        problems = []
        if missing:
            problems.append("missing columns: " + ", ".join(missing))
        if unknown:
            problems.append("unknown columns: " + ", ".join(unknown))
        return [], [(1, "Header doesn't match catalog/template.csv: " + "; ".join(problems))]
    reader.fieldnames = header

    cars, errors, seen = [], [], {}
    for line, raw in enumerate(reader, start=2):
        if None in raw:
            errors.append((line, "row has more cells than the header"))
            continue
        row = {k: (v.strip() if v and v.strip() else None) for k, v in raw.items()}
        if all(v is None for v in row.values()):
            continue  # blank line, common at the end of a spreadsheet export
        car, row_errors = _row_to_variant(row)
        if car is not None:
            key = catalog_key(car)
            if key in seen:
                row_errors.append(f"duplicate of line {seen[key]} (same brand, model, variant and year)")
            else:
                seen[key] = line
        if row_errors:
            errors.append((line, "; ".join(row_errors)))
        else:
            cars.append(car)
    if not cars and not errors:
        errors.append((1, "The CSV has no car rows"))
    return cars, errors


def sync_catalog(collection, cars, dry_run=False):
    """Make the collection match `cars`. Returns counts of inserted/updated/unchanged/removed."""
    docs = {catalog_key(car): {**car.model_dump(mode="json"), "catalog_key": catalog_key(car)} for car in cars}
    existing = {d["catalog_key"]: d for d in collection.find({}) if "catalog_key" in d}

    new = [key for key in docs if key not in existing]
    changed = [key for key in docs if key in existing
               and {k: v for k, v in existing[key].items() if k != "_id"} != docs[key]]
    removed = [key for key in existing if key not in docs]
    counts = {"inserted": len(new), "updated": len(changed), "removed": len(removed),
              "unchanged": len(docs) - len(new) - len(changed), "total": len(docs)}

    if not dry_run:
        collection.create_index("catalog_key", unique=True)
        for key in new + changed:
            # replace_one keeps the _id of an existing row, so later links to it stay valid.
            collection.replace_one({"catalog_key": key}, docs[key], upsert=True)
        if removed:
            collection.delete_many({"catalog_key": {"$in": removed}})
    return counts


def run_import(text, collection, dry_run=False):
    """Check the CSV and, only if every row passes, sync it into the collection."""
    cars, errors = parse_csv(text)
    if errors:
        raise CatalogImportError(errors)
    return cars, sync_catalog(collection, cars, dry_run=dry_run)


def format_counts(counts, dry_run=False):
    verb = "Would import" if dry_run else "Imported"
    return (f"{verb} {counts['total']} rows: {counts['inserted']} new, {counts['updated']} updated, "
            f"{counts['unchanged']} unchanged, {counts['removed']} removed.")


def main(argv):
    args = [a for a in argv if a != "--dry-run"]
    if len(args) != 1:
        sys.exit("usage: python -m catalog.importer path/to/catalog.csv [--dry-run]")
    dry_run = "--dry-run" in argv
    with open(args[0], encoding="utf-8-sig", newline="") as f:
        text = f.read()

    from catalog.coverage import format_report
    from data_base import catalog

    try:
        cars, counts = run_import(text, catalog, dry_run=dry_run)
    except CatalogImportError as e:
        print("Nothing was imported. Fix these rows in the spreadsheet, export again and re-run:")
        for line, message in e.errors:
            print(f"  line {line}: {message}")
        sys.exit(1)
    print(format_counts(counts, dry_run))
    print()
    print(format_report(cars, []))


if __name__ == "__main__":
    main(sys.argv[1:])
