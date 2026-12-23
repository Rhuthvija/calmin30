# 🌸 CalmIn30: the web application

🔗 **Live:** https://calmin30-1.onrender.com

CalmIn30 is designed for the moment someone needs it: a panic spike, a spiral of overthinking, or a day when focus won't come. It should feel like a quiet place, not an app.

## Design principles
- **Calm first.** No sign-up, no pop-ups, nothing moving that you didn't ask for. The home page is one still photo and one sentence: *You're safe now. Just breathe.*
- **Doors, not menus.** Scrolling down, four arched doors (Breathe, Unwind, Listen, Focus) drift slowly sideways in a loop. Each is a different place with its own photo and colour.
- **Fewer choices.** Four breathing techniques, shown on a still disc cut into slices. Hover (or tap) a slice to see it in the centre; click to begin.
- **Insight is optional.** FocusIQ appears only as a small link after an exercise and in the footer.
- **Accessible.** Keyboard focus on every slice, `aria-live` breathing cues, `prefers-reduced-motion` support, readable contrast, and phone-friendly tap behaviour (first tap previews, second tap opens).

## Rooms
| Room | What's inside |
|---|---|
| Breathe | The Old Tree (physiological sigh), Morning Light (box), Night Rain (4-7-8), The Open Field (slow, even breathing). 30 sec / 1 min / 5 min, optional soft tone, a "line of light" that follows the breath. Hovering a slice turns the whole background into that photo |
| Unwind | Five Senses grounding (about 1 min), one line at a time, pause and resume |
| Listen | Soft rain, the sea and a morning forest (made live with the Web Audio API), plus a real recorded Om chant (`web/audio/om.mp3`); mix them, plus a sleep timer |
| Focus | 2-min reset, 25-min sprint, 5-min break, with a soft chime |
| FocusIQ | 7 one-at-a-time questions → predicted focus score and procrastination risk from the FocusIQ API, plus one tip that links to the right room |

## Tech
One static page, `web/index.html` (vanilla HTML, CSS and JavaScript, no framework, no build step), plus photos in `web/img/` and the Om recording in `web/audio/`. Each spot on the page has its own image file, so any photo can be swapped by replacing one file.

## Deploying
Render → **Static Site** → Root Directory `web`, Publish Directory `.`, no build command. The FocusIQ API's `ALLOWED_ORIGIN` is set to this site's URL.

## Image credits
Photos in `web/img/` are from Pexels and Unsplash (free licences) and Burst (desk photo by Samantha Hurley). The Om chant is "Single OM Chant Deep" by kalsstockmedia on Pixabay (Pixabay Content License).

## History
v1–v2 were built with Caffeine (an AI app builder). v3 was rebuilt by hand as a static site.
