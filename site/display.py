# Builds the display skin pages from the DisplayShots results:
#
#   display/index.html               all resolutions with links to every skin
#   display/<res>/index.html         one resolution: every skin with preview and counts
#   display/<res>/compare.html       one resolution: every screen side by side for all skins
#   display/<res>/<skin>.html        one skin: all screenshots, used skin screens, failures
#
# Source layout: <source>/<res>/<skin>/*.png, summary.json, failures.log and
# optional <source>/<res>/info.json with "built" and "skins" (commit).

from html import escape
from json import loads
from shutil import copy2

STYLE = """:root{color-scheme:light dark;--bg:light-dark(#ffffff,#1a1a19);--ink:light-dark(#141414,#ececea);--mut:light-dark(#55554f,#a8a8a2);--line:light-dark(#c9c9c4,#3a3a37);--warn:light-dark(#9a3b00,#ffb37a)}
*{box-sizing:border-box;min-width:0}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 "Hanken Grotesk",system-ui,sans-serif;padding:clamp(24px,4vw,48px) max(5vw,16px)}
h1{font-weight:500;font-size:clamp(30px,4.5vw,44px);line-height:1.05;margin:0 0 10px;overflow-wrap:anywhere}
h2{font-weight:500;font-size:26px;margin:36px 0 6px;padding-top:12px;border-top:1px solid var(--line)}
h3{font-weight:500;font-size:18px;margin:22px 0 8px}
p{color:var(--mut);margin:0 0 16px}
a{color:inherit}
nav{margin:0 0 20px;color:var(--mut)}
nav a{margin-right:14px}
.row{display:flex;flex-wrap:wrap;gap:16px;align-items:flex-start}
figure{margin:0}
figure img{display:block;max-width:100%;height:auto;border:6px solid #111;border-radius:6px;background:#000;image-rendering:pixelated}
figcaption{font-size:13px;color:var(--mut);margin-top:4px;overflow-wrap:anywhere}
.miss{color:var(--warn)}
.links{display:flex;flex-wrap:wrap;gap:6px 14px}
table{border-collapse:collapse;width:100%;max-width:1200px}
th,td{text-align:left;padding:8px 10px;border-bottom:1px solid var(--line);vertical-align:middle}
th{font-weight:500;color:var(--mut)}
td img{display:block;height:auto;border:4px solid #111;border-radius:4px;background:#000;image-rendering:pixelated}
pre{white-space:pre-wrap;font-size:13px;background:light-dark(#f3f3f1,#242422);padding:12px;border-radius:6px;overflow-x:auto}"""

MISS = ' class="miss"'


def page(title, body):
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{escape(title)}</title>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Hanken+Grotesk:wght@400;500;700&display=swap">
<style>
{STYLE}
</style>
</head>
<body>
{body}
</body>
</html>
"""


def pngSize(file):
    header = file.read_bytes()[:24]
    return int.from_bytes(header[16:20], "big"), int.from_bytes(header[20:24], "big")


def resNumber(name):
    return int("".join(x for x in name if x.isdigit()) or 0)


def readJson(file):
    return loads(file.read_text(encoding="utf-8")) if file.is_file() else {}


def figure(src, file, caption, used, summaryClass, maxWidth=None):
    width, height = pngSize(file)
    zoom = 2 if width <= 256 else 1  # Small displays are hard to read 1:1.
    if maxWidth and width * zoom > maxWidth:
        zoom = maxWidth / width
    text = escape(used) if used else f'<span class="miss">no match ({escape(summaryClass)})</span>'
    return f'<figure><img src="{escape(src)}" width="{round(width * zoom)}" height="{round(height * zoom)}" alt="{escape(caption)}" loading="lazy"><figcaption>{escape(caption)}<br>{text}</figcaption></figure>'


def loadResolution(resDir):
    skins = []
    for skinDir in sorted((x for x in resDir.iterdir() if x.is_dir()), key=lambda x: (len(x.name), x.name)):
        results = readJson(skinDir / "summary.json")
        failuresFile = skinDir / "failures.log"
        failures = failuresFile.read_text(encoding="utf-8", errors="replace").strip() if failuresFile.is_file() else ""
        skins.append({
            "name": skinDir.name,
            "dir": skinDir,
            "results": {x: y for x, y in results.items() if (skinDir / y["file"]).is_file()},
            "failures": failures,
            "failureCount": len([x for x in failures.split("\n\n") if x.strip()]),
        })
    return skins


def copyShots(skin, target):
    target.mkdir(parents=True, exist_ok=True)
    for entry in skin["results"].values():
        copy2(skin["dir"] / entry["file"], target / entry["file"])
    return len(skin["results"])


def metaLine(info, built):
    parts = [f"Built {escape(info.get('built', built))}"]
    if info.get("skins"):
        parts.append(f'enigma2-display-skins <a href="https://github.com/oe-alliance/enigma2-display-skins/commit/{escape(info["skins"])}">{escape(info["skins"][:10])}</a>')
    return ", ".join(parts)


def skinPage(res, skin, previous, following, info, built):
    nav = ['<a href="../index.html">All resolutions</a>', f'<a href="index.html">{escape(res)}</a>', '<a href="compare.html">Compare</a>']
    if previous:
        nav.append(f'<a href="{escape(previous)}.html">&larr; {escape(previous)}</a>')
    if following:
        nav.append(f'<a href="{escape(following)}.html">{escape(following)} &rarr;</a>')
    misses = sum(1 for x in skin["results"].values() if not x["skin"])
    figures = "\n".join(figure(f'{skin["name"]}/{y["file"]}', skin["dir"] / y["file"], x, y["skin"], y["summary"]) for x, y in skin["results"].items())
    body = [
        f'<nav>{" ".join(nav)}</nav>',
        f'<h1>{escape(skin["name"])}</h1>',
        f'<p>{escape(res)}: {len(skin["results"])} screenshots, {misses} without a matching display skin screen, {skin["failureCount"]} failures. {metaLine(info, built)}. Below each picture: the step, then the display skin screen that was used.</p>',
        f'<div class="row">\n{figures}\n</div>' if figures else "<p>No screenshots.</p>",
    ]
    if skin["failures"]:
        body.append(f'<h2>Failures</h2>\n<pre>{escape(skin["failures"])}</pre>')
    return page(f"{res} / {skin['name']}", "\n".join(body))


def resolutionPage(res, skins, info, built):
    rows = []
    for skin in skins:
        preview = next(iter(skin["results"].values()), None)
        image = ""
        if preview:
            width, height = pngSize(skin["dir"] / preview["file"])
            scale = min(2, 240 / width)
            image = f'<a href="{escape(skin["name"])}.html"><img src="{escape(skin["name"])}/{escape(preview["file"])}" width="{round(width * scale)}" height="{round(height * scale)}" alt="{escape(skin["name"])}" loading="lazy"></a>'
        misses = sum(1 for x in skin["results"].values() if not x["skin"])
        rows.append(f'<tr><td><a href="{escape(skin["name"])}.html">{escape(skin["name"])}</a></td><td>{image}</td><td>{len(skin["results"])}</td><td{MISS if misses else ""}>{misses}</td><td{MISS if skin["failureCount"] else ""}>{skin["failureCount"]}</td></tr>')
    body = f"""<nav><a href="../index.html">All resolutions</a> <a href="compare.html">Compare all skins</a></nav>
<h1>{escape(res)}</h1>
<p>{len(skins)} display skins. {metaLine(info, built)}.</p>
<table>
<tr><th>Skin</th><th>Preview</th><th>Screenshots</th><th>No match</th><th>Failures</th></tr>
{chr(10).join(rows)}
</table>"""
    return page(f"{res} display skins", body)


def comparePage(res, skins, info, built):
    steps = list(dict.fromkeys(y for x in skins for y in x["results"]))
    sections = []
    for step in steps:
        figures = "\n".join(figure(f'{x["name"]}/{x["results"][step]["file"]}', x["dir"] / x["results"][step]["file"], x["name"], x["results"][step]["skin"], x["results"][step]["summary"]) for x in skins if step in x["results"])
        sections.append(f'<h3 id="{escape(step)}">{escape(step)}</h3>\n<div class="row">\n{figures}\n</div>')
    nav = " ".join(f'<a href="#{escape(x)}">{escape(x)}</a>' for x in steps)
    body = f"""<nav><a href="../index.html">All resolutions</a> <a href="index.html">{escape(res)}</a></nav>
<h1>{escape(res)}: compare</h1>
<p>Every screen side by side for all {len(skins)} skins. {metaLine(info, built)}.</p>
<nav>{nav}</nav>
{chr(10).join(sections)}"""
    return page(f"{res} compare", body)


def indexPage(resolutions, built):
    sections = []
    for res, skins, info in resolutions:
        shots = sum(len(x["results"]) for x in skins)
        failures = sum(x["failureCount"] for x in skins)
        links = "\n".join(f'<a href="{escape(res)}/{escape(x["name"])}.html">{escape(x["name"])}</a>' for x in skins)
        sections.append(f"""<h2 id="{escape(res)}"><a href="{escape(res)}/index.html">{escape(res)}</a></h2>
<p>{len(skins)} skins, {shots} screenshots, <span{MISS if failures else ""}>{failures} failures</span>. {metaLine(info, built)}. <a href="{escape(res)}/compare.html">Compare all skins</a></p>
<div class="links">
{links}
</div>""")
    nav = " ".join(f'<a href="#{escape(x[0])}">{escape(x[0])}</a>' for x in resolutions)
    body = f"""<nav><a href="../index.html">Skin widgets</a></nav>
<h1>Enigma2 display skins</h1>
<p>Front display screenshots taken by the DisplayShots plugin in enigma2 under Xvfb with a fake display and the DemoData channels. One page per skin and resolution.</p>
<nav>{nav}</nav>
{chr(10).join(sections)}"""
    return page("Enigma2 display skins", body)


def buildDisplay(source, out, built):
    resolutions = []
    count = 0
    for resDir in sorted((x for x in source.iterdir() if x.is_dir()), key=lambda x: resNumber(x.name)):
        skins = loadResolution(resDir)
        if not skins:
            continue
        info = readJson(resDir / "info.json")
        res = resDir.name
        target = out / "display" / res
        for index, skin in enumerate(skins):
            count += copyShots(skin, target / skin["name"])
            previous = skins[index - 1]["name"] if index else None
            following = skins[index + 1]["name"] if index + 1 < len(skins) else None
            (target / f"{skin['name']}.html").write_text(skinPage(res, skin, previous, following, info, built), encoding="utf-8")
        (target / "index.html").write_text(resolutionPage(res, skins, info, built), encoding="utf-8")
        (target / "compare.html").write_text(comparePage(res, skins, info, built), encoding="utf-8")
        resolutions.append((res, skins, info))
    if resolutions:
        (out / "display" / "index.html").write_text(indexPage(resolutions, built), encoding="utf-8")
    return count
