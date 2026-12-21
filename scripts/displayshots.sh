#!/bin/bash
# Runs enigma2 once for every display skin of one resolution and lets the
# DisplayShots plugin take the display screenshots.
#
# Usage: scripts/displayshots.sh <displayNNN> <enigma2-display-skins checkout> <output dir>
# Result: <output dir>/<skin>/*.png, summary.json and failures.log, plus <skin>.log
# and info.json.

set -u

RES="$1"
SKINS="$2/skins/$RES"
OUT="$3"
DISPLAY_DIR=/usr/share/enigma2/display
SETTINGS=/etc/enigma2/settings
DONE_FILE=/tmp/displayshots_done

# All sizes as 32 bpp, the screenshots then show the skin colors also for
# displays that are black and white on the box.
case "$RES" in
	display96) SIZE=96x64x32 ;;
	display128) SIZE=128x32x32 ;;
	display140) SIZE=140x32x32 ;;
	display220) SIZE=220x176x32 ;;
	display255) SIZE=256x64x32 ;;  # The skins are 256 pixels wide.
	display390) SIZE=390x240x32 ;;
	display400) SIZE=400x240x32 ;;
	display480) SIZE=480x320x32 ;;
	display720) SIZE=720x576x32 ;;
	display800) SIZE=800x480x32 ;;
	*) echo "Unknown display folder '$RES'"; exit 1 ;;
esac

if [ ! -d "$SKINS" ]; then
	echo "Missing skin folder '$SKINS'"
	exit 1
fi

mkdir -p "$DISPLAY_DIR" "$OUT" /dev/input
# The skins use absolute paths like /usr/share/enigma2/display/<skin>/record.png.
cp -r "$SKINS"/*/ "$DISPLAY_DIR"/
cp "$SETTINGS" "$SETTINGS.orig"

for skinDir in "$SKINS"/*/; do
	name=$(basename "$skinDir")
	[ -f "$skinDir/skin_display.xml" ] || continue
	echo "==== $RES / $name ($SIZE) ===="
	cp "$SETTINGS.orig" "$SETTINGS"
	printf '\nconfig.skin.display_skin=%s/skin_display.xml\n' "$name" >> "$SETTINGS"
	rm -f "$DONE_FILE" /tmp/lcd.png

	ENIGMA_DEMO_DATA=1 ENIGMA_FAKE_LCD="$SIZE" DISPLAYSHOTS_DIR="$OUT/$name" ENIGMA_DEBUG_LVL=4 enigma2 > "$OUT/$name.log" 2>&1 &
	pid=$!
	for _ in $(seq 1 120); do
		[ -f "$DONE_FILE" ] && break
		kill -0 "$pid" 2>/dev/null || break
		sleep 1
	done
	if [ -f "$DONE_FILE" ]; then
		echo "Done: $(ls "$OUT/$name"/*.png 2>/dev/null | wc -l) screenshots"
	else
		echo "Not finished, see $OUT/$name.log"
	fi

	kill "$pid" 2>/dev/null
	for _ in $(seq 1 10); do
		kill -0 "$pid" 2>/dev/null || break
		sleep 1
	done
	kill -9 "$pid" 2>/dev/null
	wait "$pid" 2>/dev/null
done

cp "$SETTINGS.orig" "$SETTINGS"

# Shown on the pages: when the screenshots were taken and from which skin commit.
printf '{"built": "%s", "skins": "%s"}\n' "$(date -u '+%Y-%m-%d %H:%M UTC')" "$(git -C "$2" rev-parse HEAD 2>/dev/null)" > "$OUT/info.json"
