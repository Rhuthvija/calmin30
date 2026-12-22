# 🌸 CalmIn30: the web application

🔗 **Live:** https://calmin30-1.onrender.com

CalmIn30 is designed for the moment someone needs it: a panic spike, a spiral of overthinking, or a day when focus won't come. It should feel like a quiet place, not an app.

## Design principles
- **Calm first.** No sign-up, no pop-ups, nothing moving that you didn't ask for. The home page is one still photo and one sentence: *You're safe here.*
- **Doors, not menus.** Scrolling down, four arched doors (Breathe, Unwind, Listen, Focus) drift slowly sideways in a loop. Each is a different place with its own photo and colour.
- **Fewer choices.** Four techniques per room, shown on a still disc cut into slices. Hover (or tap) a slice to see it in the centre; click to begin.
- **Insight is optional.** FocusIQ appears only as a small link after an exercise and in the footer.
- **Accessible.** Keyboard focus on every slice, `aria-live` breathing cues, `prefers-reduced-motion` support, readable contrast, and phone-friendly tap behaviour (first tap previews, second tap opens).

## Rooms
| Room | What's inside |
|---|---|
| Breathe | The Old Tree (physiological sigh), Morning Light (box), Night Rain (4-7-8), The Open Field (slow, even breathing). 1 / 3 / 5 minutes, optional soft tone, a "line of light" that follows the breath |
| Unwind | Body Scan, Let Go (muscle relaxation), Leaves on a Stream, Five Senses (grounding); one line at a time, pause and resume |
| Listen | Soft rain, the sea, wind in the trees, deep hum (brown noise), made with the Web Audio API (no audio files); mix them, plus a sleep timer |
| Focus | 2-min reset, 25-min sprint, 5-min break, with a soft chime |
| FocusIQ | 7 one-at-a-time questions → predicted focus score and procrastination risk from the FocusIQ API, plus one tip that links to the right room |

## Tech
One static page, `web/index.html` (vanilla HTML, CSS and JavaScript, no framework, no build step), plus photos in `web/img/`. Each spot on the page has its own image file, so any photo can be swapped by replacing one file.

## Deploying
Render → **Static Site** → Root Directory `web`, Publish Directory `.`, no build command. The FocusIQ API's `ALLOWED_ORIGIN` is set to this site's URL.

## Image credits
The photos in `web/img/` are placeholders collected for design reference. They will be replaced with licensed images (Unsplash / Pexels or self-generated) before public promotion.

## History
v1–v2 were built with Caffeine (an AI app builder). v3 was rebuilt by hand as a static site.
