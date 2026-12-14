"""Catalogue routes (Stage 2.4): list the catalogue and import it from CSV."""
import hmac
import os

from flask import Blueprint, request

from catalog.importer import CatalogImportError, format_counts, run_import
from data_base import catalog
from routes.car_routes import error, serialize

catalog_bp = Blueprint("catalog", __name__)


@catalog_bp.route("/catalog", methods=["GET"])
def list_catalog():
    rows = [serialize(row) for row in catalog.find({}, {"catalog_key": 0}).sort([("brand", 1), ("model", 1), ("variant", 1)])]
    return {"cars": rows, "count": len(rows)}


@catalog_bp.route("/catalog/import", methods=["POST"])
def import_catalog():
    # The import replaces the catalogue, so it needs a secret until Stage 4 adds accounts.
    token = os.getenv("CATALOG_IMPORT_TOKEN")
    if not token:
        return error("Catalogue import is turned off. Set CATALOG_IMPORT_TOKEN in backend/.env", 403)
    if not hmac.compare_digest(request.headers.get("X-Import-Token", ""), token):
        return error("Missing or wrong X-Import-Token header", 401)

    upload = request.files.get("file")
    raw = upload.read() if upload else request.get_data()
    try:
        text = raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        return error("The CSV must be saved as UTF-8", 400)

    dry_run = request.args.get("dry_run", "").lower() in ("1", "true", "yes")
    try:
        _, counts = run_import(text, catalog, dry_run=dry_run)
    except CatalogImportError as e:
        body = {
            "error": f"{len(e.errors)} row(s) failed the checks, so nothing was imported. "
                     "Fix them in the spreadsheet and export the CSV again.",
            "row_errors": [{"line": line, "message": message} for line, message in e.errors],
        }
        return body, 400
    return {"message": format_counts(counts, dry_run), "dry_run": dry_run, **counts}, 200
