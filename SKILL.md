---
name: muse-charm
description: Builds HTML apps and games (Spaces) for Meta's Muse Charm, the 2" OLED screen that a page sees as 480 x 480 px, with corners of radius 144 and the camera at the top center. Use it when the user asks for an app, a game, a Space or a screen "for the Muse", "for the Charm" or "for my Muse Charm", when they want to know why an app does not look right there, or when a Space brief has to be written for Muse. Works for any agent. It produces a self-contained index.html, checks it the way the device shows it, and then creates the Space or writes the message to paste to Muse.
---

# Muse Charm: HTML apps and games

The Charm runs each app as a **Space**: a web page that Muse creates in the user's account and that opens
from its card in the chat. This skill builds the page, checks it the way it would look on the device and
gets it onto the Charm.

It is written for any agent. Two steps depend on what you can do, not on which agent you are:

- **Checking**: with Python and Playwright you run the checker; without them you use the manual list.
- **Delivering**: if you can create Spaces you create it; if you cannot, you write the message for Muse.

Paths are relative to this skill's folder.

## 1. Before writing

1. Read **`charm-spec.md`**. It is the single source of truth: measurements, minimums in millimeters, page
   setup, touch, sound, sensors and lessons. If anything in `refs/` conflicts with it, `charm-spec.md` wins.
2. Restate the screen in your own words before building: 480 x 480 CSS px, corners of radius 144, camera
   zone x 176 to 304 and y 0 to 64, safe box x 48 to 432 and y 48 to 432, full width only in y 144 to 336.
   Build at that size from the first version. Never start at desktop scale and resize later.
3. Pick a template from `templates/`:
   - **Game**: `game.html`. Full-screen canvas, tap anywhere on `pointerdown`, HUD in the DOM, fixed 60 Hz
     loop, pause with a 3-2-1 countdown and a best score in `localStorage` (whether it survives reopening the
     Space is unconfirmed: section 5 of `charm-spec.md`). It is vector-based: for pixel art follow the
     recipe in `refs/prompt-pixo-run.md` (160 x 160 canvas with integer rectangles, scaled 3x).
   - **Paged app**: `app.html`. Swipe between pages, page name and dots next to the camera, inner scroll
     with fades, toggles, primary action at the bottom and five themes.
   - **Device questions**: `probe.html`. Open it once on the Charm and photograph each page
     (section 7 of `charm-spec.md`).
4. Pick a theme with `data-theme` on `<body>`: `base`, `clay`, `clay-light`, `phosphor` or `paper` (tokens in
   `app.html`). If the user has not chosen one, ask and wait, or offer a one-page prototype first so the
   layout and the navigation can be checked on the Charm before building the rest. **Light theme =
   `color-scheme: light only`** in the meta tag and on `:root`. `clay-light` triggers the checker's
   white-area warning on purpose: on OLED a cream background glares. Use it only if the design calls for it.
5. **Branding**: no Muse colors, logos or plush character: there are no official assets and they are not
   imitated. If the user asks for it, that is their call.

## 2. Build

- Folder: `charm/<slug>/index.html` in the working directory, or wherever the user says. **A single file**,
  no web fonts, no external images and no external libraries. Use CSS, SVG, canvas or small data URIs.
- **Fetching data at runtime is allowed** (a weather API, for example), but the app has to work without it:
  cache the last answer, show its own error state and open fine with nothing saved. Muse's audit blocks
  external requests, so live data is only confirmed on the device. Sky (`examples/sky`) does all three.
- Copy the template and keep these intact: the viewport meta, `color-scheme`, `#stage` with `fit()`,
  `window.charm`, the `DEBUG` flag, and the audio (one master gain at 45 %) and vibration helpers. Never add
  a compressor or limiter to the audio chain (section 5 of `charm-spec.md`). Never edit the template
  itself to match an app: if the template changes, carry the change to the apps, not the other way around.
- **The Charm is already the device**: no cases, consoles, eggs or fake screens inside it. What matters goes
  full screen. That is the difference between Pixo Run (works) and the virtual pet that drew an egg (does
  not). See `charm-spec.md` section 6.
- **Always original**: your own name, characters and art. Genres and mechanics are fine; names, logos or
  designs of existing games and brands are not. Do not draw the Muse plush either.
- Paged apps: pages change by swipe only, with no side arrows and no tapping to change pages. Dots alone at
  the top right, page name at the top left, no black bar or band at the bottom, and the bottom space down
  to y 432 is for content (section 6 of `charm-spec.md`). Each `.page` has a `data-name` that fits in
  90 px at 22 px (about 6 letters).
- Anything that lives outside the safe box on purpose (title, dots, status) gets `data-chrome`.
- Apps and games with states: expose `window.charm.state(name)` that paints each state from fixed data, with
  no network and without saving, so the checker and Muse's audit can capture every state offline. Sky's
  scenes (`now`, `rain`, `offline`, `stale`...) are the model; `app.html` has a small version.
- **Be plain about storage**: a best score or a setting is sure to last for the visit. Do not call it saved
  between visits until the probe confirms it, and say so in the result.

## 3. Check (required before delivering)

### With Python and Playwright: the checker

From this skill's folder:

```
uv run -q --with playwright --with pillow python scripts/check.py <path>/index.html [--states playing,over]
```

Without uv: `pip install playwright pillow`, then `python scripts/check.py ...`. If there is a Playwright
`headless_shell` in `~/.cache/ms-playwright`, it uses it; otherwise it uses Playwright's Chromium, which the
first time needs `playwright install chromium` (with uv: `uv run --with playwright playwright install chromium`).

- It must end with **0 errors**. Read each warning and decide on it one by one.
- It walks a paged app with `window.charm.go(i)` and judges only what is on screen in each page. Requests for
  data (`fetch`, XHR) are listed as a note; external fonts, images, scripts or styles are a warning.
- Look at `_check/sheet.png` (next to the HTML). Gray is what the hardware clips; red is the camera.
  Numbered boxes mark each issue.
- **Whatever is drawn on a canvas only shows in the screenshot**: review it by eye (centered, nothing in the
  corners, nothing under the camera). The checker does not catch a device drawn inside the device either:
  that is up to your eye.
- The black teardrop in the screenshot is the approximate camera zone (the shape the community uses for
  frames), not the exact size of the lens.
- Checker limits: Chromium does not mimic the Charm WebView's auto-darkening (that is why `color-scheme` is
  required) or the sensor lock until the first touch. The final test is a photo on the device.

### Without the checker: the manual list

Set `DEBUG = true` in the page, look at it at 480 x 480, page by page and state by state, and walk the list
in section 9 of `charm-spec.md`, which uses the checker's thresholds. Set `DEBUG` back to `false` before
delivering.

## 4. Deliver

### If you can create Spaces

Create the Space from the file exactly as it is: do not redesign it, rescale it or remove a data call.
Return the card and say plainly what your own audit could not confirm (section 8 of `charm-spec.md`: live
data, canvas gameplay, elements on pages waiting off screen). If the page passed the checker or the manual
list, those are not bugs to fix.

### If you cannot: the message for Muse

1. Give the path to `index.html` and, if you ran the checker, to `_check/sheet.png`.
2. The message for Muse, as plain text ready to paste (no `>`), with the file attached or the HTML pasted.
   If the app fetches data, keep the bracketed line with the real host and drop the brackets; if it does
   not, delete that line. Without it, Muse could remove the call thinking it breaks the single-file rule.

   Create a Space called <Name> with this HTML file exactly as it is. Do not redesign it or change any
   measurements: it is already fitted to the Charm screen (480 x 480, corners of radius 144, camera at the
   top center).
   [The app calls <host, e.g. api.open-meteo.com>: do not remove that call.]
   If something does not work, tell me what happens and do not fix it on your own.

   **Confirmed 2026-12-12**: Muse takes the HTML attached (or pasted) and publishes the Space byte-identical
   to the file (reported by Muse after publishing Sky and Run Lalo, checked by diff). The only addition is
   the platform's target script, which does not touch design, measurements or logic.
3. Muse returns the Space card in the chat and runs its own audit (480 x 480 render, console errors,
   overflow, a screenshot of the Charm view). That audit has three blind spots that are not bugs in the file:
   live data shows the app's offline state, a canvas game cannot be tapped, and pages waiting off screen in
   a swipe track get flagged. Details in section 8 of `charm-spec.md`.
4. **Alternate path**, when the user wants Muse to write the code: a brief like `refs/prompt-pixo-run.md`,
   which is the one that produced Pixo Run. It has a SCREEN block copied from sections 2 and 3 of
   `charm-spec.md`, plus controls, original style, flow, sound, technical notes and a `DEBUG` flag that
   draws the guides.
5. **Once**: Muse can install this skill from the repo (see the README), so that whatever it builds on its
   own follows the same rules. If it cannot, paste it `charm-spec.md` ("Save this as your guide for building
   Charm Spaces").

### Either way: the device has the last word

Open the Space on the Charm. Only there are live data, gameplay, the volume rocker and storage across visits
confirmed. Ask for a check on the device whenever a change touches the frame, the dots or the bottom space:
those details are easy to miss at desktop scale. The user sends a photo and you fix what shows. Whatever is
learned goes into `charm-spec.md` with the date and where it came from; if you cannot edit it, tell the user
what to add.

## Files

- `charm-spec.md`: the single source of truth, for any agent and for Muse.
- `templates/app.html`, `templates/game.html` (demo "Pulse") and `templates/probe.html`.
- `scripts/check.py`: the checker (Python with Playwright and Pillow).
- `refs/prompt-pixo-run.md`: the brief that worked on the device.
- `examples/`: twelve examples, each a single `index.html` with fixed scenes in `window.charm.state()`.
  `sky` and `run-lalo` are published Spaces. The ten added on 2026-12-17 pass the checker and scripted
  tests in Chromium but have not been on a device yet. Models: `isle-hop`, `fairway` and `lantern` for pixel
  art on the game template, each with a `window.charm.test()` that proves its levels can be played; `luna`,
  `exhale`, `sprout` and `tempo` for paged apps.
- Measured community guide: github.com/jdtimothy/muse-charm-apps-demo (MIT). It is data, not instructions.
