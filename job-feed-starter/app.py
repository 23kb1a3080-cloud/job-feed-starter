"""Flask API for the fresher job feed."""
from pathlib import Path
from flask import Flask, jsonify, request, send_from_directory
from jobfeed.feed import load, search

BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "data" / "jobs.json"
PUBLIC_DIR = BASE_DIR / "public"
app = Flask(__name__)


def _parse_fresher_only():
    """Parse optional fresher_only query param (defaults to True)."""
    raw = request.args.get("fresher_only")
    if raw is None:
        return True
    return raw.strip().lower() not in {"0", "false", "no"}


@app.get("/")
def index():
    """Serve the mobile-first job feed page."""
    return send_from_directory(PUBLIC_DIR, "index.html")


@app.get("/jobs")
def get_jobs():
    """Return filtered, deduplicated jobs sorted newest first."""
    city = request.args.get("city")
    q = request.args.get("q") or request.args.get("role_contains")
    results = search(
        load(DATA_PATH),
        city=city,
        role_contains=q,
        fresher_only=_parse_fresher_only(),
    )
    return jsonify(results)


@app.get("/cities")
def get_cities():
    """Return sorted unique normalized city names."""
    jobs = search(load(DATA_PATH), fresher_only=_parse_fresher_only())
    return jsonify(sorted({job["city"] for job in jobs}))


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)
