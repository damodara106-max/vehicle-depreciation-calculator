"""Flask server: serves the page and exposes the calculator as a JSON API."""
from flask import Flask, jsonify, request, send_from_directory
from depreciation import (ACCIDENT_ADJ, CONDITION_ADJ, SEGMENTS, SERVICE_ADJ,
                          Vehicle, calculate)

app = Flask(__name__, static_folder="static", static_url_path="/static")


def validate(d: dict) -> Vehicle:
    v = Vehicle(**d)
    if v.vtype not in SEGMENTS:
        raise ValueError("vtype must be 'car' or 'bike'")
    if not 0 <= v.segment < len(SEGMENTS[v.vtype]):
        raise ValueError("segment index out of range")
    if v.price <= 0 or v.km < 0:
        raise ValueError("price must be positive and km cannot be negative")
    if not 1990 <= v.year <= 2100 or not 1 <= v.month <= 12:
        raise ValueError("invalid purchase year or month")
    if v.condition not in CONDITION_ADJ or v.accident not in ACCIDENT_ADJ or v.service not in SERVICE_ADJ:
        raise ValueError("invalid condition, accident or service value")
    return v


@app.get("/")
def index():
    return send_from_directory("static", "index.html")


@app.get("/api/segments")
def segments():
    return jsonify({k: [s[0] for s in v] for k, v in SEGMENTS.items()})


@app.post("/api/calculate")
def api_calculate():
    try:
        return jsonify(calculate(validate(request.get_json(force=True))))
    except (TypeError, ValueError) as e:
        return jsonify({"error": str(e)}), 400


if __name__ == "__main__":
    app.run(debug=True)
