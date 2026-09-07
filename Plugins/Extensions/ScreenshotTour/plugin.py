from importlib import import_module
from os import makedirs, system
from os.path import join
from traceback import print_exc

from enigma import eTimer

from Components.config import config
from Components.SystemInfo import BoxInfo
from Plugins.Plugin import PluginDescriptor
from Screens.Menu import Menu, findMenu
from Screens.MessageBox import MessageBox
from Screens.Setup import Setup

SHOTS_DIR = "/tmp/shots"

MENU_KEYS = [
    "mainmenu", "information", "timermenu", "setup", "video_menu",
    "audio_menu", "rec", "system", "epg", "scan", "cam", "software_manager",
    "network", "extended", "shutdown",
]

# Dedicated Screens for settings that menu.xml opens via <screen module=.. screen=..>
# instead of <setup setupKey=..> (a plain Setup(setup=key) would crash on these:
# they build extra self.xxx attributes in their own __init__ before Setup.addItems()
# evaluates the setup.xml items). Deliberately excludes destructive/disruptive
# menu.xml <screen> entries: TryQuitMainloop (shutdown/reboot), FactoryReset,
# FlashManager, ImageBackup, SoftwareUpdate, ScriptRunner, MultiBootManager/
# KexecInit/ChkrootInit, PackageAction, tuner scan screens, SwapManager.
SCREEN_ALLOWLIST = [
    ("Information", "InformationDistribution"),
    ("Information", "InformationReceiver"),
    ("Information", "InformationPicture"),
    ("Information", "InformationTuner"),
    ("Information", "InformationStorage"),
    ("Information", "InformationMemory"),
    ("Information", "InformationNetwork"),
    ("Information", "InformationMultiBoot"),
    ("Information", "InformationStreaming"),
    ("Information", "InformationGeolocation"),
    ("Information", "InformationBuild"),
    ("Information", "InformationSystem"),
    ("Information", "InformationCommit"),
    ("Information", "InformationDebug"),
    ("Information", "InformationTranslation"),
    ("Information", "InformationService"),
    ("Timers", "RecordTimerOverview"),
    ("Timers", "SchedulerOverview"),
    ("CronTimer", "CronTimers"),
    ("SleepTimer", "SleepTimer"),
    ("MovieSelection", "MovieSelection"),
    ("PluginBrowser", "PluginBrowser"),
    ("OSDCalibration", "OSDCalibration"),
    ("VolumeControl", "VolumeAdjustSettings"),
    ("Playback", "PlaybackSettings"),
    ("Recording", "RecordingSettings"),
    ("Timeshift", "TimeshiftSettings"),
    ("SkinSelection", "SkinSelection"),
    ("Picon", "PiconSettings"),
    ("ButtonSetup", "ButtonSetup"),
    ("InputDeviceSetup", "InputDeviceSelection"),
    ("InputDeviceSetup", "KeyboardSelection"),
    ("LocaleSelection", None),
    ("HDMICEC", "HDMICECSetup"),
    ("Time", "Time"),
    ("ParentalControlSetup", "ParentalControlSetup"),
    ("Ci", "CiSelection"),
    ("OScamInfo", "OSCamInfo"),
    ("CCcamInfo", "CCcamInfoMain"),
    ("SoftcamSetup", "SoftcamSetup"),
    ("SoftcamSetup", "AutocamSetup"),
    ("SoftcamSetup", "CardserverSetup"),
    ("SoftcamSetup", "StreamRelaySetup"),
    ("NetworkSetup", "NetworkOverview"),
    ("NetworkSetup", "DNSSettings"),
    ("NetworkMounts", "NetworkMountsOverview"),
    ("NetworkServices", "NetworkPassword"),
    ("NetworkServices", "NetworkServicesSetup"),
    ("NetworkServices", "NetworkInadynSetup"),
    ("NetworkServices", "NetworkMiniDLNASetup"),
    ("NetworkServices", "NetworkuShareSetup"),
    ("NetworkServices", "NetworkNFSSetup"),
    ("NetworkServices", "NetworkSambaSetup"),
    ("NetworkServices", "NetworkZeroTierSetup"),
]

timer = None  # keeps the eTimer instance alive between callbacks


def Plugins(**kwargs):
    return [PluginDescriptor(name="ScreenshotTour", description="Take screenshots of setup and menu screens for CI", where=PluginDescriptor.WHERE_SESSIONSTART, fnc=autostart)]


def elementAllowed(element):
    requires = element.get("requires")
    if requires:
        if requires[0] == "!":
            if BoxInfo.getItem(requires[1:], False):
                return False
        elif not BoxInfo.getItem(requires, False):
            return False
    conditional = element.get("conditional")
    if conditional:
        try:
            if not eval(conditional):
                return False
        except Exception:
            return False
    return True


def collectSetupKeys(menuElement, keys, visited):
    if id(menuElement) in visited:
        return
    visited.add(id(menuElement))
    for child in menuElement:
        if child.tag == "menu" and elementAllowed(child):
            collectSetupKeys(child, keys, visited)
        elif child.tag == "item" and elementAllowed(child):
            for menuItem in child:
                if menuItem.tag == "setup":
                    setupKey = menuItem.get("setupKey")
                    if setupKey and setupKey not in keys:
                        keys.append(setupKey)
                    break


def setupKeysFromMenu():
    keys = []
    root = findMenu("mainmenu")
    if root is not None:
        collectSetupKeys(root, keys, set())
    return keys


def resolveScreenClass(moduleName, screenName):
    try:
        module = import_module(f"Screens.{moduleName}")
        return getattr(module, screenName or moduleName)
    except Exception:
        return None


def buildScreens():
    # Positional args everywhere: upstream itself always opens these screens
    # positionally (e.g. session.open(Setup, "Usage"), openWithCallback(cb,
    # Menu, menu)), never via keyword. Constructor parameter names (setup=,
    # parentMenu=, ...) are not stable across enigma2 versions/forks, so
    # keyword args are the fragile choice here, not the safe one.
    screens = [(f"setup_{key}", Setup, (key,), {}) for key in setupKeysFromMenu()]
    for moduleName, screenName in SCREEN_ALLOWLIST:
        cls = resolveScreenClass(moduleName, screenName)
        if cls is not None:
            screens.append((f"screen_{screenName or moduleName}", cls, (), {}))
    for key in MENU_KEYS:
        menu = findMenu(key)
        if menu is not None:
            screens.append((f"menu_{key}", Menu, (menu,), {}))
    return screens


def autostart(reason, session=None, **kwargs):
    global timer
    if reason == 0 and session is not None:
        makedirs(SHOTS_DIR, exist_ok=True)

        def startTour():
            runTour(session, buildScreens())

        timer = eTimer()
        timer.callback.append(startTour)
        timer.start(5000, True)


def healSession(session):
    # Session.open() refuses to open anything while dialog_stack is non-empty
    # and in_exec is False ("Modal open are allowed only from a screen which is
    # modal!"). That exact state is what's left behind whenever a screen raised
    # inside its own __init__: pushCurrent() already ran (pushing the previous
    # dialog and clearing in_exec) before the exception hit, so the matching
    # execBegin()/pop never happened. Left alone this blocks every later
    # session.open() call, forever. popCurrent() restores the previous dialog
    # and re-enters it (setting in_exec back to True), undoing exactly that.
    while session.dialog_stack and not session.in_exec:
        session.popCurrent()


def runTour(session, remaining):
    global timer
    if not remaining:
        open("/tmp/screenshot_tour_done", "w").close()
        return
    if session.in_exec and isinstance(session.current_dialog, MessageBox):
        # A screen's own exit path, or an unrelated background notification,
        # can pop a MessageBox on top of the tour. Dismiss it and wait a
        # mainloop tick before opening the next screen: session.close() just
        # (re-)starts the session's single shared one-shot delay_timer, so
        # closing this MessageBox and immediately opening the next screen
        # would race the two close events against that same timer instead of
        # letting this one's processDelay() actually run first.
        try:
            session.current_dialog.close(False)
        except Exception:
            pass
        timer = eTimer()
        timer.callback.append(lambda: runTour(session, remaining))
        timer.start(300, True)
        return
    healSession(session)
    name, cls, args, kwargs = remaining.pop(0)
    advanced = [False]

    def advanceOnce():
        if not advanced[0]:
            advanced[0] = True
            runTour(session, remaining)

    try:
        scr = session.openWithCallback(lambda *closeArgs: advanceOnce(), cls, *args, **kwargs)
    except Exception:
        # Log to a separate file, not stdout/enigma2.log: many screens are expected
        # to fail on a given enigma2 build (missing plugin, older/newer core API, ...)
        # and that must not look like a crash to the CI log's error grep.
        with open(join(SHOTS_DIR, "failures.log"), "a") as failuresLog:
            failuresLog.write(f"Failed to open screen '{name}':\n")
            print_exc(file=failuresLog)
            failuresLog.write("\n")
        healSession(session)
        advanceOnce()
        return

    def afterRender():
        system(f"import -window root {join(SHOTS_DIR, name)}.png")
        scr.close()
        # Watchdog: Screen.execBegin() only sets self.execing = True at the very
        # end, and bails out early (leaving it False forever) if the screen's own
        # component init changes session.current_dialog along the way. When that
        # happens, Screen.close() silently no-ops instead of calling
        # session.close() (never fires our openWithCallback callback), which
        # would hang the whole tour. Force progress if that callback doesn't
        # show up within a grace period.
        global timer
        timer = eTimer()
        timer.callback.append(lambda: (healSession(session), advanceOnce()))
        timer.start(3000, True)

    timer = eTimer()
    timer.callback.append(afterRender)
    timer.start(1500, True)
