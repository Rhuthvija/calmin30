# FocusIQ API

A Flask API that serves the FocusIQ models (v5, trained on CalmIn30 survey data) and saves anonymous check-ins to Supabase. See [`../FOCUSIQ_MODEL.md`](../FOCUSIQ_MODEL.md) for how the model was built.

**Live:** https://calmin30-gkam.onrender.com/health

## Endpoints

### `GET /health`
```json
{"status": "ok", "model_version": "v5-survey-45", "expected_features": ["stress_level"], "database_configured": true}
```

### `POST /predict`
Returns a prediction only; nothing is saved.
```json
{"stress_level": 7}
```

### `POST /checkin`
Validates the answers, computes today's focus score from them, predicts, and saves the row to Supabase.

| Field | Range | Required |
|---|---|---|
| `stress_level` | 1–10 | ✅ |
| `focus_25min`, `mind_wandered`, `finished_tasks`, `delayed_start`, `last_minute` | 1–5 (1 = Strongly disagree … 5 = Strongly agree) | ✅ |
| `sleep_hours` | 0–14 | optional |
| `exercise_days` | 0–7 | optional |
| `study_hours` | 0–16 | optional |
| `caffeine` | 0–5 | optional |
| `phone_before_bed` | 0–2 | optional |
| `bedtime` | 0–3 | optional |

Response:
```json
{"focus_score": 30.8, "procrastination_risk": "High", "procrastination_score": 75.8,
 "your_focus_today": 20.0, "saved": true, "model_version": "v5-survey-45"}
```
Out-of-range values get a `400` with a `details` list. If the database is down, the user still gets their result, with `"saved": false`.

## Environment variables (set in Render, never commit them)

| Name | What |
|---|---|
| `SUPABASE_URL` | `https://<project>.supabase.co` |
| `SUPABASE_SERVICE_KEY` | Supabase **service_role** key (server-side only) |
| `ALLOWED_ORIGIN` | the website's URL (CORS); defaults to `*` |
| `PYTHON_VERSION` | `3.11.9` |

## Database

Run `schema.sql` once in the Supabase SQL Editor (it creates the `checkins` table with range checks and row-level security on). Then import `survey_seed.csv` to load the 45 original survey responses.

## Retraining

```bash
export SUPABASE_URL=...  SUPABASE_SERVICE_KEY=...
python train.py          # report only
python train.py --save   # save new models if they beat the current ones on unseen check-ins
```
Keep `scikit-learn==1.6.1` everywhere: a model saved with one version may not load in another.

## Run locally
```bash
pip install -r requirements.txt
python app.py            # http://127.0.0.1:5001
```
