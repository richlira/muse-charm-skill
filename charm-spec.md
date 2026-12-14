# Muse Charm: the screen and the rules for apps and games (Spaces)

Single source of truth. The `muse-charm` skill uses it in Claude Code, and you can paste it to Muse as is so it
builds Spaces with the same rules. Updated 2026-12-13.

Source tags:
- **[Meta]**: Meta's official spec sheet at meta.com/muse-charm/charm or Meta's announcement.
- **[Community]**: measured on a real Charm by the community (MIT guide in jdtimothy/muse-charm-apps-demo,
  Dec 6, 2026). A single measured source; other guides repeat the same figures.
- **[Author]**: a rule from the author, from their app template, from the working rules Muse keeps for them, or
  from the Pixo Run prompt (which did work on the device). A design decision, not a measurement.
- **[Recommendation]**: a recommendation not measured on the device (from the author's design-systems document, converted to millimeters).
- **[Derived]**: calculated from the above.
- **[Muse]**: reported by Muse, from publishing the example Spaces or from building Pixo Run with the author
  (Dec 11 to 12, 2026). Not measured by the author on the device.
- **[Unconfirmed]**: nobody has tested it, or the sources disagree. The probe page settles it.

## 1. The device

| Item | Value | Source |
|---|---|---|
| Screen | 2" OLED, 466 x 466 physical pixels, 36 x 36 mm active area, up to 2,000 nits | [Meta] |
| Density | ~329 ppi | [Derived] |
| Page viewport | 480 x 480 CSS px (1 CSS px = 0.97 physical px) | [Community] |
| Real size of 1 CSS px | 0.075 mm (36 mm / 480) | [Derived] |
| Shape | Square with corners of radius 144 px. The hardware clips them | [Community] |
| Camera | Lens at the top center. Keep-out zone x 176 to 304, y 0 to 64 | [Community] |
| Inputs | Touch (multitouch), button with fingerprint reader, split volume rocker, voice, 9 MP rear and 5 MP front cameras, 3 microphones, speaker | [Meta] |
| Other | 4 GB RAM, 64 GB, 5G RedCap, Wi-Fi 6, Bluetooth 6.0, GPS, IP54, 72 g, 53.6 x 53.4 x 21.9 mm, up to 24 h battery, 299 USD | [Meta] |
| Runtime | Android 16 WebView; the User-Agent contains `Muse Charm` | [Community] |
| Apps | Spaces: web pages that Muse creates in the user's account. They open from their card in the chat; there is no app list on the device | [Community] |
| Publishing | Muse publishes an attached or pasted HTML file as is, adding only its target script (section 8) | [Muse] |

**Scale.** The Mac app preview shows a Space about 3 to 4 times larger than the Charm does.
Something that looks fine on the Mac can be 1.5 mm tall in your hand. Design in millimeters, not in the preview.

## 2. Geometry (coordinates in CSS px, origin at the top left)

```
        0        176   304       480
   0    +----------[ camera ]------+   y 0-64: keep x 176-304 clear
        |  +------------------+    |
  48    |  |  SAFE BOX        |    |   inset 48 on all 4 sides
        |  |  x 48-432        |    |
 144    +--+  y 48-432        +----+   y 144-336: straight band, full width OK
        |  |                  |    |
 336    +--+                  +----+
        |  |                  |    |
 432    |  +------------------+    |
 480    +--------------------------+
```

- **Safe box x 48 to 432, y 48 to 432**: everything that is read or touched. [Community] [Author]
- **Camera x 176 to 304, y 0 to 64**: nothing important. Never draw a fake lens or hole. [Community]
- **Band y 144 to 336**: the only edge-to-edge strip. The playfield of a game goes here. [Community] [Author]
- **Outside the safe box**: only backgrounds and chrome (page name, dots, status), always away from the curve.
- **Corners**: at `d` px from the top or bottom edge, the minimum side margin is
  `144 - sqrt(144² - (144 - d)²)`. [Derived]

| d (px from top or bottom) | 20 | 40 | 60 | 80 | 100 | 120 | 144+ |
|---|---|---|---|---|---|---|---|
| minimum side margin (px) | 71 | 44 | 27 | 15 | 7 | 2 | 0 |

- Next to the camera (y 0 to 64) a short label fits on each side: on the left between x ~70 and 170,
  on the right between x ~310 and 410. About 6 letters at 22 px (90 px wide); the checker measures it.
- If you draw a frame that crosses the top center, it has to dip around the camera in a teardrop shape
  (150 px wide, 46 px deep) or stop before x 176. A straight line there gets clipped. [Community]

## 3. Sizes in millimeters

| Use | Minimum | In the hand | Source |
|---|---|---|---|
| Hero number (score, main value) | 56 px | 4.2 mm | [Recommendation] |
| Values | 32 px | 2.4 mm | [Recommendation] |
| Text that matters | 22 px | 1.65 mm | [Recommendation] (Pixo Run uses 21: [Author]) |
| Non-essential labels | 16 to 21 px | 1.2 to 1.6 mm | [Recommendation] |
| Measured absolute floor | 13 px | 1 mm | [Community]. Do not use it |
| Primary action | 96 px | 7.2 mm | [Derived] (like Apple's iPhone minimum) |
| Regular control | 64 px | 4.8 mm | [Recommendation] |
| Absolute touch floor | 48 px | 3.6 mm | [Community]. Secondary controls only |
| Spacing between controls | 12 px | 0.9 mm | [Recommendation] |

One idea per screen, one to three numbers per glance, and lines of 30 characters at most.
If something does not fit, cut it or remove it; never shrink it below the table.

## 4. The page: required setup

- A single self-contained HTML file. No web fonts, external images or external libraries: draw with CSS, SVG
  or canvas. System font stacks: `system-ui, Roboto, sans-serif`, `Georgia, 'Noto Serif', serif`,
  `ui-monospace, 'Roboto Mono', monospace`.
- Fetching data at runtime (an API) is fine, as long as the app works without it: cache the last answer,
  show its own error state and open fine with nothing saved. [Author]
- `<meta name="viewport" content="width=device-width, initial-scale=1, user-scalable=no">`. Do not hardcode `width=480`.
- **Declare the color scheme**: `<meta name="color-scheme" content="dark only">` (or `light only` if the design
  is light) and the same on `:root`. The Charm is locked in dark mode and recolors pages that do not declare it:
  a light design comes out inverted. [Community]
- A 480 x 480 `#stage`, `position:fixed`, centered with `translate(-50%,-50%)` and scaled with a `fit()`
  function for the phone and the Mac. Do not center it with flex or grid. Do not round the stage: the hardware clips it.
- `html,body{overflow:hidden}`, `touch-action:manipulation`, no text selection and no context menu.
- **No page scroll.** A long list goes in an inner scroll container with fades at the top and bottom. [Author]
- Pure black `#000` background: on OLED it is free and looks better. Avoid large areas of pure white.
  The panel shifts browns toward pink and greens toward turquoise. [Community]
- Text only on flat backgrounds, with 4.5:1 contrast or more; 7:1 for anything read in sunlight.

## 5. Touch, sound, vibration and sensors

- **Touch**: Pointer Events (`pointerdown`, `pointerup`, `pointercancel`). In games, act on `pointerdown`,
  never on `click`. Tap, double tap and long press (~650 ms) work with the setup above. No hover and no keyboard. [Community]
- **Swipe**: apps change pages by swipe only, with no side arrows and no tapping to change pages. [Author]
  Whether a horizontal swipe always reaches the page is [Unconfirmed]: the Pixo Run prompt says the swipe
  belongs to the system, and the probe settles it. Until then, games do not use dragging.
- **No keyboard and no paste**: if an app needs text (a token, an address), enter it on the phone. [Community]
- **Sound**: route everything through one master GainNode that starts at 0.4 to 0.5, and create or resume
  the AudioContext on the first touch. [Community] Never put a compressor or limiter in the chain: in Pixo
  Run one made the game ignore the system volume, and taking it out fixed that (2026-12-11). [Muse]
  Whether plain Web Audio follows the volume rocker is [Unconfirmed]: the community guide says it always
  plays at 100 %, Pixo Run without the limiter followed the rocker. The probe settles it. If it sounds too
  quiet on the device, raise the master: Pixo Run's volume had to be tripled. [Muse]
- **Vibration**: `navigator.vibrate` works. Pulses of 8 to 30 ms, always inside try/catch. [Community]
- **Sensors**: accelerometer and gyroscope at 60 Hz (`new Accelerometer({frequency:60})`, `new Gyroscope(...)`).
  No reading arrives until the first touch: add a big "Start" button that is that touch.
  Pitch and roll come from a complementary filter of accelerometer plus gyroscope, alpha 0.90. [Community]
- **Not available**: compass, magnetometer with north, ambient light or proximity. Nor camera, microphone or GPS inside the Space. [Community]
- **Battery**: `navigator.getBattery()` works without a permission prompt. [Community]
- **Pause**: games pause on `visibilitychange` and `pagehide` (the round button leaves the Space) and
  resume with a 3, 2, 1 countdown. [Author]
- **Saving**: `localStorage` inside try/catch, small data only (best score, settings). It works within a
  visit. [Community] Whether it survives closing and reopening the Space is [Unconfirmed]: Pixo Run's best
  score did not. [Muse] Design so the app opens fine with nothing saved. Say it plainly: if a best score
  only lasts for the visit, the result says so, and nothing is called "saved between visits" until it has
  been checked on the device. [Author]

## 6. Design that works at 2 inches

- **The Charm is already the device.** Never draw a device inside the device: no case, no console, no
  egg, no fake screen with a bezel. What matters goes full screen. [Author] (their screenshots of Pixo Run and of a virtual pet)
  - Bad example: a virtual pet that drew an egg and left the game screen at 248 x 207 px (22 % of the
    area). Its icons were 17 to 28 px tall (1.3 to 2.1 mm), in a 38 px touch strip, and the keychain
    hole landed at (240, 44), inside the camera zone. Measured on its screenshot from 2026-12-11.
  - Good example: Pixo Run fills the 480 x 480. The playfield sits in the 144 to 336 band, the ground at y 336 and
    the title inside the safe box.
- **Games**: tapping anywhere is the control. Edge-to-edge background, minimal HUD inside the safe
  box. Pixel art on an internal 160 x 160 canvas (or 120 x 120) scaled 3x (or 4x) without smoothing. The panel
  rescales 480 to 466, so pixels are never exact: at 3x or more it does not show.
- **Apps**: few pages (5 at most), one task per page. Page name at the top left next to the camera, moved
  right so it does not hug the curve. Small dots alone at the top right, with no words beside them, and
  "Swipe for more" only on the first page. No black bar and no band at the bottom covering the design: the
  space down to y 432 is for content, and the primary action is anchored there, inside the safe box. [Author]
- **Color**: one accent per screen. Color never goes alone: pair it with a shape or text.
- **Motion**: animate `transform` and `opacity` at 30 to 60 fps. Pause what is not visible and respect `prefers-reduced-motion`.
- **Final test**: a photo of the Space on the device at arm's length. A Mac screenshot proves nothing.

## 7. To confirm on the device (probe page)

1. That `innerWidth` is 480, `devicePixelRatio` ~0.97 and the User-Agent says `Muse Charm`.
2. Whether a horizontal swipe reaches the page or the system takes it.
3. Whether the system draws anything over the Space at the top (y 0 to 64) or the bottom (y 432 to 480).
4. That a 133 px bar measures 1 cm with a ruler (checks the 0.075 mm per px).
5. How the 48, 64 and 96 px buttons feel under a finger.
6. That `localStorage` survives closing and reopening the Space: the probe counts visits.
7. Whether Web Audio follows the volume rocker: the probe plays a tone, move the rocker while it sounds.

## 8. From HTML file to Space

Seen on 2026-12-12, when Sky and Run Lalo were attached in Muse's chat and turned into Spaces. [Muse]

- Muse creates the Space as a static page with the Charm as target and returns its card in the chat.
- The published page is byte-identical to the file. The only addition is the platform's target script
  (`hatch-space-target`). Muse does not redesign, rescale or "adapt" the file when the message forbids it.
- Then Muse runs its own audit: a 480 x 480 render, console errors, overflow and a screenshot of the Charm
  view. It has three blind spots, and none of them is a bug in the file:
  1. **External requests are blocked** in the audit sandbox. An app with live data shows its own offline
     state there. On the published Space the call goes out normally, but the real data is only confirmed
     on the device.
  2. **A canvas game cannot be tapped** by the audit if the canvas exposes no accessible nodes, so it cannot
     start the game. Gameplay is only confirmed on the device.
  3. **Paged apps get false positives**: elements of the pages waiting off screen in the swipe track can be
     flagged as outside the rounded edge or unreachable. Judge geometry page by page, on the visible page.

## 9. Checking without the checker

For an agent that cannot run `scripts/check.py`. Set `DEBUG = true` in the page (the app and game templates
draw the safe box, the camera zone and the band), look at it at 480 x 480, page by page
and state by state, then set it back to `false`. The checker's thresholds:

1. Text and controls stay inside the screen shape: nothing cut by a corner (use the table in section 2).
2. Nothing in the camera zone, x 176 to 304 and y 0 to 64.
3. Everything read or touched sits inside the safe box, x 48 to 432 and y 48 to 432. Only chrome (page
   name, dots, status) lives outside it, away from the curve.
4. Text: 16 px is the floor, 22 px for anything that matters. Below 22 only for non-essential labels.
5. Touch targets: 48 px is the floor, 64 px comfortable, 96 px for the main action.
6. Each page name fits in 90 px at 22 px, about 6 letters.
7. The page itself never scrolls. A long list scrolls inside its own container.
8. The viewport meta has `width=device-width` and `user-scalable=no`.
9. `color-scheme` is declared in the meta tag and on `:root`, matching the background: `dark only` on a dark
   one, `light only` on a light one.
10. No external fonts, images, scripts or styles. A data request is fine if the app works without it.
11. No errors in the console, and no local file the page asks for that does not exist.
12. In a 900 x 600 window, `#stage` ends up centered and 600 x 600 (`fit()`).
13. Less than 30 % of the screen almost white.
14. Whatever a canvas draws: centered, nothing in the corners, nothing under the camera, and no device drawn
    inside the device.
