# Plays the demo channels without a tuner. Navigation.pnav gets wrapped: for a
# demo channel no real service is started, Python gets a fake playable service
# instead and the usual iPlayableService events are sent. Everything else goes
# to the real pNavigation.

from enigma import eEPGCache, eServiceCenter, eServiceReference, eTimer, iFrontendInformation, iPlayableService, iServiceInformation

from .writers import isDemoRef

SIGNAL = {
    "tuner_state": "LOCKED",
    "tuner_locked": 1,
    "tuner_synced": 1,
    "tuner_signal_quality": 52428,
    "tuner_signal_quality_db": 1250,
    "tuner_signal_power": 49152,
    "tuner_bit_error_rate": 0,
}
FRONTEND_INFO = {
    iFrontendInformation.signalQuality: SIGNAL["tuner_signal_quality"],
    iFrontendInformation.signalQualitydB: SIGNAL["tuner_signal_quality_db"],
    iFrontendInformation.signalPower: SIGNAL["tuner_signal_power"],
    iFrontendInformation.bitErrorRate: 0,
    iFrontendInformation.lockState: 1,
    iFrontendInformation.syncState: 1,
    iFrontendInformation.frontendNumber: 0,
}
SERVICE_INFO = {
    iServiceInformation.sVideoWidth: 1920,
    iServiceInformation.sVideoHeight: 1080,
    iServiceInformation.sAspect: 3,  # 16:9
    iServiceInformation.sFrameRate: 50000,
    iServiceInformation.sProgressive: 0,
    iServiceInformation.sIsCrypted: 1,
    iServiceInformation.sVideoPID: 0x100,
    iServiceInformation.sAudioPID: 0x101,
    iServiceInformation.sTXTPID: 0x102,
    iServiceInformation.sPMTPID: 0x80,
    iServiceInformation.sPCRPID: 0x100,
    iServiceInformation.sVideoType: 1,  # H.264
}
CAIDS = [0x1702, 0x0D95]


def nothing(*args, **kwargs):
    return None


class Unsupported:
    # Every interface the demo does not offer (seek, audioTracks, subtitle, ...) returns None.
    def __getattr__(self, name):
        if name.startswith("__"):
            raise AttributeError(name)
        return nothing


class DemoInfo(Unsupported):
    def __init__(self, ref):
        self.ref = ref
        self.static = eServiceCenter.getInstance().info(ref)

    def getName(self):
        return self.static.getName(self.ref) if self.static else ""

    def getEvent(self, nowOrNext):
        return eEPGCache.getInstance().lookupEventTime(self.ref, -1, nowOrNext)

    def getInfo(self, what):
        if what == iServiceInformation.sSID:
            return self.ref.getUnsignedData(1)
        if what == iServiceInformation.sTSID:
            return self.ref.getUnsignedData(2)
        if what == iServiceInformation.sONID:
            return self.ref.getUnsignedData(3)
        if what == iServiceInformation.sNamespace:
            return self.ref.getUnsignedData(4)
        return SERVICE_INFO.get(what, -1)

    def getInfoString(self, what):
        if what == iServiceInformation.sServiceref:
            return self.ref.toString()
        if what == iServiceInformation.sProvider:
            return self.static.getInfoString(self.ref, what) if self.static else ""
        return ""

    def getInfoObject(self, what):
        if what == iServiceInformation.sCAIDs:
            return CAIDS
        if what == iServiceInformation.sTransponderData:
            return self.static.getInfoObject(self.ref, what) if self.static else {}
        return None


class DemoFrontendInfo(Unsupported):
    def __init__(self, info):
        self.info = info

    def getFrontendInfo(self, what):
        return FRONTEND_INFO.get(what, 0)

    def getFrontendData(self):
        return {"tuner_number": 0, "slot_number": 0, "tuner_type": "DVB-S"}

    def getFrontendStatus(self):
        return dict(SIGNAL)

    def getTransponderData(self, original=False):
        return self.info.getInfoObject(iServiceInformation.sTransponderData) or {}

    def getAll(self, original=False):
        return {**self.getFrontendData(), **self.getFrontendStatus(), **self.getTransponderData(original)}


class DemoService(Unsupported):
    def __init__(self, ref):
        self.ref = eServiceReference(ref)
        self.serviceInfo = DemoInfo(self.ref)
        self.feInfo = DemoFrontendInfo(self.serviceInfo)

    def info(self):
        return self.serviceInfo

    def frontendInfo(self):
        return self.feInfo


class DemoPlayer:
    def __init__(self, pnav, navigation):
        self.pnav = pnav
        self.navigation = navigation
        self.service = None
        self.timer = eTimer()
        self.timer.callback.append(self.sendInfoEvents)

    def __getattr__(self, name):
        return getattr(self.pnav, name)

    def playService(self, ref):
        if not isDemoRef(ref.toString()):
            self.endDemo()
            return self.pnav.playService(ref)
        self.endDemo()
        self.pnav.stopService()
        self.service = DemoService(ref.toString())
        self.navigation.dispatchEvent(iPlayableService.evStart)
        self.timer.start(300, True)  # A real service also reports its info a moment later.
        return 0

    def sendInfoEvents(self):
        if self.service:
            for event in (iPlayableService.evTunedIn, iPlayableService.evUpdatedInfo, iPlayableService.evUpdatedEventInfo, iPlayableService.evVideoSizeChanged):
                self.navigation.dispatchEvent(event)

    def endDemo(self):
        if self.service:
            self.timer.stop()
            self.service = None
            self.navigation.dispatchEvent(iPlayableService.evEnd)

    def stopService(self):
        if self.service:
            self.endDemo()
            return 0
        return self.pnav.stopService()

    def getCurrentService(self):
        return self.service or self.pnav.getCurrentService()


def patchNavigation():
    from Navigation import Navigation

    originalInit = Navigation.__init__

    def init(self, *args, **kwargs):
        originalInit(self, *args, **kwargs)
        self.pnav = DemoPlayer(self.pnav, self)

    Navigation.__init__ = init
