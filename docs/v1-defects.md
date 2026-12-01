# v1 defect log (Stage 1.1)

The 12 issues from the v1 review, each with how to reproduce it and what should happen instead. Each fix's commit message names its step (for example `stage-1.2`), so `git log --grep "stage-1.2"` finds it. Every fix ships with a test that would have caught it.

Status as of 1 Dec 2026 (end of Stage 1): 9 fixed, 2 partly fixed, 1 open by plan.

| # | Issue | Fix step | Status |
|---|---|---|---|
| 1 | Live site cannot load data | 0.2, 0.3 | Partly fixed: API URL comes from env; no public backend yet (laptop-only decision) |
| 2 | Page refresh returns 404 on GitHub Pages | 0.3 | Fixed |
| 3 | Edit car is not wired up in the UI | 1.4 | Fixed |
| 4 | Update skips validation and re-scoring | 1.3 | Fixed |
| 5 | `flask-cors` missing from `requirements.txt` | 0.2 | Fixed |
| 6 | README API table doesn't match the code | 1.6 | Fixed (a test now compares the README table with the real routes) |
| 7 | Errors return HTTP 200 | 1.2 | Fixed |
| 8 | Compare looks cars up by name in the URL, via POST | 1.5 | Fixed |
| 9 | Scoring formula is too weak to rank | Stage 3 | Open by plan (weeks 8–9) |
| 10 | Year limit hard-coded to 2026 | 1.6 | Fixed |
| 11 | Only test is the default CRA test, which fails | 0.4 | Fixed |
| 12 | Small clean-ups | 0.4, 1.2, 1.6 | Partly fixed: all but the Home stats, which wait for Stage 3 |

## Details

**1. Live site cannot load data**
- Steps: open https://guhan-10.github.io/RevRank/garage.
- Got: empty garage; the browser console shows requests to `http://127.0.0.1:5000` failing.
- Expected: the site reads the API URL from config and shows the cars.

**2. Page refresh returns 404 on GitHub Pages**
- Steps: open the Pages site, go to Garage, press refresh.
- Got: GitHub's 404 page.
- Expected: the Garage page loads again.

**3. Edit car is not wired up**
- Steps: open Garage and look for an Edit button on a car card.
- Got: no button (commented out in `ViewCars.js`), although `updateCar()` and `/update-car` exist.
- Expected: Edit opens a pre-filled form and saves.

**4. Update skips validation and re-scoring**
- Steps: `PUT /update-car/<id>` with `{"horsepower": -5}`, then with `{"horsepower": 300}`.
- Got: the negative value is stored; after the valid edit `performance_score` is unchanged.
- Expected: invalid edits get 400 and change nothing; valid edits recompute the score.

**5. `flask-cors` missing from `requirements.txt`**
- Steps: fresh virtualenv, `pip install -r backend/requirements.txt`, `python app.py`.
- Got: `ModuleNotFoundError: No module named 'flask_cors'`.
- Expected: the backend starts.

**6. README API table doesn't match the code**
- Steps: call `GET /cars/top` or `POST /cars` as the README says.
- Got: 404; the real routes are `/top-cars`, `/add-car`, etc.
- Expected: the README lists the routes the code serves.

**7. Errors return HTTP 200**
- Steps: `POST /add-car` with a field missing; `DELETE /delete-car/<unknown id>`.
- Got: 200 with `{"error": ...}` or `{"message": "car not found :("}`.
- Expected: 400 / 404, with every error as `{"error": "<message>"}`.

**8. Compare looks cars up by name in the URL, via POST**
- Steps: add two cars with the same name, or a name containing `/`, then compare.
- Got: the first match is used; a `/` breaks the route.
- Expected: `GET` compare by car id.

**9. Scoring formula is too weak to rank**
- Steps: compare two cars that differ only in price (₹6 lakh vs ₹60 lakh).
- Got: price moves the score by under 1 point; horsepower dominates; mileage means nothing for EVs.
- Expected: normalised category scores (Stage 3).

**10. Year limit hard-coded to 2026**
- Steps: add a car with `year: 2027`.
- Got: "Year must be between 1886 and 2026".
- Expected: the limit follows the current date (next model year allowed).

**11. Only test is the default CRA test, which fails**
- Steps: `npm test`.
- Got: fails looking for "learn react".
- Expected: real tests for frontend and backend, run in CI.

**12. Small clean-ups**
- `package.json` name is `student-dashboard` (fixed in 1.6: now `revrank`)
- DB name typo `car_preformance_analyzer` (fixed in 1.6: now `car_performance_analyzer`; the old database was empty, so nothing to migrate)
- Response key typo `meaasge` (fixed in 1.2)
- Unused `refreshKey` in the Add Car page (fixed in 0.4)
- Compare page and Home card say "AI", but it is a score subtraction (fixed in 1.6)
- Network failures only go to the console (fixed in 1.2: pages show the error)
- Home stats (11, 4, 1) are hard-coded (deferred to Stage 3: they describe the v1 form and formula, which Stage 3 replaces)

## Stage 1 checklist (gate to Stage 2)

- [ ] All 12 issues closed, each with a regression test. 9 are closed with tests. #1 waits for a public backend, #9 is Stage 3's job, and #12's Home stats wait for Stage 3.
- [ ] Manual walkthrough of all 5 pages passes on desktop and phone. Add, edit, compare and error messages were checked in the browser on the laptop on 1 Dec 2026; the full walkthrough is yours, and the phone part waits for a public backend.
