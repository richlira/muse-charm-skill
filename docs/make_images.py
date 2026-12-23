#!/usr/bin/env python3
"""Makes the README images from the examples themselves: hero (dark and light), one card per example, the
checker example and the social preview. Every screen is a real 480 x 480 capture of the example, painted by its own window.charm.state()
or window.charm.go(); nothing is mocked up by hand. The frame is a neutral bezel with the camera notch from
scripts/check.py, not a render of Meta's hardware.

From the repo root, with uv:
  uv run --with playwright --with pillow python docs/make_images.py            # everything
  uv run --with playwright --with pillow python docs/make_images.py hero cards  # only some outputs

Outputs: docs/hero-dark.png, docs/hero-light.png, docs/cards/<slug>.png, docs/checker.png and
docs/social-preview.png (upload that one by hand in the repo settings, under Social preview).
"""
import glob
import pathlib
import shutil
import subprocess
import sys
import tempfile

from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"

# slug, name, kind, view used for the card and the hero ("state:<name>" or "page:<i>"), tint for the card
EXAMPLES = [
    ("isle-hop", "Isle Hop", "game", "state:hero", "#ff7a59"),
    ("comet", "Comet", "game", "state:hero", "#7c5cff"),
    ("oasis", "Oasis", "game", "state:hero", "#2ec4b6"),
    ("fairway", "Fairway", "game", "state:hero", "#5cc94f"),
    ("lantern", "Lantern Moth", "game", "state:hero", "#ffb347"),
    ("arcs", "Arcs", "app", "state:hero", "#ff5a7a"),
    ("exhale", "Exhale", "app", "state:hero", "#3fd0c9"),
    ("sprout", "Sprout", "app", "state:hero", "#7ad66b"),
    ("tempo", "Tempo", "app", "state:hero", "#ffb020"),
    ("luna", "Luna", "app", "state:crescent", "#ffd27a"),
    ("sky", "Sky", "app", "state:now", "#ffb84d"),
    ("run-lalo", "Run, Lalo", "game", "state:playing", "#5fb8ff"),
]
# The hero: five screens, the middle one largest. (slug, view)
HERO = [("oasis", "state:hero"), ("arcs", "state:hero"), ("isle-hop", "state:hero"),
        ("comet", "state:hero"), ("fairway", "state:hero")]
SOCIAL = [("oasis", "state:hero"), ("isle-hop", "state:hero"), ("arcs", "state:hero")]

TEARDROP = "M165 0 C198 0 194.7 58 240 58 C285.3 58 282 0 315 0 Z"   # camera notch, as in scripts/check.py
FONT = "'Ubuntu Sans', 'Inter', system-ui, sans-serif"


def headless_shell():
    paths = sorted(glob.glob(str(pathlib.Path.home() / ".cache/ms-playwright/chromium_headless_shell-*/*/headless_shell")))
    return paths[-1] if paths else None


def capture(browser, slug, view, out):
    """One 480 x 480 screen at 2x, painted by the example's own state() or go()."""
    html = ROOT / "examples" / slug / "index.html"
    if not html.exists():
        return None
    ctx = browser.new_context(viewport={"width": 480, "height": 480}, device_scale_factor=2,
                              is_mobile=True, has_touch=True, color_scheme="dark")
    pg = ctx.new_page()
    pg.route("**/*", lambda r: r.abort() if r.request.url.startswith("http") else r.continue_())  # offline
    pg.goto(html.as_uri())
    pg.wait_for_timeout(700)
    kind, _, arg = view.partition(":")
    if kind == "state":
        pg.evaluate("s => window.charm && window.charm.state && window.charm.state(s)", arg)
    elif kind == "page":
        pg.evaluate("i => window.charm.go(i)", int(arg))
    pg.wait_for_timeout(700)
    path = out / f"{slug}-{kind}-{arg}.png"
    pg.screenshot(path=str(path))
    ctx.close()
    return path


def device(src, size, style=""):
    bezel = round(size * 0.065)
    r = size * 0.3
    return (f'<div class="dev" style="width:{size + 2 * bezel}px;height:{size + 2 * bezel}px;border-radius:{r + bezel}px;{style}">'
            f'<div class="scr" style="left:{bezel}px;top:{bezel}px;width:{size}px;height:{size}px;border-radius:{r}px">'
            f'<img src="{src.as_uri()}"><svg viewBox="0 0 480 480"><path d="{TEARDROP}" fill="#000"/></svg></div></div>')


BASE_CSS = f"""
html,body{{margin:0;background:transparent}}
*{{box-sizing:border-box}}
.dev{{position:absolute;background:linear-gradient(150deg,#55555c 0%,#202024 30%,#0d0d0f 62%,#2c2c31 100%);
  box-shadow:inset 0 1.5px 0 rgba(255,255,255,.28),inset 0 0 0 1px rgba(255,255,255,.07),var(--drop)}}
.scr{{position:absolute;overflow:hidden;background:#000}}
.scr img{{width:100%;height:100%;display:block}}
.scr svg{{position:absolute;left:0;top:0;width:100%;height:100%}}
"""


def hero_html(shots, theme):
    dark = theme == "dark"
    bg = ("radial-gradient(34% 52% at 50% 74%,rgba(251,127,99,.34),rgba(251,127,99,0) 74%),"
          "radial-gradient(60% 88% at 50% 62%,rgba(125,53,166,.42),rgba(125,53,166,0) 74%),"
          "radial-gradient(35% 45% at 12% 10%,rgba(255,255,255,.06),transparent 70%),linear-gradient(180deg,#15111d,#0a080f)"
          if dark else
          "radial-gradient(38% 56% at 50% 72%,rgba(251,127,99,.30),rgba(251,127,99,0) 74%),"
          "radial-gradient(62% 90% at 50% 60%,rgba(160,53,134,.16),rgba(160,53,134,0) 74%),linear-gradient(180deg,#fdfaf8,#f1e9ea)")
    dots = "rgba(255,255,255,.09)" if dark else "rgba(0,0,0,.08)"
    drop = ("0 26px 50px rgba(0,0,0,.6),0 8px 16px rgba(0,0,0,.45)" if dark else
            "0 26px 46px rgba(40,30,20,.28),0 8px 14px rgba(40,30,20,.18)")
    # Neighbors overlap by about one bezel, so no screen covers another screen's content.
    sizes = [122, 152, 202, 152, 122]
    xs = [112, 254, 440, 626, 768]
    ys = [194, 188, 180, 188, 194]
    devs = ""
    for i, (s, x, y) in enumerate(zip(sizes, xs, ys)):
        b = round(s * 0.065)
        tilt = {0: "rotateY(16deg)", 1: "rotateY(8deg)", 3: "rotateY(-8deg)", 4: "rotateY(-16deg)"}.get(i, "")
        z = [1, 2, 3, 2, 1][i]
        devs += device(shots[i], s, f"left:{x - s / 2 - b}px;top:{y - s / 2 - b}px;z-index:{z};transform:perspective(900px) {tilt}")
        devs += (f'<div class="floor" style="left:{x - s * 0.55}px;top:{y + s / 2 + b + 6}px;width:{s * 1.1}px"></div>')
    return f"""<html><head><style>{BASE_CSS}
.wrap{{position:relative;width:880px;height:360px;overflow:hidden;background:{bg};--drop:{drop}}}
.wrap::before{{content:"";position:absolute;inset:0;background-image:radial-gradient({dots} 1px,transparent 1.3px);background-size:14px 14px;
  -webkit-mask-image:radial-gradient(75% 85% at 50% 50%,#000,transparent);mask-image:radial-gradient(75% 85% at 50% 50%,#000,transparent)}}
.floor{{position:absolute;height:14px;border-radius:50%;background:radial-gradient(closest-side,rgba(0,0,0,{.55 if dark else .18}),transparent)}}
</style></head><body><div class="wrap">{devs}</div></body></html>"""


def card_html(shot, tint):
    return f"""<html><head><style>{BASE_CSS}
.card{{position:relative;width:360px;height:360px;border-radius:34px;overflow:hidden;
  background:radial-gradient(70% 70% at 50% 42%,{tint}55,transparent 72%),linear-gradient(160deg,#1d1d21,#0a0a0c);
  --drop:0 18px 34px rgba(0,0,0,.55),0 6px 12px rgba(0,0,0,.4)}}
.card::after{{content:"";position:absolute;inset:0;border-radius:34px;box-shadow:inset 0 0 0 1px rgba(255,255,255,.08)}}
</style></head><body><div class="card">{device(shot, 250, "left:38.75px;top:38.75px")}</div></body></html>"""


def social_html(shots, logo_svg):
    devs = ""
    for i, (s, x, y, tilt) in enumerate([(190, 760, 330, "rotateY(14deg)"), (250, 945, 320, ""), (190, 1130, 330, "rotateY(-14deg)")]):
        b = round(s * 0.065)
        devs += device(shots[i], s, f"left:{x - s / 2 - b}px;top:{y - s / 2 - b}px;z-index:{2 if i == 1 else 1};transform:perspective(900px) {tilt}")
    return f"""<html><head><style>{BASE_CSS}
.wrap{{position:relative;width:1280px;height:640px;overflow:hidden;font-family:{FONT};
  background:radial-gradient(30% 48% at 74% 66%,rgba(251,127,99,.34),rgba(251,127,99,0) 74%),radial-gradient(52% 84% at 74% 56%,rgba(125,53,166,.46),rgba(125,53,166,0) 74%),linear-gradient(180deg,#15111d,#0a080f);
  --drop:0 26px 50px rgba(0,0,0,.6),0 8px 16px rgba(0,0,0,.45)}}
.logo{{position:absolute;left:88px;top:112px;width:164px;height:164px}}
.logo svg{{width:100%;height:100%;display:block}}
h1{{position:absolute;left:100px;top:286px;margin:0;font-size:84px;font-weight:700;color:#f5f4ee;letter-spacing:-1px}}
p{{position:absolute;left:104px;top:400px;width:520px;margin:0;font-size:30px;line-height:40px;color:#c9c6bd}}
</style></head><body><div class="wrap"><div class="logo">{logo_svg}</div><h1>muse-charm</h1>
<p>Apps and games for the Muse Charm, built and checked by your agent</p>{devs}</div></body></html>"""


def render(browser, html, size, out, scale=2, transparent=False):
    tmp = pathlib.Path(tempfile.mkdtemp()) / "page.html"
    tmp.write_text(html)
    ctx = browser.new_context(viewport={"width": size[0], "height": size[1]}, device_scale_factor=scale)
    pg = ctx.new_page()
    pg.goto(tmp.as_uri())
    pg.wait_for_timeout(400)
    pg.screenshot(path=str(out), omit_background=transparent)
    ctx.close()


def checker_image():
    """A real catch: Arcs with the bug the checker found while it was built (the Bold face's hour, 168 px tall,
    reached into the camera zone). Runs scripts/check.py on a copy and keeps the row of that page."""
    from PIL import Image
    tmp = pathlib.Path(tempfile.mkdtemp())
    src = (ROOT / "examples/arcs/index.html").read_text()
    fixed = ".big{position:absolute;left:48px;width:384px;text-align:center;font:800 156px/140px var(--font);letter-spacing:-7px}\n#b-h{top:92px;"
    if fixed not in src:
        print("checker skipped: the Arcs Bold face changed, update checker_image()")
        return
    (tmp / "index.html").write_text(src.replace(fixed, ".big{position:absolute;left:48px;width:384px;text-align:center;font:800 168px/150px var(--font);letter-spacing:-8px}\n#b-h{top:80px;"))
    subprocess.run([sys.executable, str(ROOT / "scripts/check.py"), str(tmp / "index.html"), "--out", str(tmp / "_check"),
                    "--states", "bold"], check=False, capture_output=True)
    sheet = Image.open(tmp / "_check/sheet.png")
    rows = sheet.height // 5                      # Rings, Bold, Dial, Words, then the fixed 10:09 scene of Bold
    sheet.crop((0, rows * 4, sheet.width, rows * 5)).save(DOCS / "checker.png")
    shutil.rmtree(tmp, ignore_errors=True)
    print("checker example")


def main():
    want = set(sys.argv[1:]) or {"hero", "cards", "social", "checker"}
    raw = pathlib.Path(tempfile.mkdtemp())
    exe = headless_shell()
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=exe) if exe else p.chromium.launch()
        cache = {}

        def shot(slug, view):
            if (slug, view) not in cache:
                cache[slug, view] = capture(browser, slug, view, raw)
            return cache[slug, view]

        if "cards" in want:
            (DOCS / "cards").mkdir(exist_ok=True)
            for slug, name, kind, view, tint in EXAMPLES:
                s = shot(slug, view)
                if s:
                    render(browser, card_html(s, tint), (360, 360), DOCS / "cards" / f"{slug}.png", transparent=True)
                    print("card", slug)
        if "hero" in want:
            shots = [shot(s, v) for s, v in HERO]
            if all(shots):
                for theme in ("dark", "light"):
                    render(browser, hero_html(shots, theme), (880, 360), DOCS / f"hero-{theme}.png")
                    print("hero", theme)
            else:
                print("hero skipped: missing", [s for (s, v), x in zip(HERO, shots) if not x])
        if "social" in want:
            shots = [shot(s, v) for s, v in SOCIAL]
            logo = (DOCS / "logo-dark.svg").read_text()
            if all(shots):
                render(browser, social_html(shots, logo), (1280, 640), DOCS / "social-preview.png", scale=1)
                print("social preview")
        browser.close()
    if "checker" in want:
        checker_image()


if __name__ == "__main__":
    main()
