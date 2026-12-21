# Opens screens with a display summary one after the other and saves a screenshot
# of the front display for each of them. Needs enigma2 built with --with-fakelcd
# and started with ENIGMA_FAKE_LCD=WIDTHxHEIGHTxBPP, e.g. 400x240x32.
#
# Output goes to DISPLAYSHOTS_DIR (default /tmp/displayshots): one PNG per step
# and summary.json with the parent screen, the summary class and the display
# skin screen that was used for it (empty when no display skin screen matched).

from importlib import import_module
from json import dump
from os import environ, makedirs, replace
from os.path import exists, join
from traceback import print_exc

from enigma import eDBoxLCD, eTimer

import skin
from Plugins.Plugin import PluginDescriptor
from Screens.ChoiceBox import ChoiceBox
from Screens.InfoBar import InfoBar
from Screens.Menu import Menu, findMenu
from Screens.MessageBox import MessageBox
from Screens.Setup import Setup

SHOTS_DIR = environ.get("DISPLAYSHOTS_DIR", "/tmp/displayshots")
DONE_FILE = "/tmp/displayshots_done"
LCD_DUMP = "/tmp/lcd.png"
START_DELAY = 8000  # Give the InfoBar time to show the first service.
RENDER_DELAY = 1500
CLOSE_DELAY = 500

timer = None  # Keeps the eTimer instance alive between callbacks.


def Plugins(**kwargs):
    return [PluginDescriptor(name="DisplayShots", description="Take screenshots of the front display summary screens for CI", where=PluginDescriptor.WHERE_SESSIONSTART, fnc=autostart)]


def openScreen(moduleName, className, *args, **kwargs):
    def opener(session):
        session.open(getattr(import_module(f"Screens.{moduleName}"), className), *args, **kwargs)
    return opener


def infoBarCall(methodName):
    def opener(session):
        getattr(InfoBar.instance, methodName)()
    return opener


# (name, opener) in the order they are taken. Standby stays last because leaving
# it restarts the service. An opener that opens nothing is logged and skipped.
STEPS = [
    ("InfoBar", None),
    ("MainMenu", lambda session: session.open(Menu, findMenu("mainmenu"))),
    ("Setup", lambda session: session.open(Setup, "Usage")),
    ("MessageBox", lambda session: session.open(MessageBox, "Display skin test message", MessageBox.TYPE_INFO)),
    ("MessageBoxYesNo", lambda session: session.open(MessageBox, "Display skin test question?", MessageBox.TYPE_YESNO)),
    ("ChoiceBox", lambda session: session.open(ChoiceBox, title="Display skin test", list=[("First entry", 1), ("Second entry", 2), ("Third entry", 3)])),
    ("ChannelSelection", lambda session: InfoBar.instance.openServiceList()),
    ("EPGSingle", infoBarCall("openSingleServiceEPG")),
    ("EPGMulti", infoBarCall("openMultiServiceEPG")),
    ("EPGGraph", infoBarCall("openGraphEPG")),
    ("EventView", infoBarCall("openEventView")),
    ("RecordTimerOverview", openScreen("Timers", "RecordTimerOverview")),
    ("MovieSelection", openScreen("MovieSelection", "MovieSelection")),
    ("PluginBrowser", openScreen("PluginBrowser", "PluginBrowser")),
    ("QuickMenu", openScreen("QuickMenu", "QuickMenu")),
    ("AudioSelection", lambda session: session.open(import_module("Screens.AudioSelection").AudioSelection, infobar=InfoBar.instance)),
    ("Standby", openScreen("Standby", "Standby")),
]


def autostart(reason, session=None, **kwargs):
    global timer
    if reason == 0 and session is not None:
        makedirs(SHOTS_DIR, exist_ok=True)
        timer = eTimer()
        timer.callback.append(lambda: runSteps(session, list(STEPS), {}))
        timer.start(START_DELAY, True)


def later(delay, function):
    global timer
    timer = eTimer()
    timer.callback.append(function)
    timer.start(delay, True)


def logFailure(text, trace=True):
    with open(join(SHOTS_DIR, "failures.log"), "a") as failuresLog:
        failuresLog.write(f"{text}\n")
        if trace:
            print_exc(file=failuresLog)
        failuresLog.write("\n")


def isIdle(session):
    return session.current_dialog in (None, InfoBar.instance)


def displaySkinScreen(summary):
    names = summary.skinName if isinstance(summary.skinName, list) else [summary.skinName]
    return next((x for x in names if "/display/" in skin.domScreens.get(x, (None, ""))[1]), "")


def takeShot(session, name, results):
    summary = session.summary
    try:
        eDBoxLCD.getInstance().dumpLCD(True)
        if not exists(LCD_DUMP):
            raise RuntimeError("dumpLCD did not write a picture, is ENIGMA_FAKE_LCD set?")
        replace(LCD_DUMP, join(SHOTS_DIR, f"{name}.png"))
    except Exception:
        logFailure(f"Failed to save the display of '{name}':")
        return
    results[name] = {
        "file": f"{name}.png",
        "screen": session.current_dialog.__class__.__name__ if session.current_dialog else "",
        "summary": summary.__class__.__name__ if summary else "",
        "skin": displaySkinScreen(summary) if summary else "",
    }


def closeTop(session):
    dialog = session.current_dialog
    if dialog is InfoBar.instance.servicelist:
        dialog.cancel()
    elif dialog.__class__.__name__ == "Standby":
        dialog.Power()
    else:
        try:
            dialog.close()
        except TypeError:
            dialog.close(None)


def healSession(session):
    # A screen that raised in __init__ leaves the stack in a state where
    # session.open() refuses to work, see ScreenshotTour for the details.
    while session.dialog_stack and not session.in_exec:
        session.popCurrent()


def finish(results):
    with open(join(SHOTS_DIR, "summary.json"), "w") as summaryFile:
        dump(results, summaryFile, indent=1)
    open(DONE_FILE, "w").close()


def runSteps(session, remaining, results, attempts=0):
    if not isIdle(session):  # Close what the last step left open, the MessageBox of a screen included.
        if attempts < 5:
            # No healSession() here: after close() in_exec is False until processDelay()
            # has run, healSession() would pop the closing screen too early.
            if session.in_exec:
                try:
                    closeTop(session)
                except Exception:
                    logFailure(f"Failed to close '{session.current_dialog.__class__.__name__}':")
            later(CLOSE_DELAY, lambda: runSteps(session, remaining, results, attempts + 1))
            return
        logFailure(f"Giving up to close '{session.current_dialog.__class__.__name__}'.", trace=False)
        healSession(session)
    if not remaining:
        finish(results)
        return
    name, opener = remaining.pop(0)
    if opener:
        try:
            opener(session)
        except Exception:
            logFailure(f"Failed to open '{name}':")
            healSession(session)
            later(CLOSE_DELAY, lambda: runSteps(session, remaining, results))
            return

    def afterRender():
        if opener and isIdle(session):
            logFailure(f"'{name}' opened no screen.", trace=False)
        else:
            takeShot(session, name, results)
        runSteps(session, remaining, results)

    later(RENDER_DELAY, afterRender)
