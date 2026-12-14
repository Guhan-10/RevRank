# Entering catalogue data (Stages 2.4 and 2.5)

The catalogue goes from a spreadsheet to a CSV file and then into MongoDB. The CSV in the repo is the source of truth: the database is rebuilt from it, never edited by hand.

## 1. Set up the spreadsheet

1. In Google Sheets, open **File → Import → Upload** and choose `backend/catalog/template.csv`. It holds just the header row.
2. Freeze row 1. Don't rename, reorder or add columns: an import with a different header is rejected.
3. Optional but useful: use **Data → Data validation** drop-downs for `segment`, `body_type`, `fuel_type`, `transmission` and `ncap_program`, using the allowed values in [catalog-fields.md](catalog-fields.md).

## 2. Fill one row per variant

Work through [coverage-plan.md](coverage-plan.md) one model at a time, using the official sources in [data-sources.md](data-sources.md).

- **Copy power and torque exactly as the source prints them**, unit included: `118 PS @ 6000 rpm`, `88.5 bhp`, `90 kW`, `11.5 kgm @ 4400 rpm`, `113 Nm`. The import converts them to bhp and Nm and keeps your text for the accuracy check in week 6. A bare number is rejected because the unit can't be guessed.
- **Price** can be `849000`, `₹8,49,000` or `8.49 lakh` (also `crore`). Ex-showroom, in the reference city, with that city in `price_city` and the date you saw it in `price_date`.
- Dates are `YYYY-MM-DD`.
- Leave a cell empty when it doesn't apply (an EV's `engine_cc` and `arai_mileage`; both NCAP cells for an untested car). Don't type 0 or "NA".
- `source_url` is the page the numbers came from. NCAP stars come from bncap.in or globalncap.org; record that page in your notes if it differs from `source_url`.

When a value on the page looks wrong or is missing, leave the row out and note it. Don't guess.

## 3. Export and check

1. **File → Download → Comma-separated values (.csv)**. Save it as `backend/catalog/catalog.csv` (replace the old copy).
2. From `backend/`, check without writing anything:

   ```bash
   .venv/bin/python -m catalog.importer catalog/catalog.csv --dry-run
   ```

   It lists every failing row by spreadsheet line number with the field and the reason, or prints what would change plus the coverage report (rows per segment and fuel, segments under 15).
3. **Fix failing rows in the spreadsheet**, export again and re-run. Never edit the CSV or the database to force a row in.

## 4. Import

```bash
.venv/bin/python -m catalog.importer catalog/catalog.csv
```

- If any row fails, nothing is imported.
- If every row passes, the `catalog` collection is made to match the CSV: new rows are added, changed rows are updated (they keep their id), and rows deleted from the CSV are removed.
- Running it again with the same CSV changes nothing. This is the "repeatable in one command" item in the Stage 2 gate.

The same import is available over HTTP as `POST /catalog/import` for when the backend is hosted. It's off unless `CATALOG_IMPORT_TOKEN` is set in `backend/.env`:

```bash
curl -X POST "http://127.0.0.1:5000/catalog/import?dry_run=1" -H "X-Import-Token: $CATALOG_IMPORT_TOKEN" -F file=@catalog/catalog.csv
```

## Checks the import runs

| Check | Example of a rejected row |
|---|---|
| Header matches the template | a `colour` column, or `torque` missing |
| Required fields present, right type | `kerb_weight_kg` empty, `model_year` = "2025 facelift" |
| Ranges | price outside ₹3 lakh–₹5 crore, mileage outside 5–40, power outside 30–700 bhp |
| Allowed values | `fuel_type` = "Petrol+CNG" (use CNG) |
| Rules between fields | EV with an `arai_mileage`; petrol car without one; NCAP stars without a program |
| Units | power `82` with no unit; torque in PS |
| Dates | `collected_on` or `price_date` in the future |
| Duplicates | same brand + model + variant + model year twice, ignoring case and spaces |

## Unit conversion check (2.5 validation)

Some brochures print both units, for example "83 PS (82 bhp)". While entering data, when you see a pair like that, add it here. The converter's result should be within 1 of the brochure's own figure. If one isn't, check the converter in `backend/catalog/units.py` before importing more rows.

| Car | Published | Brochure's own conversion | Converter gives | Match? |
|---|---|---|---|---|
| | | | | |

Converter factors: 1 PS = 0.986 bhp, 1 kW = 1.341 bhp, 1 kgm = 9.807 Nm. Results are rounded to 1 decimal place.
