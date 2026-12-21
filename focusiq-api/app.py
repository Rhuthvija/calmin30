"""
FocusIQ Prediction API (v5 -- trained on real CalmIn30 survey data)
--------------------------------------------------------------------
Both models are Ridge regressions trained on 45 validated student responses
(consent + attention-check filtered). Input: stress_level (1-10).
Public datasets were benchmarked and excluded (worse than baseline).

Endpoints:
    GET  /health
    POST /predict   body: {"stress_level": 7}   (extra fields are ignored)
"""

import os
import joblib
import pandas as pd
from flask import Flask, request, jsonify

app = Flask(__name__)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Loaded ONCE at startup -> each prediction takes well under 1 ms
focus_model = joblib.load(os.path.join(BASE_DIR, "focus_model.pkl"))
proc_model = joblib.load(os.path.join(BASE_DIR, "procrastination_model.pkl"))

MODEL_VERSION = "v5-survey-45"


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


@app.after_request
def add_cors_headers(response):
    response.headers["Access-Control-Allow-Origin"] = "*"
    response.headers["Access-Control-Allow-Methods"] = "POST, GET, OPTIONS"
    response.headers["Access-Control-Allow-Headers"] = "Content-Type"
    return response


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "model_version": MODEL_VERSION,
                    "expected_features": ["stress_level"]})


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

    X = pd.DataFrame({"stress": [stress]})  # same column name the model was trained on
    focus = float(focus_model.predict(X)[0])
    proc = float(proc_model.predict(X)[0])

    return jsonify({
        "focus_score": to_percent(focus),               # 0-100
        "procrastination_risk": risk_label(proc),       # Low / Medium / High
        "procrastination_score": to_percent(proc),      # 0-100
        "model_version": MODEL_VERSION,
    })


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5001))
    app.run(host="0.0.0.0", port=port,
            debug=os.environ.get("FLASK_DEBUG", "false").lower() == "true")
