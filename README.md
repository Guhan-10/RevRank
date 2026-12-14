# 🏁 RevRank

A full-stack web application for tracking, comparing, and ranking car performance data. Built with a **React** frontend and a **Flask + MongoDB** backend.

---

## ✨ Features

- **Garage** — View all stored cars in a clean card-based layout; edit or delete any car
- **Add Car** — Submit car specs and get a performance score
- **Compare Cars** — Side-by-side comparison of two vehicles by score
- **Top Cars** — Leaderboard of the 5 highest-scoring cars
- **Modern UI** — Dark-mode glassmorphism design with smooth animations

---

## 🛠 Tech Stack

| Layer     | Technology                          |
|-----------|-------------------------------------|
| Frontend  | React 19, React Router v7           |
| Backend   | Python, Flask, Flask-CORS           |
| Database  | MongoDB (via PyMongo)               |
| Styling   | Vanilla CSS (glassmorphism + dark mode) |
| Tests     | pytest + mongomock, Jest + React Testing Library, GitHub Actions |

---

## 📁 Project Structure

```
revrank/
├── backend/
│   ├── app.py              # Flask entry point, /health, CORS, JSON error handlers
│   ├── data_base.py        # MongoDB connection
│   ├── requirements.txt    # runtime dependencies
│   ├── requirements-dev.txt# + test dependencies
│   ├── catalog/            # Stage 2 car catalogue: schema, CSV template, import, unit converters
│   ├── scoring/            # Stage 3 scoring (weights survey analysis so far)
│   ├── routes/             # API routes
│   ├── service/            # Performance score
│   ├── utils/              # Validation
│   ├── scripts/            # One-off tools (data export)
│   └── tests/              # pytest suite
├── docs/                   # Stage notes, defect log, API samples
└── src/
    ├── components/         # Navbar, CarCard, CarForm, AddCar, EditCar, CompareCars, Dashboard
    ├── pages/              # Home, Garage, Add Car, Compare, Top Cars
    ├── services/carAPI.js  # API calls
    └── App.js
```

---

## 🚀 Getting Started

### Prerequisites

- Node.js ≥ 18
- Python ≥ 3.12
- MongoDB running locally on `127.0.0.1:27017`

### 1. Clone the Repository

```bash
git clone https://github.com/Guhan-10/RevRank.git
cd RevRank
```

### 2. Set Up the Backend

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python app.py
```

The backend runs at `http://127.0.0.1:5000`. Check `http://127.0.0.1:5000/health` returns `{"status": "ok", "database": "ok"}`.

`.env` settings:

| Variable | Meaning | Default in `.env.example` |
|---|---|---|
| `MONGO_URI` | MongoDB connection string | `mongodb://localhost:27017` |
| `ALLOWED_ORIGINS` | Comma-separated origins allowed to call the API | `http://localhost:3000` |
| `CATALOG_IMPORT_TOKEN` | Secret for `POST /catalog/import`; empty turns that endpoint off | empty |

Data is stored in the `car_performance_analyzer` database: user cars in `cars`, the car catalogue in `catalog`. Load the catalogue from its CSV with `python -m catalog.importer catalog/catalog.csv` (see [docs/data-entry.md](docs/data-entry.md)).

### 3. Set Up the Frontend

From the project root:

```bash
npm install
npm start
```

The app opens at `http://localhost:3000/RevRank`. It calls the API URL in `.env.development` (`REACT_APP_API_URL`).

---

## 📡 API Endpoints

Every error response is `{"error": "<message>"}` with a 4xx/5xx status.

| Method | Endpoint | Description | Success |
|--------|----------|-------------|---------|
| GET    | `/health` | Backend and database status | 200 (503 if MongoDB is down) |
| GET    | `/cars` | All cars | 200 `{"cars": [...]}` |
| POST   | `/add-car` | Add a car (all 11 fields) and score it | 201 `{"message", "car"}` |
| PUT    | `/update-car/<car_id>` | Edit some or all fields; validates and re-scores | 200 `{"message", "car"}` |
| DELETE | `/delete-car/<car_id>` | Delete a car | 200 `{"message"}` |
| GET    | `/top-cars` | Top 5 cars by score | 200 `{"top_cars": [...]}` |
| GET    | `/car-compare/<car_id1>/<car_id2>` | Compare two cars by score | 200 `{"message", "winner_id"}` |
| GET    | `/catalog` | Catalogue of Indian car variants | 200 `{"cars": [...], "count"}` |
| POST   | `/catalog/import` | Replace the catalogue from a CSV (body or `file` upload); needs `X-Import-Token`; `?dry_run=1` only checks | 200 counts; 400 with `row_errors` |

Car fields: `car_name`, `brand`, `vehicle_type`, `engine_type`, `transmission` (text); `engine_cc`, `horsepower`, `torque`, `mileage`, `price`, `year` (numbers). `year` runs from 1886 to next year. `performance_score` is computed by the server.

---

## 🧪 Tests

```bash
cd backend && pip install -r requirements-dev.txt && pytest
```

```bash
npm test
```

CI runs both, plus a production build, on every pull request and push to `master`.

---

## 📦 Frontend Scripts

| Command         | Description                    |
|-----------------|--------------------------------|
| `npm start`     | Start development server       |
| `npm run build` | Build for production (also writes `404.html` for GitHub Pages) |
| `npm test`      | Run tests                      |
| `npm run deploy`| Build and publish to GitHub Pages |
