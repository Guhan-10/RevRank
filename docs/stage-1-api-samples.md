# Stage 1 API samples (steps 1.2 and 1.3)

The same requests sent to the v1.0.0 backend and to the backend after this week's fixes, using an in-memory database (mongomock). Collected 23 Nov 2026.

## Status codes and error format (1.2)

| Request | Case | v1.0.0 | Now |
|---|---|---|---|
| `GET /top-cars` | Top cars, empty DB | 200 `{"message": "no cars found :("}` | 200 `{"top_cars": []}` |
| `POST /add-car` | Add a valid car | 200 `{"meaasge": "car added successfully :)"}` | 201 `{"car": "{…the saved car, with _id and performance_score…}", "message": "car added successfully :)"}` |
| `POST /add-car` | Add with a field missing | 200 `{"error": "Missing field: price"}` | 400 `{"error": "Missing field: price"}` |
| `POST /add-car` | Add with horsepower as text | 500 HTML error page | 400 `{"error": "horsepower must be a number"}` |
| `DELETE /delete-car/not-an-id` | Delete with a malformed id | 200 `{"error": "'not-an-id' is not a valid ObjectId, it must be a 12-byte input or a 24-character hex string"}` | 400 `{"error": "Invalid car id"}` |
| `DELETE /delete-car/6740f0c2a1b2c3d4e5f60718` | Delete a car that doesn't exist | 200 `{"message": "car not found :("}` | 404 `{"error": "Car not found"}` |
| `PUT /update-car/6740f0c2a1b2c3d4e5f60718` | Update a car that doesn't exist | 200 `{"message": "car not found :("}` | 404 `{"error": "Car not found"}` |
| `PUT /update-car/6b04345c43d6c88c67945928` | Update with negative horsepower | 200 `{"message": "car updated successfully :)"}` | 400 `{"error": "Horsepower must be positive"}` |
| `POST /car-compare/Nope/Nada` | Compare cars that don't exist | 200 `{"message": "one or both cars not found :("}` | 404 `{"error": "One or both cars not found"}` |
| `GET /no-such-route` | Unknown route | 404 HTML error page | 404 `{"error": "The requested URL was not found on the server. If you entered the URL manually please check your spelling and try again."}` |

Every error is now `{"error": "<message>"}` with a 4xx/5xx status, including unknown routes, wrong methods and crashes.

## Edits re-score the car (1.3)

Five cars were added, then edited once each through `PUT /update-car/<id>`.

| Car | Edit | Score before edit | Score after edit, v1.0.0 | Score after edit, now |
|---|---|---|---|---|
| Swift | horsepower → 89 | 70.31 | 70.31 (unchanged) | 73.51 |
| Nexon | price → 1250000 | 100.88 | 100.88 (unchanged) | 100.43 |
| City | torque → 170 | 93.48 | 93.48 (unchanged) | 100.98 |
| Creta | mileage → 21.8 | 141.68 | 141.68 (unchanged) | 142.36 |
| Thar | horsepower → 130, torque → 320 | 151.54 | 151.54 (unchanged) | 149.54 |

Ranking after the edits — v1.0.0: Thar, Creta, Nexon, City, Swift. Now: Thar, Creta, City, Nexon, Swift. City's torque edit lifts it above Nexon, as it should; v1 kept the stale order.
