#!/usr/bin/env python3
# Copyright (c) 2026 jbleyel
#
# Permission is hereby granted, free of charge, to any person obtaining a copy
# of this software and associated documentation files (the "Software"), to deal
# in the Software without restriction, including without limitation the rights
# to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
# copies of the Software, and to permit persons to whom the Software is
# furnished to do so, subject to the following conditions:
#
# The above copyright notice and this permission notice shall be included in all
# copies or substantial portions of the Software.
#
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
# IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
# FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
# AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
# LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
# OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
# SOFTWARE.

# Builds the skin widget help page for GitHub Pages.
#
#   python3 site/build.py --shots /tmp/widgetshots --tour /tmp/shots --display /tmp/displayshots --out _site
#
# Examples come from Plugins/Extensions/SkinWidgetShots/examples.py. Every example
# with a screenshot in --shots shows the screenshot, all others are drawn by the
# browser. Without any options the page is built with browser previews only.

from argparse import ArgumentParser
from datetime import datetime, timezone
from html import escape
from json import dumps, loads
from pathlib import Path
from shutil import copy2, rmtree
from sys import path

SITE_DIR = Path(__file__).resolve().parent
path.insert(0, str(SITE_DIR.parent / "Plugins" / "Extensions" / "SkinWidgetShots"))

from examples import HERO, SECTIONS  # noqa: E402

TOUR_PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Enigma2 screen tour</title>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Hanken+Grotesk:wght@400;500;700&display=swap">
<style>
:root{{color-scheme:light dark;--bg:light-dark(#ffffff,#1a1a19);--ink:light-dark(#141414,#ececea);--mut:light-dark(#55554f,#a8a8a2);--line:light-dark(#c9c9c4,#3a3a37)}}
*{{box-sizing:border-box;min-width:0}}
body{{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 "Hanken Grotesk",system-ui,sans-serif;padding:clamp(24px,4vw,48px) max(5vw,16px)}}
h1{{font-weight:500;font-size:clamp(32px,4.5vw,48px);line-height:1.05;margin:0 0 10px}}
p{{color:var(--mut);margin:0 0 24px}}
a{{color:inherit}}
.grid{{display:grid;gap:22px;grid-template-columns:repeat(auto-fill,minmax(min(100%,380px),1fr));max-width:1400px}}
figure{{margin:0}}
figure img{{display:block;width:100%;height:auto;border:8px solid #111;border-radius:10px;background:#000}}
figcaption{{font-size:14px;color:var(--mut);margin-top:6px;overflow-wrap:anywhere}}
</style>
</head>
<body>
<h1>Enigma2 screen tour</h1>
<p>{count} setup and menu screens, taken by the ScreenshotTour plugin with the {skin} skin, {built}. <a href="index.html">Back to the skin widgets</a></p>
<div class="grid">
{figures}
</div>
</body>
</html>
"""

DISPLAY_PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Enigma2 display skins</title>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Hanken+Grotesk:wght@400;500;700&display=swap">
<style>
:root{{color-scheme:light dark;--bg:light-dark(#ffffff,#1a1a19);--ink:light-dark(#141414,#ececea);--mut:light-dark(#55554f,#a8a8a2);--line:light-dark(#c9c9c4,#3a3a37);--warn:light-dark(#9a3b00,#ffb37a)}}
*{{box-sizing:border-box;min-width:0}}
body{{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 "Hanken Grotesk",system-ui,sans-serif;padding:clamp(24px,4vw,48px) max(5vw,16px)}}
h1{{font-weight:500;font-size:clamp(32px,4.5vw,48px);line-height:1.05;margin:0 0 10px}}
h2{{font-weight:500;font-size:28px;margin:40px 0 4px;padding-top:12px;border-top:1px solid var(--line)}}
h3{{font-weight:500;font-size:18px;margin:22px 0 8px}}
p{{color:var(--mut);margin:0 0 16px}}
a{{color:inherit}}
nav a{{margin-right:14px}}
.row{{display:flex;flex-wrap:wrap;gap:16px;align-items:flex-start}}
figure{{margin:0}}
figure img{{display:block;max-width:100%;height:auto;border:6px solid #111;border-radius:6px;background:#000;image-rendering:pixelated}}
figcaption{{font-size:13px;color:var(--mut);margin-top:4px;overflow-wrap:anywhere}}
.miss{{color:var(--warn)}}
</style>
</head>
<body>
<h1>Enigma2 display skins</h1>
<p>Front display screenshots taken by the DisplayShots plugin in enigma2 under Xvfb with a fake display, {built}. Below each picture: the skin, then the display skin screen that was used. A warning color means no screen of the display skin matched and enigma2 used its fallback. <a href="index.html">Back to the skin widgets</a></p>
<nav>{nav}</nav>
{sections}
</body>
</html>
"""


def pngSize(file):
    header = file.read_bytes()[:24]
    return int.from_bytes(header[16:20], "big"), int.from_bytes(header[20:24], "big")


def displaySections(source, out):
    # source/<displayNNN>/<skin>/<step>.png + summary.json, one section per resolution.
    resolutions = sorted((x for x in source.iterdir() if x.is_dir()), key=lambda x: int("".join(y for y in x.name if y.isdigit()) or 0))
    nav, sections, count = [], [], 0
    for resDir in resolutions:
        skins = sorted((x for x in resDir.iterdir() if x.is_dir()), key=lambda x: (len(x.name), x.name))
        results = {}
        for skinDir in skins:
            summary = skinDir / "summary.json"
            results[skinDir.name] = loads(summary.read_text(encoding="utf-8")) if summary.is_file() else {}
        steps = list(dict.fromkeys(y for x in results.values() for y in x))
        if not steps:
            continue
        target = out / "display" / resDir.name
        rows = []
        for step in steps:
            figures = []
            for skinDir in skins:
                entry = results[skinDir.name].get(step)
                if not entry:
                    continue
                target.joinpath(skinDir.name).mkdir(parents=True, exist_ok=True)
                copy2(skinDir / entry["file"], target / skinDir.name / entry["file"])
                count += 1
                used = entry["skin"] or f"no match ({entry['summary']})"
                miss = "" if entry["skin"] else ' class="miss"'
                width, height = pngSize(skinDir / entry["file"])
                zoom = 2 if width <= 256 else 1  # Small displays are hard to read 1:1.
                figures.append(f'<figure><img src="display/{escape(resDir.name)}/{escape(skinDir.name)}/{escape(entry["file"])}" width="{width * zoom}" height="{height * zoom}" alt="{escape(skinDir.name)} {escape(step)}" loading="lazy"><figcaption>{escape(skinDir.name)}<br><span{miss}>{escape(used)}</span></figcaption></figure>')
            rows.append(f'<h3>{escape(step)}</h3>\n<div class="row">\n' + "\n".join(figures) + "\n</div>")
        nav.append(f'<a href="#{escape(resDir.name)}">{escape(resDir.name)}</a>')
        sections.append(f'<h2 id="{escape(resDir.name)}">{escape(resDir.name)}</h2>\n<p>{len(skins)} skins</p>\n' + "\n".join(rows))
    return " ".join(nav), "\n".join(sections), count


def jsExample(example):
    return {
        "id": example["id"],
        "t": example.get("title", ""),
        "note": example.get("note", ""),
        "w": example["w"],
        "h": example["h"],
        "a": [list(x) for x in example.get("attrs", [])],
        "data": example.get("data", {}),
        "pretty": example.get("pretty", False),
        "xml": example["xml"],
    }


def main():
    parser = ArgumentParser(description="Build the skin widget help page.")
    parser.add_argument("--shots", type=Path, help="folder with the SkinWidgetShots screenshots")
    parser.add_argument("--tour", type=Path, help="folder with the ScreenshotTour screenshots")
    parser.add_argument("--display", type=Path, help="folder with the DisplayShots screenshots, one subfolder per resolution")
    parser.add_argument("--out", type=Path, default=SITE_DIR / "_site", help="output folder")
    parser.add_argument("--skin", default="MetrixHD", help="skin name shown on the page")
    args = parser.parse_args()

    out = args.out
    if out.exists():
        rmtree(out)
    (out / "shots").mkdir(parents=True)

    ids = [HERO["id"]] + [x["id"] for section in SECTIONS for x in section["examples"]]
    shots = {}
    if args.shots and args.shots.is_dir():
        for exampleId in ids:
            shot = args.shots / f"{exampleId}.png"
            if shot.is_file():
                copy2(shot, out / "shots" / shot.name)
                shots[exampleId] = f"shots/{shot.name}"

    built = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    tourShots = sorted(args.tour.glob("*.png")) if args.tour and args.tour.is_dir() else []
    if tourShots:
        (out / "tour").mkdir()
        for shot in tourShots:
            copy2(shot, out / "tour" / shot.name)
        figures = "\n".join(f'<figure><img src="tour/{escape(x.name)}" width="1280" height="720" loading="lazy" alt="{escape(x.stem)}"><figcaption>{escape(x.stem)}</figcaption></figure>' for x in tourShots)
        (out / "tour.html").write_text(TOUR_PAGE.format(count=len(tourShots), skin=escape(args.skin), built=built, figures=figures), encoding="utf-8")

    displayCount = 0
    if args.display and args.display.is_dir():
        nav, sections, displayCount = displaySections(args.display, out)
        if displayCount:
            (out / "display.html").write_text(DISPLAY_PAGE.format(built=built, nav=nav, sections=sections), encoding="utf-8")

    data = {
        "HERO": jsExample(HERO),
        "S": [{"id": x["id"], "title": x["title"], "intro": x["intro"], "ex": [jsExample(y) for y in x["examples"]]} for x in SECTIONS],
        "SHOTS": shots,
        "SKIN": args.skin,
        "BUILT": built,
        "TOUR": bool(tourShots),
        "DISPLAY": bool(displayCount),
    }
    page = (SITE_DIR / "template.html").read_text(encoding="utf-8")
    page = page.replace("__DATA__", dumps(data, ensure_ascii=False).replace("</", "<\\/"))
    (out / "index.html").write_text(page, encoding="utf-8")
    (out / ".nojekyll").write_text("", encoding="utf-8")
    print(f"Built {out / 'index.html'}: {len(shots)} of {len(ids)} examples with screenshots, {len(tourShots)} tour screenshots, {displayCount} display screenshots.")


if __name__ == "__main__":
    main()
