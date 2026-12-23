<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/logo-dark.svg">
    <img src="docs/logo.svg" alt="muse-charm logo: the Charm screen with its camera and page dots" width="120">
  </picture>
</p>

<h1 align="center">muse-charm</h1>

<p align="center">An agent skill for Muse Charm apps</p>

<p align="center">
  <img src="https://img.shields.io/badge/license-MIT-E10600?labelColor=111111" alt="License: MIT">
  <img src="https://img.shields.io/badge/format-Agent_Skill-E10600?labelColor=111111" alt="Format: Agent Skill">
  <img src="https://img.shields.io/badge/tested_in-Claude_Code-E10600?labelColor=111111" alt="Tested in: Claude Code">
  <img src="https://img.shields.io/badge/screen-480_%C3%97_480-E10600?labelColor=111111" alt="Screen: 480 x 480">
</p>

An agent skill that builds HTML apps and games (Spaces) for the Muse Charm, checks them against the real
screen geometry, and gets them onto the device. It is a plain `SKILL.md` folder, written for any agent:
Muse can follow it and create the Space itself, and a coding agent such as
[Claude Code](https://claude.com/claude-code) can follow it, run the checker, and write the message you
paste to Muse.

The Charm page sees a 480 x 480 px viewport with corners of radius 144 and the camera at the top center.
What looks fine in the Mac preview can be 1.5 mm tall in your hand. This skill designs in millimeters.

![Sky and Run, Lalo on the Charm screen](docs/hero.png)

<sub>Sky (weather app) and Run, Lalo (pixel-art runner), both built with this skill, shown at the Charm's real
screen shape.</sub>

## What's inside

| File | What it does |
|---|---|
| `SKILL.md` | The procedure any agent follows: pick a template, build, check, deliver |
| `charm-spec.md` | Single source of truth: geometry, minimum sizes in mm, page setup, touch, audio, sensors. You can also paste it to Muse |
| `templates/app.html` | Paged app: swipe, page name and dots next to the camera, five themes |
| `templates/game.html` | Game: full-screen canvas, tap anywhere, fixed 60 Hz loop, pause with 3-2-1 (demo "Pulse") |
| `templates/probe.html` | Probe page to open once on the device and photograph: viewport, swipe, scale, touch, storage across visits, volume rocker |
| `scripts/check.py` | Checker: renders like the Charm page by page, flags clipped text, camera overlap, small targets, page scroll, missing `color-scheme`, external assets |
| `refs/prompt-pixo-run.md` | The brief that produced a working pixel-art runner on the device (translated from the original Spanish) |
| `examples/` | Two finished Spaces built with the skill: `sky` and `run-lalo` |

## Examples

| Example | What it is |
|---|---|
| [`examples/sky`](examples/sky/index.html) | Weather app in four pages: now, next hours with chance of rain, next days, and a city picker with °F or °C. Live data from [Open-Meteo](https://open-meteo.com) (free, no key), cached for offline use |
| [`examples/run-lalo`](examples/run-lalo/index.html) | Pixel-art auto-runner: tap to jump, hold to jump higher, coins and a best score |

Each one is a single `index.html`. Open it in a desktop browser to try it, or attach it in Muse's chat with the
message from `SKILL.md` (section 4) to make a Space.

## The checker

`scripts/check.py` renders a page at 480 x 480 the way the Charm shows it and draws what goes wrong: gray is
what the rounded corners clip, red is the camera, green is the safe box, and numbered boxes mark each issue.

![Checker contact sheet](docs/sheet-app.png)

## Install

### Claude Code

```
git clone https://github.com/richlira/muse-charm-skill ~/.claude/skills/muse-charm
```

Then ask Claude Code for "a game for my Muse Charm" or "an app for the Charm".

### Codex

```
git clone https://github.com/richlira/muse-charm-skill ~/.codex/skills/muse-charm
```

Codex loads skills from `$CODEX_HOME/skills`, which is `~/.codex/skills` by default.

### Muse

Give Muse the URL of this repo and ask it to install the skill as it is, without adapting it. The idea is
that Muse follows the same rules when it builds a Space on its own and creates the Space directly instead
of writing a message for itself. Not tested yet: see Status.

### Other agents

The skill is a folder with a `SKILL.md`: put it wherever your agent loads skills, or point the agent at
`SKILL.md`. Nothing in it depends on one agent.

### The checker

`scripts/check.py` needs Python with Playwright and Pillow. With [uv](https://docs.astral.sh/uv/), first run
only:

```
uv run --with playwright playwright install --with-deps chromium
```

Without uv: `pip install playwright pillow` and `playwright install chromium`. An agent that cannot run it
uses the manual list in section 9 of `charm-spec.md`, which follows the same thresholds.

## Making an app

1. Ask your agent for it: "a weather app for my Muse Charm" or "a game for the Charm where you jump over
   rocks". If you have not picked a theme, it asks for one or offers a one-page prototype first.
2. The agent builds a single `index.html` from a template (paged app or game) at the Charm's real size and
   checks it. With the checker you also get a contact sheet of every page and state; without it, the agent
   walks the manual list in section 9 of `charm-spec.md`.
3. If the agent is Muse, it creates the Space directly. Any other agent gives you the file and a short
   message: attach the file in Muse's chat, paste the message, and Muse creates the Space as it is.
4. Open the Space on the Charm. Live data, gameplay, the volume rocker and saving between visits are only
   confirmed there. If something looks wrong, send the agent a photo and it fixes what shows.

## Status

- The geometry comes from one community measurement on a real Charm (credited below) plus Meta's spec sheet.
- Pixo Run, built from `refs/prompt-pixo-run.md`, ran on the device. The templates pass the checker in
  Chromium but have not been photographed on a Charm yet.
- Both examples are Spaces. On 2026-12-12 they were attached in Muse's chat and, as Muse reported back, it
  published them byte-identical to the file, adding only its own target script (`charm-spec.md`, section 8).
- Written for any agent since 2026-12-13, but so far it has only run in Claude Code. Running it in Codex,
  installing it in Muse and the manual list in section 9 of `charm-spec.md` (for agents without the
  checker) are untested.
- Still missing: a photo on the device of Sky loading the weather and of Run, Lalo being played. Muse's own
  audit cannot confirm either (it blocks external requests and cannot tap a canvas).
- Still open: whether a horizontal swipe reaches the page, what the system draws at the top and bottom,
  whether `localStorage` survives closing and reopening a Space, and whether Web Audio follows the volume
  rocker. `probe.html` answers those.

## Credits

- Screen measurements, the camera teardrop shape used in `check.py`, and the sensor and audio notes come from
  [jdtimothy/muse-charm-apps-demo](https://github.com/jdtimothy/muse-charm-apps-demo) (MIT).
- Not affiliated with or endorsed by Meta. Muse and Muse Charm are Meta's.

## License

MIT
