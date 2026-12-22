# 🌸 CalmIn30

**Calming tools for students dealing with anxiety, panic attacks and ADHD**, plus **FocusIQ**, a small ML model trained on real student survey data that predicts focus and procrastination risk.

🔗 **Live site:** https://calmin30-1.onrender.com
🔗 **API:** https://calmin30-gkam.onrender.com/health

---

## What's inside

**For calm**
- 🌬️ **Breathe:** 4 techniques on a still, sliced disc: physiological sigh (panic), box breathing, 4-7-8 (sleep), slow even breathing. Inside, a full-screen photo with a single line of light that widens and narrows with each breath.
- 🧘 **Unwind:** 4 short guided rests (body scan, letting go of tension, leaves on a stream, five senses), shown one calm line at a time
- 🌧️ **Listen:** rain, sea, wind and a deep hum, synthesised live in the browser, with a sleep timer
- ⏳ **Focus:** a gentle timer for ADHD (2-min reset, 25-min sprint, 5-min break)

**For insight**
- ✦ **FocusIQ check-in**: 30 seconds and anonymous. It predicts your focus and procrastination risk, then points you to the tool that helps most.

## Architecture

```
Browser (web/index.html, a single static page)
   │  POST /checkin
   ▼
FocusIQ API (Flask on Render) ── Ridge models (scikit-learn)
   │  insert
   ▼
Supabase Postgres (checkins table) ──► train.py retrains as data grows
```

## The ML story, in short

1. Designed and ran my own survey → **61 responses, 45 clean** after consent and attention-check filtering.
2. Found **stress** is the strongest signal (r = −0.56 with focus).
3. Tested 2 public datasets. Both did **worse than a guess-the-average baseline** on real students, so I excluded them.
4. Shipped a deliberately simple Ridge model (error 0.487 vs a 0.609 baseline, Leave-One-Out).
5. Built a **data flywheel**: every check-in is stored, and the model is retrained and replaced only when it improves on unseen data.

Full write-up: [FOCUSIQ_MODEL.md](FOCUSIQ_MODEL.md) · Website details: [WEB_APPLICATION.md](WEB_APPLICATION.md) · API: [focusiq-api/README.md](focusiq-api/README.md)

## Tech stack

HTML · CSS · JavaScript (SVG, Web Audio) · Python · Flask · scikit-learn · pandas · Supabase (Postgres) · Render

## Safety

CalmIn30 is a self-help tool, not medical care. In India, Tele-MANAS: **14416** (free, 24/7). Emergency: **112**.

---

Built by **Rhuthvija Allavala**, B.E. Artificial Intelligence & Data Science, CBIT.
