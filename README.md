<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/logo-dark.svg">
    <img src="docs/logo.svg" alt="muse-charm logo: a small sun with two eyes rising from the sea inside the Charm screen" width="120">
  </picture>
</p>

<h1 align="center">muse-charm</h1>

<p align="center"><b>An agent skill for Claude Code, Codex and other coding agents</b><br>It builds apps and games for the Muse Charm</p>

<p align="center">
  <img src="https://img.shields.io/badge/license-MIT-7D35A6?labelColor=1B1035" alt="License: MIT">
  <img src="https://img.shields.io/badge/format-Agent_Skill-AD3B90?labelColor=1B1035" alt="Format: Agent Skill">
  <img src="https://img.shields.io/badge/tested_in-Claude_Code-D94F7A?labelColor=1B1035" alt="Tested in: Claude Code">
  <img src="https://img.shields.io/badge/also_loads_in-Codex_%C2%B7_Grok_Build_%C2%B7_Devin-EA6A6E?labelColor=1B1035" alt="Also loads in: Codex, Grok Build and Devin">
  <img src="https://img.shields.io/badge/screen-480_%C3%97_480-FB7F63?labelColor=1B1035" alt="Screen: 480 x 480">
</p>

An agent skill that builds HTML apps and games (Spaces) for the Muse Charm, checks them against the real
screen geometry, and gets them onto the device.

It is a plain `SKILL.md` folder in the open [Agent Skills](https://agentskills.io) format, so it is not tied to
one agent. [Claude Code](https://claude.com/claude-code), Codex, Grok Build and Devin all find it once it is
[installed](#install): the agent builds the app, runs the checker and writes the message you paste to Muse.
It is also written so that Muse can follow it and create the Space itself. So far the whole process has only
been run in Claude Code (see [Status](#status)).

The Charm page sees a 480 x 480 px viewport with corners of radius 144 and the camera at the top center.
What looks fine in the Mac preview can be 1.5 mm tall in your hand. This skill designs in millimeters.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/hero-dark.png">
  <img src="docs/hero-light.png" alt="Five examples on the Charm screen: Oasis, Arcs, Isle Hop, Comet and Fairway">
</picture>

<sub>Oasis, Arcs, Isle Hop, Comet and Fairway: five of the twelve examples, each painted by its own fixed scene
(`window.charm.state()`) and framed at the Charm's real screen shape. `docs/make_images.py` rebuilds every
image in this README from the examples.</sub>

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
| `examples/` | Twelve examples built with the skill: six games and six apps (see below) |
| `docs/make_images.py` | Rebuilds the README images (hero, gallery cards, checker example, social preview) from the examples |

## Examples

Each one is a single `index.html`. Open it in a desktop browser to try it, or attach it in Muse's chat with the
message from `SKILL.md` (section 4) to make a Space. The ten added on 2026-12-17 are original: names,
characters, art and sounds.

### Games

<table>
<tr>
<td align="center" valign="top" width="33%"><a href="examples/isle-hop/index.html"><img src="docs/cards/isle-hop.png" width="240" alt="Isle Hop on the Charm screen"></a><br><b>Isle Hop</b><br><sub>16-bit style platformer at sunset. Tap to jump, tap again in the air to jump twice; stomp crabs, dodge urchins</sub></td>
<td align="center" valign="top" width="33%"><a href="examples/comet/index.html"><img src="docs/cards/comet.png" width="240" alt="Comet on the Charm screen"></a><br><b>Comet</b><br><sub>One-tap arcade: switch orbit around an eclipse to dodge rocks and catch stardust</sub></td>
<td align="center" valign="top" width="33%"><a href="examples/oasis/index.html"><img src="docs/cards/oasis.png" width="240" alt="Oasis on the Charm screen"></a><br><b>Oasis</b><br><sub>Turn sandstone channels until the spring reaches every palm. Every level is solvable by construction</sub></td>
</tr>
<tr>
<td align="center" valign="top" width="33%"><a href="examples/fairway/index.html"><img src="docs/cards/fairway.png" width="240" alt="Fairway on the Charm screen"></a><br><b>Fairway</b><br><sub>One-touch mini golf in pixel art: six hand-made holes. Stop the aim, then the power</sub></td>
<td align="center" valign="top" width="33%"><a href="examples/lantern/index.html"><img src="docs/cards/lantern.png" width="240" alt="Lantern Moth on the Charm screen"></a><br><b>Lantern Moth</b><br><sub>Flap a glowing moth through a dark crystal cave, one gap at a time</sub></td>
<td align="center" valign="top" width="33%"><a href="examples/run-lalo/index.html"><img src="docs/cards/run-lalo.png" width="240" alt="Run, Lalo on the Charm screen"></a><br><b>Run, Lalo</b><br><sub>Pixel-art auto-runner: tap to jump, hold to jump higher, coins and a best score</sub></td>
</tr>
</table>

### Apps

<table>
<tr>
<td align="center" valign="top" width="33%"><a href="examples/sky/index.html"><img src="docs/cards/sky.png" width="240" alt="Sky on the Charm screen"></a><br><b>Sky</b><br><sub>Weather in four pages, live from <a href="https://open-meteo.com">Open-Meteo</a> (free, no key) and cached for offline use</sub></td>
<td align="center" valign="top" width="33%"><a href="examples/luna/index.html"><img src="docs/cards/luna.png" width="240" alt="Luna on the Charm screen"></a><br><b>Luna</b><br><sub>Tonight's Moon, the whole cycle and the next four phases, computed on the device</sub></td>
<td align="center" valign="top" width="33%"><a href="examples/arcs/index.html"><img src="docs/cards/arcs.png" width="240" alt="Arcs on the Charm screen"></a><br><b>Arcs</b><br><sub>Four watch faces: rings, bold digits, an analog dial and the time in words</sub></td>
</tr>
<tr>
<td align="center" valign="top" width="33%"><a href="examples/exhale/index.html"><img src="docs/cards/exhale.png" width="240" alt="Exhale on the Charm screen"></a><br><b>Exhale</b><br><sub>Guided breathing in four paces, with a vibration at every change so it works eyes closed</sub></td>
<td align="center" valign="top" width="33%"><a href="examples/sprout/index.html"><img src="docs/cards/sprout.png" width="240" alt="Sprout on the Charm screen"></a><br><b>Sprout</b><br><sub>Focus timer: a plant grows while you work and blooms at the end, then joins the garden</sub></td>
<td align="center" valign="top" width="33%"><a href="examples/tempo/index.html"><img src="docs/cards/tempo.png" width="240" alt="Tempo on the Charm screen"></a><br><b>Tempo</b><br><sub>Metronome with tap tempo, four meters and an optional beat on your wrist</sub></td>
</tr>
</table>

How they were tested, in Chromium only: the ten new examples pass `scripts/check.py` with 0 errors and 0
warnings in every page and state; Sky and Run, Lalo pass with 0 errors (Sky keeps one warning on purpose, its
18 px data credit). The five new games carry a `window.charm.test()` that plays them with the game's own rules:
a bot ran Isle Hop to 800 m on 100 of 100 seeds, Comet to 200 points on 40 of 40 and Lantern Moth through 80 gaps
on 40 of 40; Oasis solved levels 1 to 60 by taps alone; and a search over aim and power found par or better on
all six Fairway holes. Arcs, Exhale, Sprout and Tempo were driven with swipes and taps from a mouse, and Luna
with swipes. None of the ten new ones has been on a Charm yet (see Status).

## The checker

`scripts/check.py` renders a page at 480 x 480 the way the Charm shows it and draws what goes wrong: gray is
what the rounded corners clip, red is the camera, green is the safe box, and numbered boxes mark each issue.

![Checker catching the Bold face of Arcs inside the camera zone](docs/checker.png)

<sub>A real catch while building Arcs, reproduced by `docs/make_images.py`: the Bold face's hour, at 168 px,
reached into the camera zone (box 1 at the top). The fix was 156 px and 12 px lower. Blue lines mark the band where full-width content is safe.</sub>

## Install

### Claude Code

```
git clone https://github.com/richlira/muse-charm-skill ~/.claude/skills/muse-charm
```

Then ask Claude Code for "a game for my Muse Charm" or "an app for the Charm".

### Codex, Grok Build and Devin

```
git clone https://github.com/richlira/muse-charm-skill ~/.agents/skills/muse-charm
```

The three read `~/.agents/skills`, so one copy is enough. Codex and Devin also find it inside a project, in
`.agents/skills/muse-charm`. If you cloned it into `~/.codex/skills`, the folder this README gave before, Codex
still finds it there.

### Muse

Give Muse the URL of this repo and ask it to install the skill as it is, without adapting it. The idea is
that Muse follows the same rules when it builds a Space on its own and creates the Space directly instead
of writing a message for itself. Not tested yet: see Status.

### Other agents

The skill is a folder with a `SKILL.md`: put it wherever your agent loads skills, or point the agent at
`SKILL.md`. Nothing in it depends on one agent. [OpenCode](https://opencode.ai/docs/skills/), for example, documents
both `~/.agents/skills` and `~/.claude/skills`; not checked here.

### The checker

`scripts/check.py` needs Python with Playwright and Pillow. With [uv](https://docs.astral.sh/uv/), first run
only:

```
uv run --with playwright playwright install chromium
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
- Sky and Run, Lalo are Spaces. On 2026-12-12 they were attached in Muse's chat and, as Muse reported back,
  it published them byte-identical to the file, adding only its own target script (`charm-spec.md`, section 8).
- The ten examples added on 2026-12-17 (Isle Hop, Comet, Oasis, Fairway, Lantern Moth, Luna, Arcs, Exhale,
  Sprout and Tempo) have not been attached to Muse nor opened on a Charm. They pass the checker and the
  scripted tests above in Chromium only. Whether their saved settings and best scores survive closing the
  Space is as open as for any Space (see below).
- Written for any agent since 2026-12-13, but so far it has only run in Claude Code. On 2026-12-23, Codex CLI
  0.180.0, Grok Build 2.0.25 and Devin CLI 3000.18.2 listed it from `~/.agents/skills` in a clean home folder;
  building an app with them is untested. So are installing it in Muse and the manual list in section 9 of
  `charm-spec.md` (for agents without the checker).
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
