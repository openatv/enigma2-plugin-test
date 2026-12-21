# Fills the test environment with demo data: channels and bouquets, EPG for
# eight days around now, timers, recordings and picons. The demo channels
# "play" without a tuner, see service.py. No enigma2 C++ change is needed.
#
# Only active when ENIGMA_DEMO_DATA=1 is set, because it overwrites lamedb,
# bouquets and timers.xml in /etc/enigma2.

from os import environ
from traceback import print_exc

from Plugins.Plugin import PluginDescriptor

ACTIVE = environ.get("ENIGMA_DEMO_DATA") == "1"


def Plugins(**kwargs):
    if not ACTIVE:
        return []
    return [
        PluginDescriptor(name="DemoData", description="Demo channels, EPG and recordings for tests", where=PluginDescriptor.WHERE_AUTOSTART, fnc=autostart),
        PluginDescriptor(name="DemoData", description="Demo channels, EPG and recordings for tests", where=PluginDescriptor.WHERE_SESSIONSTART, fnc=sessionstart),
    ]


def autostart(reason, **kwargs):
    # Runs while the plugins load, before Navigation, timers and InfoBar exist.
    if reason != 0:
        return

    from enigma import eDVBDB

    from Components.config import config

    from .service import patchNavigation
    from .writers import bouquetRoot, demoRefs, writeBouquets, writeLamedb, writeMovies, writePicons, writeTimers

    try:
        writeLamedb()
        writeBouquets()
        writeTimers()
        writeMovies()
        writePicons()
        eDVBDB.getInstance().reloadServicelist()
        eDVBDB.getInstance().reloadBouquets()
        config.servicelist.lastmode.value = "tv"
        config.tv.lastroot.value = bouquetRoot()
        config.tv.lastservice.value = demoRefs()[0]
        config.radio.lastroot.value = bouquetRoot(radio=True)
        config.radio.lastservice.value = demoRefs(radio=True)[0]
        patchNavigation()
        print("[DemoData] Demo channels, timers, recordings and picons installed.")
    except Exception:
        print("[DemoData] Failed to install the demo data!")
        print_exc()


def sessionstart(reason, session=None, **kwargs):
    if reason != 0 or session is None:
        return

    from enigma import iPlayableService

    from .writers import importEpg

    try:
        print(f"[DemoData] EPG imported for {importEpg()} channels.")
        session.nav.dispatchEvent(iPlayableService.evUpdatedEventInfo)  # Let the InfoBar show the new events.
    except Exception:
        print("[DemoData] Failed to import the demo EPG!")
        print_exc()
