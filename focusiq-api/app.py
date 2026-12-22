"""
FocusIQ Prediction API (v5 -- trained on real CalmIn30 survey data)
--------------------------------------------------------------------
Both models are Ridge regressions trained on 45 validated student responses
(consent + attention-check filtered). Input: stress_level (1-10).
Public datasets were benchmarked and excluded (worse than baseline).

Endpoints:
    GET  /health
    POST /predict   body: {"stress_level": 7}          -> prediction only, nothing saved
    POST /checkin   body: full check-in (see CHECKIN_FIELDS) -> prediction + saved to Supabase

Environment variables (set in Render, NEVER commit them):
    SUPABASE_URL          e.g. https://xxxx.supabase.co
    SUPABASE_SERVICE_KEY  service-role key (server-side only)
    ALLOWED_ORIGIN        your CalmIn30 site, e.g. https://calmin30-m7o.caffeine.xyz  (default "*")
"""

import os
import joblib
import requests
import pandas as pd
from flask import Flask, request, jsonify

app = Flask(__name__)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Loaded ONCE at startup -> each prediction takes well under 1 ms
focus_model = joblib.load(os.path.join(BASE_DIR, "focus_model.pkl"))
proc_model = joblib.load(os.path.join(BASE_DIR, "procrastination_model.pkl"))

MODEL_VERSION = "v5-survey-45"
SUPABASE_URL = os.environ.get("SUPABASE_URL", "").rstrip("/")
SUPABASE_KEY = os.environ.get("SUPABASE_SERVICE_KEY", "")
ALLOWED_ORIGIN = os.environ.get("ALLOWED_ORIGIN", "*")

# field: (min, max, required)
CHECKIN_FIELDS = {
    "stress_level":     (1, 10, True),
    "sleep_hours":      (0, 14, False),
    "exercise_days":    (0, 7, False),
    "study_hours":      (0, 16, False),
    "caffeine":         (0, 5, False),
    "phone_before_bed": (0, 2, False),
    "bedtime":          (0, 3, False),
    # 5 focus questions, raw 1-5 (1 = Strongly disagree ... 5 = Strongly agree)
    "focus_25min":      (1, 5, True),
    "mind_wandered":    (1, 5, True),
    "finished_tasks":   (1, 5, True),
    "delayed_start":    (1, 5, True),
    "last_minute":      (1, 5, True),
}
INTEGER_FIELDS = {"stress_level", "exercise_days", "caffeine", "phone_before_bed", "bedtime"}


def to_percent(score_1_to_5):
    """Survey scale 1-5 -> 0-100, so the website keeps showing percentages."""
    pct = (score_1_to_5 - 1) / 4 * 100
    return round(max(0, min(100, pct)), 1)


def risk_label(score_1_to_5):
    if score_1_to_5 < 2.5:
        return "Low"
    if score_1_to_5 < 3.5:
        return "Medium"
    return "High"


def run_models(stress):
    X = pd.DataFrame({"stress": [stress]})  # same column name the models were trained on
    return float(focus_model.predict(X)[0]), float(proc_model.predict(X)[0])


def prediction_json(focus, proc):
    return {
        "focus_score": to_percent(focus),               # 0-100
        "procrastination_risk": risk_label(proc),       # Low / Medium / High
        "procrastination_score": to_percent(proc),      # 0-100
        "model_version": MODEL_VERSION,
    }


@app.after_request
def add_cors_headers(response):
    response.headers["Access-Control-Allow-Origin"] = ALLOWED_ORIGIN
    response.headers["Access-Control-Allow-Methods"] = "POST, GET, OPTIONS"
    response.headers["Access-Control-Allow-Headers"] = "Content-Type"
    return response


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "model_version": MODEL_VERSION,
                    "expected_features": ["stress_level"],
                    "database_configured": bool(SUPABASE_URL and SUPABASE_KEY)})


@app.route("/predict", methods=["POST", "OPTIONS"])
def predict():
    if request.method == "OPTIONS":
        return jsonify({}), 200

    data = request.get_json(silent=True)
    if data is None:
        return jsonify({"error": "Request body must be JSON"}), 400
    if "stress_level" not in data:
        return jsonify({"error": "Missing required field: stress_level"}), 400
    try:
        stress = float(data["stress_level"])
    except (TypeError, ValueError):
        return jsonify({"error": "stress_level must be a number"}), 400
    stress = max(1, min(10, stress))  # same 1-10 range as the survey

    return jsonify(prediction_json(*run_models(stress)))


@app.route("/checkin", methods=["POST", "OPTIONS"])
def checkin():
    if request.method == "OPTIONS":
        return jsonify({}), 200

    data = request.get_json(silent=True)
    if data is None:
        return jsonify({"error": "Request body must be JSON"}), 400

    # 1. validate: unlike /predict, out-of-range values are rejected, not clamped,
    #    because they go into the training data
    row, errors = {}, []
    for field, (lo, hi, required) in CHECKIN_FIELDS.items():
        value = data.get(field)
        if value is None or value == "":
            if required:
                errors.append(f"{field} is required")
            continue
        try:
            value = float(value)
        except (TypeError, ValueError):
            errors.append(f"{field} must be a number")
            continue
        if not lo <= value <= hi:
            errors.append(f"{field} must be between {lo} and {hi}")
            continue
        row[field] = int(value) if field in INTEGER_FIELDS else value
    if errors:
        return jsonify({"error": "Invalid check-in", "details": errors}), 400

    # 2. compute the targets exactly like the notebook did
    #    (reverse-score the 3 negatively worded questions with 6 - x)
    items = [row["focus_25min"], 6 - row["mind_wandered"], row["finished_tasks"],
             6 - row["delayed_start"], 6 - row["last_minute"]]
    row["focus_score"] = round(sum(items) / 5, 3)
    row["procrastination"] = round((row["delayed_start"] + row["last_minute"]) / 2, 3)

    # 3. predict
    focus, proc = run_models(row["stress_level"])
    row["predicted_focus"] = round(focus, 3)
    row["model_version"] = MODEL_VERSION
    row["source"] = "app"

    # 4. save -- if the database is down, the user still gets their result
    saved = False
    if SUPABASE_URL and SUPABASE_KEY:
        try:
            r = requests.post(
                f"{SUPABASE_URL}/rest/v1/checkins",
                json=row,
                headers={"apikey": SUPABASE_KEY,
                         "Authorization": f"Bearer {SUPABASE_KEY}",
                         "Content-Type": "application/json",
                         "Prefer": "return=minimal"},
                timeout=5,
            )
            saved = r.status_code in (200, 201, 204)
            if not saved:
                app.logger.error("Supabase insert failed: %s %s", r.status_code, r.text[:300])
        except requests.RequestException as e:
            app.logger.error("Supabase unreachable: %s", e)

    result = prediction_json(focus, proc)
    result["your_focus_today"] = to_percent(row["focus_score"])  # from their own answers
    result["saved"] = saved
    return jsonify(result), 201 if saved else 200


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5001))
    app.run(host="0.0.0.0", port=port,
            debug=os.environ.get("FLASK_DEBUG", "false").lower() == "true")
