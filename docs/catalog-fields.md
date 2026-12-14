# Catalogue fields — schema v2 (Stage 2.1)

One row is one variant of one model year, for example "Maruti Suzuki Swift ZXi AMT, 2025". The rules are enforced by `backend/catalog/schema.py`: a row with a missing field, a wrong type, a value out of range or a misspelt column is rejected.

| Field | Type | Unit / format | Allowed values | Required |
|---|---|---|---|---|
| `brand` | text | | e.g. Maruti Suzuki, Tata | Always |
| `model` | text | | e.g. Swift, Nexon EV | Always |
| `variant` | text | | as the maker names it, e.g. ZXi AMT | Always |
| `model_year` | whole number | year | 2020 to next year | Always |
| `segment` | choice | | Hatchback, Sedan, Compact SUV, SUV, MUV, EV | Always |
| `body_type` | choice | | Hatchback, Sedan, SUV, MUV | Always |
| `fuel_type` | choice | | Petrol, Diesel, CNG, Hybrid, Electric | Always |
| `transmission` | choice | | Manual, AMT, iMT, Automatic, CVT, DCT | Always |
| `engine_cc` | whole number | cc | 600–5,000 | Not for EVs |
| `power_bhp` | number | bhp | 30–700 | Always |
| `torque_nm` | number | Nm | 50–1,000 | Always |
| `kerb_weight_kg` | whole number | kg | 500–3,500 | Always |
| `arai_mileage` | number | km/l (km/kg for CNG) | 5–40 | Not for EVs |
| `range_km` | number | km, certified | 100–1,000 | EVs only |
| `battery_kwh` | number | kWh, usable | 10–150 | EVs only |
| `price_inr` | whole number | ₹, ex-showroom | ₹3 lakh–₹5 crore | Always |
| `price_city` | text | | the reference city (see below) | Always |
| `price_date` | date | YYYY-MM-DD | not in the future | Always |
| `ncap_program` | choice | | Bharat NCAP, Global NCAP | Only if tested |
| `ncap_stars` | whole number | adult occupant stars | 0–5 | Only if tested |
| `source_url` | web address | https://… | the page the numbers came from | Always |
| `collected_on` | date | YYYY-MM-DD | not in the future | Always |

## Rules between fields

- `segment` is EV exactly when `fuel_type` is Electric. An electric SUV is segment EV, body type SUV.
- EVs need `range_km` and `battery_kwh`, and leave `engine_cc` and `arai_mileage` empty. Every other fuel type is the other way round.
- `ncap_program` and `ncap_stars` are both filled or both empty. Empty means "not crash-tested", not zero.
- Compact SUV means an SUV under 4 m long (Nexon, Brezza, Venue). Longer SUVs are SUV.

## Units, as published vs as stored

Brochures sometimes give power in PS or kW and torque in kgm. The spreadsheet has `power` and `torque` columns that take the value as published, unit included ("118 PS @ 6000 rpm"). The import converts them into `power_bhp` and `torque_nm` (1 PS = 0.986 bhp, 1 kW = 1.341 bhp, 1 kgm = 9.807 Nm) and keeps the original text in `power_published` and `torque_published`. Prices are stored in rupees: "8.45 lakh" in the spreadsheet is stored as `845000`. See [data-entry.md](data-entry.md).

## Open decision

- **Reference city for prices.** Prices differ by city. The plan uses one city for every row; Delhi is the usual choice in Indian car media. Still open on 14 Dec 2026; pick one before entering prices, because every row must use the same city.

## For the 3–5 enthusiast reviewers

Ask each one:
1. Are these the specs you compare when choosing between two cars?
2. Is anything missing that you'd look up before buying (for example boot space, ground clearance, airbags)?
3. Is anything here you'd never look at?

Record their answers here before week 5.
