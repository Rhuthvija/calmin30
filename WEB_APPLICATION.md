# 🌸 CalmIn30: the web application

🔗 **Live:** YOUR-SITE-LINK

CalmIn30 is designed for the moment someone needs it: during a panic spike, a spiral of overthinking, or when focus just won't come. The first screen calms you before you click anything, with an orb that breathes slowly in and out (5.5 seconds each way).

## Design principles

- **Calm first.** No sign-up, no pop-ups, nothing to install. The first thing you see is something to breathe with.
- **Route by feeling.** "How are you feeling right now?" sends *Panicking* to the physiological sigh, *Overthinking* to grounding, *Can't sleep* to 4-7-8, and so on.
- **A different place.** Animated scenes (golden hour, forest light, anime rain, night) and an immersive full-screen mode make the exercise feel like stepping outside.
- **Insight is optional.** FocusIQ appears as a small link after an exercise, never as an interruption.
- **Accessible.** Keyboard focus styles, `aria-live` breathing cues, `prefers-reduced-motion` support, readable contrast over every scene, and a bottom tab bar on phones.

## Features

| Area | Details |
|---|---|
| Breathing | 6 techniques with an animated orb and progress ring, 1 / 3 / 5 min / unlimited, soft tones, voice guidance |
| Meditations | 6 step-by-step sessions; the body scan and muscle relaxation light up a body figure; pause and resume |
| Grounding | 5-4-3-2-1 with optional typed answers |
| Sounds | rain, ocean, forest, singing bowl, brown noise; synthesised with the Web Audio API (no audio files); fade in/out, mixing, sleep timer; rain and forest change the scene |
| Scenes | painted live on a `<canvas>`: sun flare, rainbow lens streaks, dust and doves; sunbeams, pollen and leaves; rainbow, rain, splash sparkles and window drops; stars and shooting stars |
| Focus timer | 2-minute reset, 25-minute sprint, 5-minute break, with a chime |
| FocusIQ | intro → one question per screen → result with a tip that links to the right tool; handles the API's cold start ("Waking up FocusIQ…") |
| Safety | Tele-MANAS 14416 and 112 on the home page |

## Tech

One self-contained file, `web/index.html`: vanilla HTML, CSS and JavaScript with no framework and no build step.
- **Canvas 2D** for the scenes (pre-rendered glow sprites, frame-rate-independent motion, paused when the tab is hidden)
- **Web Audio API** for sound synthesis (pink and brown noise, filters, LFOs, a generated reverb)
- **Speech Synthesis API** for voice guidance
- **Fetch** to the FocusIQ API on Render

## Deploying

Render → **Static Site** → Root Directory `web`, Publish Directory `.`, no build command. Then set `ALLOWED_ORIGIN` on the API to the site's URL.

## History

v1–v2 were built with Caffeine (an AI app builder). v3 was rebuilt by hand as a static site, to remove the platform dependency and add the scenes, techniques and step-by-step check-in.
