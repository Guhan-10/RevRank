import os

from flask import Flask
from flask_cors import CORS
from werkzeug.exceptions import HTTPException

import data_base
from routes.car_routes import car_bp
from routes.catalog_routes import catalog_bp

app = Flask(__name__)
app.register_blueprint(car_bp)
app.register_blueprint(catalog_bp)
# Largest request accepted, mainly for catalogue CSV uploads (a 1,000-row CSV is about 250 KB).
app.config["MAX_CONTENT_LENGTH"] = 2 * 1024 * 1024

# Comma-separated list of origins allowed to call the API.
# Origins only, no path (e.g. https://guhan-10.github.io, not .../RevRank).
allowed_origins = [
    origin.strip()
    for origin in os.getenv("ALLOWED_ORIGINS", "http://localhost:3000").split(",")
    if origin.strip()
]
CORS(app, origins=allowed_origins)


# Unknown routes, wrong methods and crashes use the same {"error": ...} shape as the routes.
@app.errorhandler(HTTPException)
def handle_http_error(e):
    return {"error": e.description}, e.code


@app.errorhandler(Exception)
def handle_unexpected_error(e):
    app.logger.exception(e)
    return {"error": "Internal server error"}, 500


@app.route('/')
def home():
    return "RevRank backend is running :)"


@app.route('/health')
def health():
    try:
        data_base.client.admin.command("ping")
    except Exception:
        return {"status": "error", "database": "unreachable"}, 503
    return {"status": "ok", "database": "ok"}, 200


if __name__ == '__main__':
    app.run(debug=True)
