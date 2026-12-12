# muse-charm: a Claude Code skill for Muse Charm apps

A [Claude Code](https://claude.com/claude-code) skill that builds HTML apps and games (Spaces) for the
Muse Charm, checks them against the real screen geometry, and writes the message you paste to Muse.

The Charm page sees a 480 x 480 px viewport with corners of radius 144 and the camera at the top center.
What looks fine in the Mac preview can be 1.5 mm tall in your hand. This skill designs in millimeters.

![Checker contact sheet](docs/sheet-app.png)

## What's inside

| File | What it does |
|---|---|
| `SKILL.md` | The procedure Claude follows: pick a template, build, verify, deliver |
| `charm-spec.md` | Single source of truth: geometry, minimum sizes in mm, page setup, touch, audio, sensors. You can also paste it to Muse |
| `templates/app.html` | Paged app: swipe, page name and dots next to the camera, five themes |
| `templates/game.html` | Game: full-screen canvas, tap anywhere, fixed 60 Hz loop, pause with 3-2-1 (demo "Pulse") |
| `templates/probe.html` | Probe page to open once on the device and photograph |
| `scripts/check.py` | Checker: renders like the Charm, flags clipped text, camera overlap, small targets, page scroll, missing `color-scheme`, external requests |
| `refs/prompt-pixo-run.md` | The brief that produced a working pixel-art runner on the device (translated from the original Spanish) |

## Install

```
git clone https://github.com/richlira/muse-charm-skill ~/.claude/skills/muse-charm
```

The checker needs [uv](https://docs.astral.sh/uv/). First run only:

```
uv run --with playwright playwright install chromium
```

Then ask Claude Code for "a game for my Muse Charm" or "an app for the Charm".

## Status

- The geometry comes from one community measurement on a real Charm (credited below) plus Meta's spec sheet.
- Pixo Run, built from `refs/prompt-pixo-run.md`, ran on the device. The templates pass the checker in Chromium
  but have not been photographed on a Charm yet.
- Still open: whether a horizontal swipe reaches the page, what the system draws at the top and bottom, and
  whether Muse accepts an attached or pasted HTML file. `probe.html` answers those.

## Credits

- Screen measurements, the camera teardrop shape used in `check.py`, and the sensor and audio notes come from
  [jdtimothy/muse-charm-apps-demo](https://github.com/jdtimothy/muse-charm-apps-demo) (MIT).
- Not affiliated with or endorsed by Meta. Muse and Muse Charm are Meta's.

## License

MIT
