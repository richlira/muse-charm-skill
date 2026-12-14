#!/usr/bin/env python3
"""Checker for Muse Charm apps and games (480 x 480 CSS px).

Usage, from the skill's folder:
  uv run --with playwright --with pillow python scripts/check.py PATH/index.html [--out DIR] [--states a,b]
  (without uv: pip install playwright pillow, then python scripts/check.py ...)

Renders the page like the Charm does (480 x 480, touch, dark mode), walks through its pages if it exposes
window.charm = {pages, go(i)} (judging only what is on screen in each one) and checks:
  - geometry: text and controls clipped by the corners (radius 144), inside the camera zone
    (x 176-304, y 0-64) or outside the safe box (x/y 48-432)
  - sizes: text (16 px minimum, 22 px for what matters) and touch (48 px floor, 64 comfortable)
  - page scroll, meta viewport, declared color-scheme, JS errors
  - external assets (fonts, images, scripts, styles); data requests (fetch, XHR) are only noted
  - fit(): that the stage scales and centers in another window
  - large white areas
Leaves screenshots (as seen on the device and with guides), a contact sheet and report.json.
Limits: it cannot see what is drawn inside a <canvas> (that is what the screenshot is for), and Chromium
does not reproduce the auto-darkening of the Charm WebView or the first-touch sensor lock.
Exits with code 1 if there are errors.
"""
import argparse
import glob
import json
import pathlib
import sys

from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright

W = 480
DPR = 2
DATA = {"fetch", "xhr", "eventsource", "websocket"}  # runtime data: allowed if the app works without it
UA = ("Mozilla/5.0 (Linux; Android 16; Muse Charm) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/152.0.0.0 Mobile Safari/537.36")
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

LINT_JS = r"""
(idx) => {
  const R = 144, M = 6, out = [];
  const st = document.querySelector('#stage');
  const sc = st ? (st.getBoundingClientRect().width / 480 || 1) : 1;
  const vis = el => el.checkVisibility ? el.checkVisibility({opacityProperty: true, visibilityProperty: true}) : true;
  const inSquircle = (x, y) => {
    if (x < M || x > 480 - M || y < M || y > 480 - M) return false;
    const cx = Math.min(Math.max(x, R), 480 - R), cy = Math.min(Math.max(y, R), 480 - R);
    return Math.hypot(x - cx, y - cy) <= R - M + 0.01;
  };
  const inside = (r, br) => {
    const k = br * (1 - Math.SQRT1_2);
    return [[r.left + k, r.top + k], [r.right - k, r.top + k], [r.left + k, r.bottom - k], [r.right - k, r.bottom - k]]
      .every(([x, y]) => inSquircle(x, y));
  };
  const camera = r => r.left < 304 && r.right > 176 && r.top < 64 && r.bottom > 0;
  const outsideBox = r => r.left < 47.5 || r.right > 432.5 || r.top < 47.5 || r.bottom > 432.5;
  const empty = r => r.right - r.left < 1 || r.bottom - r.top < 1 || r.right <= 0 || r.left >= 480 || r.bottom <= 0 || r.top >= 480;
  const clip = (el, r) => {
    let a = el.parentElement, q = {left: r.left, top: r.top, right: r.right, bottom: r.bottom};
    while (a && a !== document.documentElement) {
      const cs = getComputedStyle(a);
      if (/(auto|scroll|hidden|clip)/.test(cs.overflowX + ' ' + cs.overflowY)) {
        const b = a.getBoundingClientRect();
        q = {left: Math.max(q.left, b.left), top: Math.max(q.top, b.top), right: Math.min(q.right, b.right), bottom: Math.min(q.bottom, b.bottom)};
      }
      a = a.parentElement;
    }
    return q;
  };
  const desc = el => el.tagName.toLowerCase() + (el.id ? '#' + el.id : (el.classList.length ? '.' + [...el.classList].slice(0, 2).join('.') : ''));
  const box = r => [r.left, r.top, r.right, r.bottom].map(v => Math.round(v));
  const mm = px => (px * 0.075).toFixed(2);
  const geo = (r, br, item, what, chrome) => {
    const e1 = !inside(r, br), e2 = camera(r);
    if (e1) out.push({level: 'error', rule: 'corner', msg: `${what} clipped by the corner curve or the edge`, ...item});
    if (e2) out.push({level: 'error', rule: 'camera', msg: `${what} inside the camera zone (x 176-304, y 0-64)`, ...item});
    if (!e1 && !e2 && outsideBox(r) && !chrome) out.push({level: 'warning', rule: 'box', msg: `${what} outside the safe box: only valid as chrome (title, dots, status); mark it with data-chrome`, ...item});
  };

  const tw = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  let n;
  while ((n = tw.nextNode())) {
    const t = n.textContent.trim();
    const el = n.parentElement;
    if (!t || !el || ['SCRIPT', 'STYLE', 'NOSCRIPT', 'TITLE'].includes(el.tagName) || !vis(el)) continue;
    const rg = document.createRange(); rg.selectNodeContents(n);
    const r = clip(el, rg.getBoundingClientRect());
    if (empty(r)) continue;
    const fs = Math.round(parseFloat(getComputedStyle(el).fontSize) * sc * 10) / 10;
    const item = {el: desc(el), text: t.slice(0, 40), box: box(r), fs};
    if (fs < 16) out.push({level: 'error', rule: 'text', msg: `${fs} px text (${mm(fs)} mm): minimum 16 px; what matters, 22`, ...item});
    else if (fs < 22) out.push({level: 'warning', rule: 'text', msg: `${fs} px text (${mm(fs)} mm): only for non-essential labels`, ...item});
    geo(r, 0, item, 'text', !!el.closest('[data-chrome]'));
  }

  const sel = 'button, a[href], input, select, textarea, [role="button"], [role="switch"], [tabindex], [data-tap], [onclick]';
  document.querySelectorAll(sel).forEach(el => {
    if (!vis(el)) return;
    const r0 = el.getBoundingClientRect(), r = clip(el, r0);
    if (empty(r)) return;
    const w = Math.round((r0.right - r0.left) / sc), h = Math.round((r0.bottom - r0.top) / sc), m = Math.min(w, h);
    const item = {el: desc(el), text: (el.innerText || el.getAttribute('aria-label') || '').trim().slice(0, 30), box: box(r)};
    if (m < 48) out.push({level: 'error', rule: 'touch', msg: `${w} x ${h} px touch target (${mm(m)} mm): the floor is 48 px`, ...item});
    else if (m < 64) out.push({level: 'warning', rule: 'touch', msg: `${w} x ${h} px touch target: comfortable is 64 (4.8 mm); the main action, 96`, ...item});
    const br = Math.min(parseFloat(getComputedStyle(el).borderTopLeftRadius) || 0, (r.right - r.left) / 2, (r.bottom - r.top) / 2);
    geo(r, br, item, 'control', !!el.closest('[data-chrome]'));
  });

  const canvases = [...document.querySelectorAll('canvas')].filter(c => vis(c) && !empty(c.getBoundingClientRect()))
    .map(c => `${desc(c)} ${c.width}x${c.height}`);
  const se = document.scrollingElement || document.documentElement;
  return {issues: out, canvases, scroll: se.scrollHeight > innerHeight + 1 || se.scrollWidth > innerWidth + 1,
          name: (document.querySelectorAll('[data-name]')[idx] || {}).dataset?.name || ''};
}
"""

GLOBAL_JS = r"""
() => {
  const lum = c => { const m = c.match(/[\d.]+/g); if (!m) return null; const [r, g, b, a] = m.map(Number);
    if (a === 0) return null; const f = v => { v /= 255; return v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; };
    return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b); };
  const background = [document.querySelector('#stage'), document.body, document.documentElement]
    .map(e => e && lum(getComputedStyle(e).backgroundColor)).find(v => v != null);
  return {
    viewport: document.querySelector('meta[name="viewport"]')?.content || '',
    csMeta: document.querySelector('meta[name="color-scheme"]')?.content || '',
    csRoot: getComputedStyle(document.documentElement).colorScheme,
    background: background == null ? null : Math.round(background * 1000) / 1000,
    pages: (window.charm && Number(window.charm.pages)) || 1,
    stage: !!document.querySelector('#stage'),
  };
}
"""


def headless_shell():
    paths = sorted(glob.glob(str(pathlib.Path.home() / ".cache/ms-playwright/chromium_headless_shell-*/*/headless_shell")))
    return paths[-1] if paths else None


def font(size):
    try:
        return ImageFont.truetype(FONT, size)
    except OSError:
        return ImageFont.load_default()


def bezier(p0, p1, p2, p3, n=24):
    return [tuple((1 - t) ** 3 * a + 3 * (1 - t) ** 2 * t * b + 3 * (1 - t) * t ** 2 * c + t ** 3 * d
                  for a, b, c, d in zip(p0, p1, p2, p3)) for t in (i / n for i in range(n + 1))]


# Camera teardrop (measured by the community for a 10 px frame; here from y = 0, approximate).
TEARDROP = [(165, 0)] + bezier((165, 0), (198, 0), (194.7, 58), (240, 58)) + bezier((240, 58), (285.3, 58), (282, 0), (315, 0))


def mask(k):
    m = Image.new("L", (W * k, W * k), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, W * k - 1, W * k - 1], radius=144 * k, fill=255)
    return m


def device_view(img):
    k = img.width // W
    backdrop = Image.new("RGB", img.size, (40, 40, 40))  # gray = what the hardware clips
    out = Image.composite(img.convert("RGB"), backdrop, mask(k))
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(layer).polygon([(x * k, y * k) for x, y in TEARDROP], fill=(0, 0, 0, 210))
    return Image.alpha_composite(out.convert("RGBA"), layer).convert("RGB")


def guides_view(img, issues):
    k = img.width // W
    base = img.convert("RGBA")
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    outside = Image.new("L", img.size, 170)
    outside.paste(0, mask=mask(k))
    layer.paste((110, 110, 110, 255), mask=outside)
    d = ImageDraw.Draw(layer)
    d.rounded_rectangle([0, 0, W * k - 1, W * k - 1], radius=144 * k, outline=(255, 255, 255, 200), width=k)
    d.polygon([(x * k, y * k) for x, y in TEARDROP], fill=(255, 60, 60, 90), outline=(255, 80, 80, 255))
    d.rectangle([176 * k, 0, 304 * k, 64 * k], outline=(255, 80, 80, 255), width=k)
    d.rectangle([48 * k, 48 * k, 432 * k, 432 * k], outline=(80, 255, 80, 255), width=k)
    for y in (144, 336):
        d.line([0, y * k, W * k, y * k], fill=(80, 160, 255, 200), width=k)
    f = font(11 * k)
    for i, p in enumerate(issues, 1):
        x0, y0, x1, y1 = [v * k for v in p["box"]]
        color = (255, 60, 60, 255) if p["level"] == "error" else (255, 190, 40, 255)
        d.rectangle([x0, y0, x1, y1], outline=color, width=k)
        d.text((x0 + 2 * k, max(0, y0 - 13 * k)), str(i), fill=color, font=f)
    return Image.alpha_composite(base, layer).convert("RGB")


def white_share(img):
    small = img.convert("RGB").resize((W, W))
    m = mask(1)
    total = white = 0
    pixels = (lambda im: im.get_flattened_data() if hasattr(im, 'get_flattened_data') else im.getdata())
    for (r, g, b), v in zip(pixels(small), pixels(m)):
        if v:
            total += 1
            white += min(r, g, b) > 235
    return white / max(1, total)


def main():
    ap = argparse.ArgumentParser(description="Muse Charm app checker")
    ap.add_argument("html")
    ap.add_argument("--out", help="screenshot folder (default: _check next to the HTML)")
    ap.add_argument("--states", default="", help="extra states to capture with window.charm.state(x), comma separated (e.g. playing,over)")
    a = ap.parse_args()
    html = pathlib.Path(a.html).expanduser().resolve()
    if not html.is_file():
        sys.exit(f"Not found: {html}")
    out_dir = pathlib.Path(a.out).expanduser().resolve() if a.out else html.parent / "_check"
    out_dir.mkdir(parents=True, exist_ok=True)
    exe = headless_shell()

    requests, js_errors, missing, pages_out = [], [], [], []
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=exe) if exe else p.chromium.launch()
        ctx = browser.new_context(viewport={"width": W, "height": W}, device_scale_factor=DPR, is_mobile=True,
                                  has_touch=True, color_scheme="dark", user_agent=UA)
        pg = ctx.new_page()
        pg.on("request", lambda r: requests.append({"url": r.url, "type": r.resource_type}) if not r.url.startswith(("file:", "data:", "blob:", "about:")) else None)
        pg.on("requestfailed", lambda r: missing.append(r.url) if r.url.startswith("file:") else None)
        pg.on("pageerror", lambda e: js_errors.append(str(e)))
        # "Failed to load resource" is a network failure, already reported by the network and data lines.
        pg.on("console", lambda m: js_errors.append(m.text) if m.type == "error" and not m.text.startswith("Failed to load resource") else None)
        pg.goto(html.as_uri())
        pg.wait_for_timeout(800)
        g = pg.evaluate(GLOBAL_JS)
        views = [("page", i) for i in range(max(1, min(g["pages"], 12)))]
        views += [("state", s.strip()) for s in a.states.split(",") if s.strip()]
        for i, (kind, which) in enumerate(views):
            if kind == "page" and g["pages"] > 1:
                pg.evaluate(f"window.charm.go({which})")
                pg.wait_for_timeout(400)
            if kind == "state":
                pg.evaluate("s => window.charm && window.charm.state && window.charm.state(s)", which)
                pg.wait_for_timeout(600)
            res = pg.evaluate(LINT_JS, which if kind == "page" else 0)
            if kind == "state":
                res["name"] = f"state {which}"
            raw = out_dir / f"p{i + 1}-raw.png"
            pg.screenshot(path=str(raw))
            img = Image.open(raw)
            device_view(img).save(out_dir / f"p{i + 1}-device.png")
            guides_view(img, res["issues"]).save(out_dir / f"p{i + 1}-guides.png")
            res.update(page=i + 1, white=round(white_share(img), 3))
            pages_out.append(res)
            raw.unlink()

        # fit(): another window, the stage must end up centered and scaled to the short side.
        pg.set_viewport_size({"width": 900, "height": 600})
        pg.wait_for_timeout(300)
        fit = pg.evaluate("""() => { const s = document.querySelector('#stage'); if (!s) return null;
          const r = s.getBoundingClientRect(); return [r.left, r.top, r.width, r.height].map(v => Math.round(v)); }""")
        pg.screenshot(path=str(out_dir / "fit-900x600.png"))
        browser.close()

    # ---------- Report ----------
    global_issues = []
    vp = g["viewport"].replace(" ", "")
    if "width=device-width" not in vp:
        global_issues.append(("error", "viewport", "missing <meta name=viewport content=\"width=device-width, initial-scale=1, user-scalable=no\">"))
    elif "user-scalable=no" not in vp:
        global_issues.append(("warning", "viewport", "no user-scalable=no: a double tap can zoom"))
    cs = (g["csMeta"] or "") + " " + (g["csRoot"] if g["csRoot"] != "normal" else "")
    if not cs.strip():
        global_issues.append(("error", "color", "no color-scheme: the Charm (locked to dark) recolors the page. Declare 'dark only' or 'light only'"))
    elif g["background"] is not None:
        light = g["background"] > 0.5
        if light and "light" not in cs:
            global_issues.append(("warning", "color", f"light background (luminance {g['background']}) with color-scheme '{cs.strip()}': use 'light only'"))
        if not light and g["background"] < 0.2 and "dark" not in cs:
            global_issues.append(("warning", "color", f"dark background with color-scheme '{cs.strip()}': use 'dark only'"))
    assets = sorted({r["url"] for r in requests if r["type"] not in DATA})
    data = sorted({r["url"] for r in requests if r["type"] in DATA})
    if assets:
        global_issues.append(("warning", "network", f"{len(assets)} external assets (fonts, images, scripts and styles go inside the file): " + ", ".join(assets[:5])))
    if data:
        global_issues.append(("note", "data", f"{len(data)} data requests: fine if the app works without them (cached answer, its own error state). Muse's audit blocks them: " + ", ".join(data[:5])))
    if missing:
        global_issues.append(("error", "file", f"{len(missing)} local files not found (everything goes inside the one HTML file): " + ", ".join(sorted(set(missing))[:5])))
    if js_errors:
        global_issues.append(("error", "js", "JS errors: " + " | ".join(js_errors[:3])))
    if not g["stage"]:
        global_issues.append(("warning", "stage", "no 480 x 480 #stage with fit(): it will not scale the same on the phone or the Mac"))
    elif fit:
        expected = [150, 0, 600, 600]
        if any(abs(a - b) > 2 for a, b in zip(fit, expected)):
            global_issues.append(("warning", "fit", f"at 900 x 600 the stage ended up at {fit}, expected {expected} (centered and scaled to the short side)"))

    n_err = sum(1 for n, *_ in global_issues if n == "error")
    n_warn = sum(1 for n, *_ in global_issues if n == "warning")
    print(f"Muse Charm checker: {html}")
    print(f"Pages: {len(pages_out)}  ·  screenshots in {out_dir}")
    for n, rule, msg in global_issues:
        print(f"  [{n}] {rule}: {msg}")
    for pg_res in pages_out:
        issues = pg_res["issues"]
        if pg_res["scroll"]:
            issues.append({"level": "error", "rule": "scroll", "msg": "the page scrolls: everything fits in 480 x 480 or goes in an inner scroll", "el": "document", "text": "", "box": [0, 0, 480, 480]})
        if pg_res["white"] > 0.30:
            issues.append({"level": "warning", "rule": "white", "msg": f"{round(pg_res['white'] * 100)} % of the screen is almost white: on OLED it glares and drains the battery", "el": "screen", "text": "", "box": [0, 0, 480, 480]})
        e = sum(1 for x in issues if x["level"] == "error")
        w = sum(1 for x in issues if x["level"] == "warning")
        n_err += e
        n_warn += w
        head = f"[p{pg_res['page']}{' ' + pg_res['name'] if pg_res['name'] else ''}]"
        print(f"{head} {e} errors, {w} warnings" + (f"  ·  canvas: {', '.join(pg_res['canvases'])} (check the screenshot: the checker cannot see inside)" if pg_res["canvases"] else ""))
        for i, x in enumerate(issues, 1):
            print(f"  {i}. [{x['level']}] {x['rule']}: {x['msg']}  ·  {x['el']} \"{x['text']}\" box {x['box']}")

    # Contact sheet: per page, as seen on the device and with guides.
    side = 480
    rows = len(pages_out)
    sheet = Image.new("RGB", (side * 2 + 48, rows * (side + 40) + 16), (24, 24, 24))
    d = ImageDraw.Draw(sheet)
    f = font(18)
    for i, pg_res in enumerate(pages_out):
        y = 16 + i * (side + 40)
        label = f"p{pg_res['page']} {pg_res['name']}".strip()
        d.text((16, y), f"{label}  ·  device", fill=(230, 230, 230), font=f)
        d.text((side + 32, y), "guides: red error, amber warning, green safe box", fill=(230, 230, 230), font=f)
        sheet.paste(Image.open(out_dir / f"p{pg_res['page']}-device.png").resize((side, side)), (16, y + 26))
        sheet.paste(Image.open(out_dir / f"p{pg_res['page']}-guides.png").resize((side, side)), (side + 32, y + 26))
    sheet.save(out_dir / "sheet.png")
    (out_dir / "report.json").write_text(json.dumps({"html": str(html), "global": global_issues, "pages": pages_out,
                                                     "requests": requests, "missing": missing, "js_errors": js_errors, "fit": fit}, ensure_ascii=False, indent=1))
    print(f"Result: {n_err} errors, {n_warn} warnings  ·  sheet: {out_dir / 'sheet.png'}")
    sys.exit(1 if n_err else 0)


if __name__ == "__main__":
    main()
