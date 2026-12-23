# CalmIn30

**A quiet place to calm down in 30 seconds to 5 minutes.** CalmIn30 gives students simple, guided tools for panic, overthinking, poor sleep and ADHD-style focus struggles. It also includes **FocusIQ**, a small machine-learning model trained on a survey I ran with real students, which predicts today's focus and procrastination risk.

**Live site:** https://calmin30-1.onrender.com
**API health check:** https://calmin30-gkam.onrender.com/health

No sign-up, no ads, no tracking. Everything works in the browser, and the FocusIQ check-in is anonymous.

---

## Contents

- [What you can do](#what-you-can-do)
- [How it is built](#how-it-is-built)
- [FocusIQ: the ML part](#focusiq-the-ml-part)
- [Repository layout](#repository-layout)
- [Run it locally](#run-it-locally)
- [Deploy](#deploy)
- [Design decisions](#design-decisions)
- [Credits](#credits)
- [Safety](#safety)

---

## What you can do

The home page is one still photo and one line: *You're safe now. Just breathe.* Scroll down and four arched "doors" drift slowly sideways. Each one leads to a different room.

| Room | What it does | Length |
|---|---|---|
| **Breathe** | Four techniques on a still disc cut into slices. Hover over (or tap) a slice to preview it, and the whole background becomes that place. Click to begin. A line of light widens and narrows with each breath, with an optional soft tone. | 30 sec · 1 min · 5 min |
| **Unwind** | *Five Senses* grounding: name five things you see, four you can touch, and so on, one calm line at a time. | 1 min |
| **Listen** | Four sounds to sit with, which can be mixed: soft rain, the sea, a morning forest, and a deep human Om chant. Includes a sleep timer. | as long as you like |
| **Focus** | A gentle timer for ADHD: a 2-minute reset, a 25-minute sprint and a 5-minute break, with a soft chime. | 2 · 25 · 5 min |
| **FocusIQ** | Seven quick questions answered one at a time. Returns a focus score, your procrastination risk and one tip that links to the room that helps most. | about 30 sec |

### The four breathing techniques

| Name | Technique | When to use it |
|---|---|---|
| The Old Tree | Physiological sigh (two inhales, one long exhale) | When your heart is racing |
| Morning Light | Box breathing (4 · 4 · 4 · 4) | To steady yourself |
| Night Rain | 4 · 7 · 8 breathing | To fall asleep |
| The Open Field | Slow, even breathing | For everyday calm |

A **"Tell us how today feels"** link on the doors page offers three shortcuts: *My heart is racing*, *My thoughts won't slow down* and *I can't sleep*.

---

## How it is built

```
Browser ── web/index.html (one static page: HTML, CSS, vanilla JS)
   │          ├─ Web Audio API: breathing tones, rain, sea and forest made live
   │          └─ web/audio/om.mp3: real recorded Om chant
   │
   │  POST /checkin   (FocusIQ answers, anonymous)
   ▼
FocusIQ API ── Flask + gunicorn on Render
   │             └─ Ridge regression models (scikit-learn)
   │  insert row
   ▼
Supabase Postgres ── checkins table
   │
   └─► focusiq-api/train.py retrains the model when enough new check-ins arrive,
       and replaces it only if it does better on data it has never seen
```

**Tech stack:** HTML · CSS · JavaScript (SVG, Web Audio API) · Python · Flask · scikit-learn · pandas · Supabase (Postgres) · Render

The front end has no framework and no build step. It is a single `index.html` with hash routes (`#breathe`, `#unwind/ground`, `#listen`, `#focus`, `#focusiq`), so it loads fast and is easy to host anywhere.

---

## FocusIQ: the ML part

1. **Collected my own data.** I designed and ran a Google Form survey for college students: **61 responses, 45 clean rows** after removing rows without consent and rows that failed an attention check.
2. **Cleaned messy answers.** Free text like "3 hrs 45 mins" became 3.75, and "6-7" became 6.5. Impossible values were capped, and contradictory double-ticked answers were set to missing.
3. **Built honest targets.** The focus score is the average of five self-reported focus items, with negatively worded items reverse-scored. The procrastination score comes from two items.
4. **Found the main signal.** Stress had the strongest link to focus (r = −0.56).
5. **Tested public datasets and rejected them.** Two public student datasets both did *worse than guessing the average* on real students, so they are not used.
6. **Shipped a deliberately simple model.** Ridge regression had a Leave-One-Out error of **0.487**, against **0.609** for the baseline.
7. **Data flywheel.** Every check-in is saved, so the model can improve as more students use it. Retraining never slows the site down, because it runs separately and only swaps the model file when the new one wins.

Full write-up: [FOCUSIQ_MODEL.md](FOCUSIQ_MODEL.md) · Notebook: [FocusIQ_v3.ipynb](FocusIQ_v3.ipynb)

---

## Repository layout

```
calmin30/
├── web/                      # the website (deployed as a static site)
│   ├── index.html            # the whole app: layout, styles, logic
│   ├── img/                  # one photo per spot on the page
│   └── audio/                # om.mp3 + notes on optional recordings
├── focusiq-api/              # the FocusIQ backend
│   ├── app.py                # Flask API: /health, /predict, /checkin
│   ├── train.py              # retrain from Supabase check-ins
│   ├── focus_model.pkl       # trained focus model
│   ├── procrastination_model.pkl
│   ├── survey_seed.csv       # the 45 cleaned survey rows
│   ├── schema.sql            # Supabase table + permissions
│   ├── requirements.txt
│   ├── Procfile
│   └── README.md             # API reference
├── FOCUSIQ_MODEL.md          # how the model was built and evaluated
├── WEB_APPLICATION.md        # design notes for the website
└── FocusIQ_v3.ipynb          # earlier model notebook
```

---

## Run it locally

### Website

```bash
cd web
python3 -m http.server 8000
```

Open http://localhost:8000. Use a local server rather than opening the file directly, because the Om recording is only picked up when the page is served over HTTP.

### API

```bash
cd focusiq-api
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

export SUPABASE_URL="https://<your-project>.supabase.co"
export SUPABASE_SERVICE_KEY="<service-role key>"   # keep this secret
export ALLOWED_ORIGIN="http://localhost:8000"

python app.py        # runs on http://localhost:5001
```

Without the Supabase variables, `/predict` still works; `/checkin` just won't save rows.

Quick test:

```bash
curl -X POST http://localhost:5001/predict \
     -H "Content-Type: application/json" \
     -d '{"stress_level": 7}'
```

### Retrain the model

```bash
cd focusiq-api
python train.py
```

It waits until there are at least 15 new app check-ins, then compares the new model with the current one on rows neither has seen, and only saves it if it is better.

---

## Deploy

Both parts run on [Render](https://render.com).

| Service | Type | Settings |
|---|---|---|
| Website | Static Site | Root directory `web`, publish directory `.`, no build command |
| FocusIQ API | Web Service (Python 3.11) | Root directory `focusiq-api`, start command `gunicorn app:app`, environment variables `SUPABASE_URL`, `SUPABASE_SERVICE_KEY`, `ALLOWED_ORIGIN=https://calmin30-1.onrender.com` |

Pushing to `main` redeploys both. Create the database table once by running `focusiq-api/schema.sql` in the Supabase SQL editor.

> The Supabase service-role key goes **only** into Render's environment variables. Never put it in code, in Git or in a chat.

---

## Design decisions

- **Calm first.** No pop-ups, no sign-up and nothing moving that you didn't start. The photos are stills, not videos.
- **Short by default.** Exercises start at 30 seconds, because someone mid-panic won't commit to 5 minutes.
- **Fewer choices.** Four techniques in one room, and one exercise in Unwind. Fewer decisions means less stress.
- **Each spot has one image file.** Any photo can be swapped by replacing a single file in `web/img/` with the same name.
- **Accessible.** Keyboard focus on every slice, `aria-live` breathing cues, `prefers-reduced-motion` support, readable contrast, and phone-friendly taps (the first tap previews, the second opens).
- **Simple, honest ML.** A small model on real data beats a complex one on data that doesn't match the people using it.

---

## Credits

- **Photos:** [Pexels](https://www.pexels.com) and [Unsplash](https://unsplash.com), both free to use under their licences. One desk photo is by Samantha Hurley via [Burst](https://burst.shopify.com).
- **Om chant:** "Single OM Chant Deep" by kalsstockmedia on [Pixabay](https://pixabay.com), Pixabay Content License.
- **Rain, sea and forest sounds:** synthesised in the browser with the Web Audio API.
- **Fonts:** Cormorant Garamond and Inter, via Google Fonts.

---

## Safety

CalmIn30 is a self-help tool, not medical care. If you are struggling, please reach out to someone.
In India: **Tele-MANAS 14416** (free, 24/7) · Emergency: **112**

---

Built by **Rhuthvija Allavala**, B.E. Artificial Intelligence & Data Science, CBIT.
