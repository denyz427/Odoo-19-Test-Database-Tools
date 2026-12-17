"""Draws the store pictures of every module: static/description/icon.png (256 x 256) and cover.png (1120 x 560).

The icon is a white picture on a rounded tile in the colour of the module's area (from the manifest category). The
cover is the picture of the store's app list: a short headline and two to four points (COVER_TEXT, written from the
module's description: facts only, no prices or promotion), the icon and the Odoo edition. The text is large enough
to read at the store's card size (380 x 190). Change COVER_TEXT when what a module does changes, then redraw.

Usage (from the repository folder; needs the Python package playwright and Microsoft Edge):
    python docs/tools/store_images.py covers [module folder ...]   covers only
    python docs/tools/store_images.py icons [module folder ...]    icons and covers
Without folders: every module of this repository. Text uses the Segoe UI font of Windows. Every picture is drawn on
a page of its own, so the files are the same on every run.
"""
import ast
import html
import shutil
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
AREA = [("Point of Sale", (0, 160, 157)), ("Accounting", (135, 90, 123)), ("Sales", (230, 126, 34)),
        ("Supply Chain", (41, 128, 185)), ("Human Resources", (142, 68, 173)), ("Productivity", (39, 174, 96)),
        ("Administration", (52, 73, 94))]
TEAL, PLUM, ORANGE, BLUE, PURPLE, GREEN, SLATE = (rgb for _, rgb in AREA)
W = "#fff"


def colour(category):
    for key, rgb in AREA:
        if key in (category or ""):
            return rgb
    return SLATE


def hexc(rgb, f=1.0):
    return "#%02x%02x%02x" % tuple(max(0, min(255, int(c * f))) for c in rgb)


def tile(key, rgb, body):
    light, dark = hexc(rgb, 1.18), hexc(rgb, 0.86)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256" viewBox="0 0 256 256">
<defs>
  <linearGradient id="bg_{key}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{light}"/><stop offset="1" stop-color="{dark}"/></linearGradient>
  <filter id="sh_{key}" x="-20%" y="-20%" width="140%" height="140%"><feDropShadow dx="0" dy="5" stdDeviation="6" flood-color="#000" flood-opacity="0.22"/></filter>
</defs>
<rect width="256" height="256" rx="44" fill="url(#bg_{key})"/>
<path d="M44 0 H212 A44 44 0 0 1 256 44 V70 C180 92 92 64 0 104 V44 A44 44 0 0 1 44 0 Z" fill="#fff" opacity="0.07"/>
<g filter="url(#sh_{key})">{body}</g>
</svg>"""


A = hexc

# Icons: module -> (area colour, SVG drawing on the 256 x 256 tile)
ICONS = {
    # Wipe & Anonymize Test DB: a database with an eraser
    "dm_data_wipeout_nuke": (SLATE, f"""
<path d="M52 74 A66 22 0 0 1 184 74 V172 A66 22 0 0 1 52 172 Z" fill="{W}"/>
<ellipse cx="118" cy="74" rx="66" ry="22" fill="{A(SLATE)}" opacity=".25"/>
<path d="M52 106 A66 22 0 0 0 184 106 M52 140 A66 22 0 0 0 184 140" fill="none" stroke="{A(SLATE)}" stroke-opacity=".35" stroke-width="5"/>
<g transform="rotate(-35 176 176)"><rect x="138" y="152" width="80" height="44" rx="10" fill="{hexc(SLATE, 1.3)}" stroke="{W}" stroke-width="6"/>
<rect x="138" y="152" width="30" height="44" rx="6" fill="{W}" opacity=".85"/></g>"""),
    # Test DB Password Reset: a password field with a key
    "dm_reset_password_pin": (SLATE, f"""
<rect x="34" y="70" width="166" height="62" rx="14" fill="{W}"/>
{''.join(f'<circle cx="{x}" cy="101" r="9" fill="{A(SLATE)}" opacity=".55"/>' for x in (64, 94, 124, 154))}
<path d="M98 172 H162 V186 H148 V198 H134 V186 H120 V198 H106 V186 H98 Z" fill="{hexc(SLATE, 1.3)}" stroke="{W}" stroke-width="5" stroke-linejoin="round"/>
<circle cx="178" cy="178" r="28" fill="{hexc(SLATE, 1.3)}" stroke="{W}" stroke-width="6"/>
<circle cx="178" cy="178" r="10" fill="{W}"/>"""),
}


# Cover text: module -> (headline, points). Keep the headline under about 40 characters and each point short.
COVER_TEXT = {
    "dm_data_wipeout_nuke": ("Shrink and anonymize a test copy",
                             ["Test databases only", "Transactions deleted", "Personal data replaced"]),
    "dm_reset_password_pin": ("Sign in as anyone on a test copy",
                              ["Test databases only", "One password for all", "Employee PINs cleared"]),
}

CSS = """
body { margin: 0; font-family: 'Segoe UI', Arial, sans-serif; }
.cover { position: relative; width: 1120px; height: 560px; overflow: hidden; }
.ring { position: absolute; border-radius: 50%; border: 60px solid rgba(255,255,255,.07); }
.r1 { width: 520px; height: 520px; right: -120px; top: -160px; }
.r2 { width: 300px; height: 300px; left: -120px; bottom: -150px; }
.text { position: absolute; left: 64px; top: 64px; width: 640px; }
.head { color: #fff; font-weight: 700; font-size: 62px; line-height: 1.08; letter-spacing: -0.5px;
        text-shadow: 0 2px 8px rgba(0,0,0,.18); }
.chips { margin-top: 34px; display: flex; flex-wrap: wrap; gap: 14px; }
.chip { background: #fff; border-radius: 999px; padding: 8px 24px; font-size: 30px; font-weight: 600;
        box-shadow: 0 4px 12px rgba(0,0,0,.15); }
.icon { position: absolute; right: 70px; top: 120px; filter: drop-shadow(0 14px 24px rgba(0,0,0,.28)); }
.foot { position: absolute; left: 64px; bottom: 34px; color: rgba(255,255,255,.88); font-size: 24px; font-weight: 600; }
"""
# Reads the drawn layout: headline lines, and whether the text block stays above the footer and left of the icon.
FIT = """() => {
    const box = (s) => document.querySelector(s).getBoundingClientRect();
    const head = box('.head'), text = box('.text'), foot = box('.foot'), icon = box('.icon');
    const right = Math.max(...[...document.querySelectorAll('.chip')].map((c) => c.getBoundingClientRect().right));
    return {lines: Math.round(head.height / (62 * 1.08)), gap: foot.top - text.bottom, right, iconLeft: icon.left};
}"""


def cover_page(module, rgb, edition):
    headline, points = COVER_TEXT[module]
    light, base, dark = hexc(rgb, 1.2), hexc(rgb), hexc(rgb, .72)
    icon = tile(f"c_{module}", *ICONS[module]).replace('width="256" height="256"', 'width="300" height="300"', 1)
    chips = "".join(f'<span class="chip">{html.escape(p)}</span>' for p in points)
    return (f"<!doctype html><html><head><style>{CSS}</style></head><body>"
            f'<div class="cover" style="background: linear-gradient(135deg, {light} 0%, {base} 45%, {dark} 100%)">'
            '<div class="ring r1"></div><div class="ring r2"></div>'
            f'<div class="text"><div class="head">{html.escape(headline)}</div>'
            f'<div class="chips" style="color:{dark}">{chips}</div></div>'
            f'<div class="icon">{icon}</div><div class="foot">{html.escape(edition)}</div></div></body></html>')


def draw(folders, with_icons, out):
    """Icons (optional) and covers through Edge, each on a page of its own. Returns the covers that do not fit."""
    from playwright.sync_api import sync_playwright
    bad = []
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="msedge", headless=True)
        page = browser.new_page(viewport={"width": 1120, "height": 560})
        for folder, rgb, edition in folders:
            k = folder.name
            if with_icons:
                page.set_content("<!doctype html><html><body style='margin:0;background:transparent'>"
                                 f'<div id="icon" style="width:256px;height:256px">{tile(k, *ICONS[k])}</div></body></html>')
                page.wait_for_timeout(200)
                page.locator("#icon").screenshot(path=str(out / f"{k}.png"), omit_background=True)
            page.set_content(cover_page(k, rgb, edition))
            page.wait_for_timeout(200)
            fit = page.evaluate(FIT)
            if fit["lines"] > 3 or fit["gap"] < 24 or fit["right"] > fit["iconLeft"] - 20:
                bad.append(f"{k}: {fit}")
            page.locator(".cover").screenshot(path=str(out / f"{k}_cover.png"))
        browser.close()
    return bad


def main(argv):
    if not argv or argv[0] not in ("covers", "icons"):
        sys.exit(__doc__)
    folders = [Path(a).resolve() for a in argv[1:]] or [
        d for d in sorted(REPO.glob("dm_*")) if (d / "__manifest__.py").is_file()]
    missing = [f.name for f in folders if f.name not in ICONS or f.name not in COVER_TEXT]
    if missing:
        sys.exit(f"no icon or cover text yet for: {', '.join(missing)} (add it to ICONS and COVER_TEXT)")
    jobs = []
    for folder in folders:
        t = ast.literal_eval((folder / "__manifest__.py").read_text(encoding="utf-8"))
        rgb = colour(t.get("category"))
        if rgb != ICONS[folder.name][0]:
            sys.exit(f"{folder.name}: its category {t.get('category')!r} has another colour than its icon")
        edition = "Enterprise" if "account_reports" in t["depends"] else "Community and Enterprise"
        jobs.append((folder, rgb, f"Odoo 19  \u00b7  {edition}  \u00b7  Odoo Online"))
    with tempfile.TemporaryDirectory() as tmp:
        bad = draw(jobs, argv[0] == "icons", Path(tmp))
        if bad:
            sys.exit("text does not fit, nothing written:\n" + "\n".join(bad))
        for folder, _, _ in jobs:
            desc = folder / "static" / "description"
            if argv[0] == "icons":
                shutil.copyfile(Path(tmp) / f"{folder.name}.png", desc / "icon.png")
            shutil.copyfile(Path(tmp) / f"{folder.name}_cover.png", desc / "cover.png")
    print(f"{argv[0]} drawn for {len(folders)} modules")


if __name__ == "__main__":
    main(sys.argv[1:])
