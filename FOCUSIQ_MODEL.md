# 🤖 FocusIQ: Predicting Focus & Procrastination from Real Student Data

FocusIQ is the machine-learning part of **CalmIn30**. A student answers a 30-second check-in, and FocusIQ predicts their **focus score** and **procrastination risk** for the day.

> **Version 5** (Dec 2026): retrained from scratch on a survey I designed and ran myself, after testing and rejecting two public datasets.

---

## 1. Why I rebuilt the model

Earlier versions (v1–v4) were trained on the UCI *Student Performance* dataset (`student-mat.csv`). It describes Portuguese secondary-school students and their grades, not focus. "Focus" had to be invented from other columns, so the model was learning a made-up target.

For v5 I wanted the target to be **something students actually report about their own focus**.

## 2. Collecting the data

I designed a Google Form survey for college students:

| Section | Questions |
|---|---|
| Lifestyle | sleep hours, bedtime, sleep quality, screen time, phone use before bed, study hours, exercise days, caffeine, stress (1–10) |
| Focus (5-point agree scale) | *I could focus for 25 minutes without getting distracted* · *My mind wandered often* · *I finished the tasks I planned* · *I delayed starting my tasks* · *I left things to the last minute* |
| Quality control | consent question, attention-check question |

**61 responses → 45 clean rows** after:
- removing 2 rows without consent
- removing 14 rows that failed the attention check
- parsing free-text answers ("3 hrs 45 mins" → 3.75, "6-7" → 6.5) and capping impossible values (e.g. sleep > 14 h)
- handling double-ticked grid answers: close answers are averaged, contradictory ones (e.g. *Strongly disagree* + *Strongly agree*) are set to missing

### Targets
- **Focus score (1–5):** the average of the 5 focus items. The 3 negatively worded items are reverse-scored with `6 − x`, so a higher score always means better focus.
- **Procrastination (1–5):** the average of *delayed start* and *last minute*.

## 3. What the data showed

Correlation with focus score (n = 45):

| Feature | r | Direction makes sense? |
|---|---|---|
| **Stress** | **−0.56** | ✅ more stress → worse focus |
| Exercise days | +0.19 | ✅ |
| Sleep hours | +0.16 | ✅ |
| Caffeine | −0.15 | ✅ |
| Study hours | +0.15 | ✅ |
| Phone before bed | −0.12 | ✅ |
| Bedtime (later) | −0.10 | ✅ |
| Screen time | −0.07 | ≈ no effect |

Every direction is plausible, but only **stress** is strong. Average focus score by stress level:

| Stress | Avg focus (1–5) | Students |
|---|---|---|
| 1–3 | 3.32 | 11 |
| 4–6 | 2.85 | 14 |
| 7–10 | 2.39 | 20 |

Stress also predicts procrastination (r = **+0.41**).

## 4. Public datasets: tested and rejected

Before settling on 45 rows, I cleaned two free public datasets, mapped their answers onto my survey's scales, trained on them, and **tested on my 45 real students**.

Average error on my students (lower is better):

| Trained on | Model | Error |
|---|---|---|
| *Guess the average for everyone* | — | **0.609** |
| Student Insomnia dataset (1,787 rows, 809 duplicates removed → 978) | Ridge | 0.679 ❌ |
| Student Insomnia dataset | Random Forest | 0.616 ❌ |
| Sleep Patterns of College Students (1,220 rows) | Ridge | 0.705 ❌ |
| Sleep Patterns of College Students | Random Forest | 0.752 ❌ |
| Insomnia + my survey combined | Ridge | 0.654 ❌ |
| **My survey only (Leave-One-Out)** | **Ridge, stress** | **0.487 ✅** |

**Every model trained on public data did worse than simply guessing the average.** The reasons:
- *Sleep Patterns*: its features have almost zero correlation with concentration (|r| ≤ 0.06). The answers behave like noise.
- *Insomnia*: the relationships point the **wrong way** (more sleep → worse focus, r = −0.33; more exercise → worse focus, r = −0.38), the opposite of my survey and of common sense.

Cleaning fixes *format* problems (duplicates, units, typos). It can't fix data whose *content* is noisy or contradictory, so I didn't use either dataset.

## 5. The model

```
SimpleImputer(median) → StandardScaler → Ridge(alpha = 1.0)
input: stress (1–10)
```

| Target | Guess-average error | FocusIQ error (Leave-One-Out) |
|---|---|---|
| Focus score | 0.609 | **0.487** |

**Why so simple?**
- With 45 rows, Leave-One-Out testing is the honest way to measure error: train on 44 students, predict the 45th, and repeat 45 times.
- Adding sleep and exercise made the model *worse* (0.514). With this little data, weak features add more noise than signal.
- Ridge regularisation keeps the model from chasing noise.

The API shows scores as 0–100 (`(score − 1) / 4 × 100`) and labels procrastination as Low (< 2.5), Medium (2.5–3.5) or High (≥ 3.5).

## 6. The data flywheel

45 rows is a pilot, so the app is built to grow its own dataset:

1. Every FocusIQ check-in on the website is saved anonymously to a **Supabase** (Postgres) table, with database-level range checks.
2. Each row also stores the model's prediction and model version, so accuracy can be tracked over time.
3. `focusiq-api/train.py` pulls all check-ins, retrains, and compares the new model with the current one **only on app check-ins the current model has never seen**. It replaces the model only if the new one is better.

As the app collects more check-ins, sleep, exercise and the other features can be re-tested and added once they actually help.

## 7. Limitations (honest)

- 45 students, mostly from my own network, so the sample isn't representative.
- Everything is self-reported, on a single day.
- The prediction is an estimate for self-reflection, **not a diagnosis**.

## Files

| File | What it is |
|---|---|
| `focusiq-api/app.py` | Flask API: `/predict`, `/checkin`, `/health` |
| `focusiq-api/focus_model.pkl`, `procrastination_model.pkl` | trained pipelines (scikit-learn 1.6.1) |
| `focusiq-api/schema.sql` | Supabase table definition |
| `focusiq-api/survey_seed.csv` | the 45 clean survey responses (anonymous) |
| `focusiq-api/train.py` | retraining script |
