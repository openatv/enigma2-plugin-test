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

# Draws every skin widget example from examples.py as its own screen and saves a
# cropped screenshot of it for the skin widget help page (site/build.py).

from os import makedirs, system
from os.path import dirname, exists, isdir, isfile, join
from re import findall, sub
from traceback import print_exc
from xml.etree.ElementTree import fromstring

from enigma import addFont, eSlider, eTimer, getFontFaces, gRGB

import skin
from Components.Label import Label
from Components.MenuList import MenuList
from Components.ScrollLabel import ScrollLabel
from Components.Slider import Slider
from Components.Sources.List import List
from Components.Sources.StaticText import StaticText
from Plugins.Plugin import PluginDescriptor
from Screens.Screen import Screen
from Tools.LoadPixmap import LoadPixmap

from .examples import HERO, SECTIONS

SHOTS_DIR = "/tmp/widgetshots"
DONE_FILE = "/tmp/skinwidget_shots_done"
TOUR_DONE_FILE = "/tmp/screenshot_tour_done"
TOUR_PLUGIN_DIR = "/usr/lib/enigma2/python/Plugins/Extensions/ScreenshotTour"
TOUR_WAIT = 600  # Seconds to wait for ScreenshotTour before starting anyway.
IMAGES_DIR = join(dirname(__file__), "images")
IMAGE_FILES = ("backdrop.jpg", "photo.jpg", "poster.jpg", "logo.png")
LIST_PIXMAPS = {"folder": "folder.png"}

# Colors the examples use. Only added when the active skin does not define them.
COLORS = {
    "black": 0x00000000,
    "white": 0x00FFFFFF,
    "red": 0x00FF0000,
    "green": 0x0000FF00,
    "blue": 0x000000FF,
    "yellow": 0x00FFFF00,
    "key_red": 0x009F1313,
    "key_green": 0x001F771F,
    "key_yellow": 0x00A08000,
    "key_blue": 0x0018188B,
    "key_back": 0x00313131,
    "key_text": 0x00FFFFFF,
}
BOLD_FONTS = (
    "/usr/share/enigma2/MetrixHD/fonts/DroidSans-Bold.ttf",
    "/usr/share/fonts/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/nmsbd.ttf",
)

timer = None  # Keeps the eTimer instance alive between callbacks.


def Plugins(**kwargs):
    return [PluginDescriptor(name="SkinWidgetShots", description="Take screenshots of the skin widget examples for the help page", where=PluginDescriptor.WHERE_SESSIONSTART, fnc=autostart)]


def prepareSkin():
    for name, value in COLORS.items():
        if name not in skin.colors:
            skin.colors[name] = gRGB(value)
    if "Bold" not in getFontFaces():
        fontFile = next((x for x in BOLD_FONTS if isfile(x)), None)
        if fontFile:
            addFont(fontFile, "Bold", 100, False, 0)


def circularSupported():
    return hasattr(eSlider, "orCircular")


def skinXml(example):
    xml = example["xml"]
    if not circularSupported():  # Drop ring widgets and labels placed on them on images without orCircular.
        lines = xml.split("\n")
        rings = [x for x in lines if "orCircular" in x or "orCounterClockwise" in x]
        places = {y for x in rings for y in findall(r'position="[^"]*" size="[^"]*"', x)}
        xml = "\n".join(x for x in lines if x not in rings and not any(y in x for y in places))
    xml = sub(r'pixmap="([\w.]+)"', lambda x: f'pixmap="{join(IMAGES_DIR, x.group(1))}"' if x.group(1) in IMAGE_FILES else x.group(0), xml)
    return xml


def listValue(value):
    return LoadPixmap(join(IMAGES_DIR, LIST_PIXMAPS[value])) if isinstance(value, str) and value in LIST_PIXMAPS else value


class SkinWidgetShot(Screen):
    def __init__(self, session, example):
        xml = skinXml(example)
        self.skin = f'<screen name="SkinWidgetShot" position="0,0" size="{example["w"]},{example["h"]}" flags="wfNoBorder" backgroundColor="{example.get("bg", "#00141820")}" resolution="1280,720">{xml}</screen>'
        Screen.__init__(self, session)
        self.skinName = f"SkinWidgetShot_{example['id'].replace('-', '_')}"
        self.example = example
        widgets = list(fromstring(f"<screen>{xml}</screen>").iter("widget"))
        sources = {x.get("source") for x in widgets if x.get("source")}
        names = sources | {x.get("name") for x in widgets if x.get("name")}
        for name, data in example.get("data", {}).items():
            if name not in names:
                continue
            if "items" in data:
                if name in sources:
                    keys = list(data["items"][0])
                    entries = [tuple(listValue(x[key]) for key in keys) for x in data["items"]]
                    self[name] = List(entries, indexNames={key: index for index, key in enumerate(keys)})
                else:
                    self[name] = MenuList(data["items"])
            elif "value" in data:
                self[name] = Slider(data.get("min", 0), data.get("max", 100))
            elif data.get("scroll"):
                self[name] = ScrollLabel(data.get("text", ""))
            elif name in sources:
                self[name] = StaticText(data.get("text", ""))
            else:
                self[name] = Label(data.get("text", ""))
        self.onLayoutFinish.append(self.layoutFinished)

    def layoutFinished(self):
        for name, data in self.example.get("data", {}).items():
            if name not in self:
                continue
            widget = self[name]
            if "value" in data:
                widget.setValue(data["value"])  # Slider ignores values set before the widget exists.
            if "sel" in data:
                if isinstance(widget, List):
                    widget.setIndex(data["sel"])
                else:
                    widget.moveToIndex(data["sel"])
            if data.get("hidden"):
                widget.hide()


def logFailure(text):
    with open(join(SHOTS_DIR, "failures.log"), "a") as failuresLog:
        failuresLog.write(f"{text}\n")


def buildExamples():
    examples = [HERO]
    for section in SECTIONS:
        for example in section["examples"]:
            if example.get("requires") == "orCircular" and not circularSupported():
                logFailure(f"Skipped '{example['id']}': this enigma2 has no eSlider.orCircular.")
            else:
                examples.append(example)
    return examples


def runShots(session, remaining):
    global timer
    if not remaining:
        open(DONE_FILE, "w").close()
        return

    def nextShot():
        global timer
        timer = eTimer()
        timer.callback.append(lambda: runShots(session, remaining))
        timer.start(500, True)  # Let session.close() finish before opening the next screen.

    example = remaining.pop(0)
    try:
        screen = session.open(SkinWidgetShot, example)
    except Exception:
        with open(join(SHOTS_DIR, "failures.log"), "a") as failuresLog:
            failuresLog.write(f"Failed to open example '{example['id']}':\n")
            print_exc(file=failuresLog)
            failuresLog.write("\n")
        while session.dialog_stack and not session.in_exec:  # Undo the half-done open, see ScreenshotTour.
            session.popCurrent()
        nextShot()
        return

    def shoot():
        position = screen.instance.position()
        size = screen.instance.size()
        system(f"import -window root -crop {size.width()}x{size.height()}+{position.x()}+{position.y()} +repage {join(SHOTS_DIR, example['id'])}.png")
        screen.close()
        nextShot()

    timer = eTimer()
    timer.callback.append(shoot)
    timer.start(1500, True)


def autostart(reason, session=None, **kwargs):
    global timer
    if reason == 0 and session is not None:
        makedirs(SHOTS_DIR, exist_ok=True)
        waited = [0]

        def waitForTour():
            global timer
            if exists(TOUR_DONE_FILE) or not isdir(TOUR_PLUGIN_DIR) or waited[0] >= TOUR_WAIT:
                try:
                    prepareSkin()
                except Exception:
                    with open(join(SHOTS_DIR, "failures.log"), "a") as failuresLog:
                        print_exc(file=failuresLog)
                runShots(session, buildExamples())
            else:
                waited[0] += 1
                timer = eTimer()
                timer.callback.append(waitForTour)
                timer.start(1000, True)

        timer = eTimer()
        timer.callback.append(waitForTour)
        timer.start(5000, True)
