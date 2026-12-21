# The demo channels and the texts the EPG is built from. All names are made up.

ONID = 0xDE00
NAMESPACE = 0x00C00000  # 19.2E

# tsid: lamedb transponder line (DVB-S2 and DVB-S).
TRANSPONDERS = {
    0xDE01: "s 11494000:22000000:0:2:192:2:0:1:2:0:2",
    0xDE02: "s 12188000:27500000:0:3:192:2:0",
}

# (sid, tsid, service type, name, genre, picon label, picon color)
# Service type 25 = HD, 1 = SD, 2 = radio.
CHANNELS = [
    (0x0101, 0xDE01, 25, "News 24 HD", "news", "N24", 0xB71C1C),
    (0x0102, 0xDE01, 25, "Sport One HD", "sport", "S1", 0x1B5E20),
    (0x0103, 0xDE01, 25, "Movie Max HD", "movie", "MM", 0x4A148C),
    (0x0104, 0xDE01, 25, "Series Plus HD", "series", "SP", 0x0D47A1),
    (0x0105, 0xDE01, 25, "Doku World HD", "docu", "DW", 0xE65100),
    (0x0201, 0xDE02, 1, "Kids TV", "kids", "KTV", 0xF9A825),
    (0x0202, 0xDE02, 1, "Music Live", "music", "ML", 0xAD1457),
    (0x0203, 0xDE02, 1, "Regional TV", "news", "RTV", 0x00695C),
    (0x0204, 0xDE02, 1, "Cinema Classic", "movie", "CC", 0x3E2723),
    (0x0205, 0xDE02, 1, "Weather Now", "weather", "WN", 0x0277BD),
    (0x0206, 0xDE02, 1, "Entertainment Channel With A Very Long Name HD", "series", "ECL", 0x455A64),
    (0x0301, 0xDE02, 2, "Radio Pop", "radio", "POP", 0x6A1B9A),
    (0x0302, 0xDE02, 2, "Radio Classic", "radio", "RC", 0x37474F),
]

PROVIDER = "Demo Media"

# genre: (DVB content type, durations in minutes, titles, short description pattern)
GENRES = {
    "news": (0x20, (15, 30, 30, 60), ("Morning News", "News at Noon", "Evening News", "Late News", "Business Report", "World Today", "Press Conference", "The Big Interview: Politics, Economy and Everything in Between"), "News, {year}"),
    "sport": (0x40, (60, 90, 120, 30), ("Football Live", "Tennis Open: Quarter Final", "Motor Sport Highlights", "Sport Today", "Basketball League", "Cycling: Mountain Stage", "Sport Report Weekend Special With All Results"), "Sport, live"),
    "movie": (0x10, (90, 105, 120, 135), ("The Last Lighthouse", "Midnight Express Train", "A Summer in Paris", "Galaxy Rangers", "The Silent Witness", "Desert Storm Rising", "The Incredibly Long Title of a Movie That Never Ends"), "Feature film, USA {year}"),
    "series": (0x15, (25, 45, 45, 60), ("Hospital Hearts", "City Detectives", "The Family Next Door", "Space Station Seven", "Courtroom", "Kitchen Battles"), "Series, season {season}, episode {episode}"),
    "docu": (0x90, (45, 60, 90), ("Wild Planet", "Ancient Empires", "Inside the Machine", "Ocean Deep", "Mega Structures", "History of Flight: From the First Glider to the Modern Jet Airliner"), "Documentary, {year}"),
    "kids": (0x50, (15, 25, 30), ("Little Explorers", "Robot Friends", "The Magic Forest", "Cartoon Time", "Learn With Max"), "Kids, episode {episode}"),
    "music": (0x60, (30, 60, 120), ("Top 40 Countdown", "Live in Concert", "Rock Classics", "Morning Hits", "Club Night"), "Music, {year}"),
    "weather": (0x20, (15, 30), ("Weather Forecast", "Travel Weather", "Weather Outlook: The Next Seven Days"), "Weather"),
    "radio": (0x60, (60, 120, 180), ("Morning Show", "Afternoon Hits", "Evening Concert", "Night Music", "Request Hour"), "Radio, {year}"),
}

DESCRIPTION = (
    "This is demo EPG data for the enigma2 test environment. "
    "The text is long enough to show scrolling and line breaks in skins. "
    "Episode {episode} of season {season}, first shown in {year}. "
    "With demo actors and a demo crew, produced for screenshot tests."
)
