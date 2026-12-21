# Builds the demo files: lamedb, bouquets, timers, recordings, picons and EPG events.
# Everything that depends on the time is relative to now, so the data never gets old.

from os import makedirs
from os.path import join
from random import Random
from struct import pack
from time import localtime, mktime, time
from zlib import compress, crc32

from .channels import CHANNELS, DESCRIPTION, GENRES, NAMESPACE, ONID, PROVIDER, TRANSPONDERS

ENIGMA_DIR = "/etc/enigma2"
MOVIE_DIR = "/media/hdd/movie"
PICON_DIR = "/usr/share/enigma2/picon"
TV_BOUQUET = "userbouquet.demo.tv"
RADIO_BOUQUET = "userbouquet.demo.radio"
EPG_DAYS_BACK = 1
EPG_DAYS = 7

# 5x7 glyphs for the picon labels.
FONT = {
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00010", "00100", "01000", "11111"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
}


def serviceRef(sid, tsid, serviceType):
    return f"1:0:{serviceType:X}:{sid:X}:{tsid:X}:{ONID:X}:{NAMESPACE:X}:0:0:0:"


def demoRefs(radio=False):
    return [serviceRef(x[0], x[1], x[2]) for x in CHANNELS if (x[2] == 2) == radio]


def isDemoRef(refString):
    fields = refString.split(":")
    return len(fields) > 6 and fields[0] == "1" and fields[5].upper() == f"{ONID:X}"


def writeText(fileName, text):
    with open(fileName, "w", encoding="utf-8") as file:
        file.write(text)


def writeLamedb():
    lines = ["eDVB services /4/", "transponders"]
    for tsid, data in TRANSPONDERS.items():
        lines += [f"{NAMESPACE:08x}:{tsid:04x}:{ONID:04x}", f"\t{data}", "/"]
    lines += ["end", "services"]
    for sid, tsid, serviceType, name, *x in CHANNELS:
        lines += [f"{sid:04x}:{NAMESPACE:08x}:{tsid:04x}:{ONID:04x}:{serviceType}:0:0", name, f"p:{PROVIDER}"]
    lines += ["end", "Have a lot of bugs!", ""]
    writeText(join(ENIGMA_DIR, "lamedb"), "\n".join(lines))


def writeBouquets():
    for kind, bouquet, name, radio in (("tv", TV_BOUQUET, "Demo TV", False), ("radio", RADIO_BOUQUET, "Demo Radio", True)):
        services = "".join(f"#SERVICE {x}\n" for x in demoRefs(radio))
        writeText(join(ENIGMA_DIR, bouquet), f"#NAME {name}\n{services}")
        writeText(join(ENIGMA_DIR, f"bouquets.{kind}"), f"#NAME Bouquets ({kind.upper()})\n#SERVICE 1:7:{2 if radio else 1}:0:0:0:0:0:0:0:FROM BOUQUET \"{bouquet}\" ORDER BY bouquet\n")


def bouquetRoot(radio=False):
    kind = "radio" if radio else "tv"
    bouquet = RADIO_BOUQUET if radio else TV_BOUQUET
    serviceType = 2 if radio else 1
    return f"1:7:{serviceType}:0:0:0:0:0:0:0:FROM BOUQUET \"bouquets.{kind}\" ORDER BY bouquet;1:7:{serviceType}:0:0:0:0:0:0:0:FROM BOUQUET \"{bouquet}\" ORDER BY bouquet;"


def writeTimers():
    now = int(time())
    refs = demoRefs()
    timers = [
        (now + 3600, 5400, refs[2], "The Last Lighthouse", "Feature film", 0, 0),
        (now + 86400, 2700, refs[3], "City Detectives", "Series", 127, 0),  # Repeated every day.
        (now + 2 * 86400, 7200, refs[1], "Football Live", "Sport", 0, 0),
        (now + 1800, 60, refs[0], "Evening News", "Zap timer", 0, 1),
        (now - 86400, 3600, refs[4], "Wild Planet", "Finished timer", 0, 0),
    ]
    entries = "".join(f'\t<timer begin="{begin}" end="{begin + duration}" serviceref="{ref}" repeated="{repeated}" name="{name}" description="{description}" afterevent="auto" eit="0" disabled="0" justplay="{justplay}" always_zap="0" descramble="1" record_ecm="0" isAutoTimer="0" />\n' for begin, duration, ref, name, description, repeated, justplay in timers)
    writeText(join(ENIGMA_DIR, "timers.xml"), f'<?xml version="1.0" ?>\n<timers>\n{entries}</timers>\n')


def writeMovies():
    makedirs(MOVIE_DIR, exist_ok=True)
    now = int(time())
    refs = demoRefs()
    packet = b"\x47\x1f\xff\x10" + b"\xff" * 184  # MPEG-TS null packet.
    movies = [
        ("20261201 2015 - Movie Max HD - The Last Lighthouse", refs[2], "The Last Lighthouse", "Feature film, USA 2021", 6300, 0.4),
        ("20261205 2100 - Series Plus HD - City Detectives", refs[3], "City Detectives", "Series, season 2, episode 5", 2700, 1.0),
        ("20261210 1800 - News 24 HD - Evening News", refs[0], "Evening News", "News", 1800, 0.0),
        ("20261212 2200 - Doku World HD - History of Flight", refs[4], "History of Flight: From the First Glider to the Modern Jet Airliner", "Documentary, 2019", 5400, 0.75),
    ]
    for index, (baseName, ref, name, description, length, played) in enumerate(movies):
        base = join(MOVIE_DIR, baseName)
        with open(f"{base}.ts", "wb") as file:
            file.write(packet * 100)
        writeText(f"{base}.ts.meta", f"{ref}\n{name}\n{description}\n{now - (index + 1) * 86400}\n\n{length * 90000}\n{len(packet) * 100}\n")
        if played:
            with open(f"{base}.ts.cuts", "wb") as file:
                file.write(pack(">QI", int(length * played * 90000), 3))  # Type 3 = last play position.


def pngChunk(kind, data):
    return pack(">I", len(data)) + kind + data + pack(">I", crc32(kind + data))


def writePicon(fileName, label, color, width=220, height=132):
    background = bytes(((color >> 16) & 0xFF, (color >> 8) & 0xFF, color & 0xFF))
    pixels = [[background] * width for x in range(height)]
    scale = min(width // (len(label) * 6 + 1), height // 9)
    left = (width - (len(label) * 6 - 1) * scale) // 2
    top = (height - 7 * scale) // 2
    for index, char in enumerate(label):
        for row, bits in enumerate(FONT.get(char, ("11111",) * 7)):
            for column, bit in enumerate(bits):
                if bit == "1":
                    for y in range(top + row * scale, top + (row + 1) * scale):
                        for x in range(left + (index * 6 + column) * scale, left + (index * 6 + column + 1) * scale):
                            pixels[y][x] = b"\xff\xff\xff"
    raw = b"".join(b"\x00" + b"".join(x) for x in pixels)
    with open(fileName, "wb") as file:
        file.write(b"\x89PNG\r\n\x1a\n" + pngChunk(b"IHDR", pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)) + pngChunk(b"IDAT", compress(raw)) + pngChunk(b"IEND", b""))


def writePicons():
    makedirs(PICON_DIR, exist_ok=True)
    for sid, tsid, serviceType, name, genre, label, color in CHANNELS:
        fileName = "_".join(serviceRef(sid, tsid, serviceType).rstrip(":").split(":"))
        writePicon(join(PICON_DIR, f"{fileName}.png"), label, color)


def buildEvents(channel):
    sid, tsid, serviceType, name, genre, label, color = channel
    contentType, durations, titles, shortPattern = GENRES[genre]
    rng = Random(sid)  # Same program every run, only the times move with the clock.
    today = localtime()
    start = int(mktime((today.tm_year, today.tm_mon, today.tm_mday, 0, 0, 0, 0, 0, -1))) - EPG_DAYS_BACK * 86400
    end = start + (EPG_DAYS_BACK + EPG_DAYS) * 86400
    events = []
    eventId = 1
    while start < end:
        duration = rng.choice(durations) * 60
        values = {"year": rng.randint(1985, 2026), "season": rng.randint(1, 9), "episode": rng.randint(1, 24)}
        rating = [("DEU", rng.choice((0, 3, 9, 13)))] if genre == "movie" else []
        events.append((start, duration, rng.choice(titles), shortPattern.format(**values), DESCRIPTION.format(**values), contentType, eventId, rating))
        start += duration
        eventId += 1
    return serviceRef(sid, tsid, serviceType), events


def importEpg():
    from enigma import eEPGCache

    epgCache = eEPGCache.getInstance()
    for channel in CHANNELS:
        ref, events = buildEvents(channel)
        epgCache.importEvents([ref], events)
    return len(CHANNELS)
