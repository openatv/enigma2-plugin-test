# enigma2-testenv

Runs enigma2 from the `enigma2-testenv` image under Xvfb and checks the log for errors.

## Plugins

- `ScreenshotTour` opens the setup and menu screens and takes a screenshot of each.
- `SkinWidgetShots` waits for the tour, then draws every skin widget example from
  `Plugins/Extensions/SkinWidgetShots/examples.py` as its own screen and saves a cropped
  screenshot to `/tmp/widgetshots`.
- `DisplayShots` opens screens with a display summary and saves a screenshot of the front
  display for each of them, together with `summary.json` naming the display skin screen
  that was used. `scripts/displayshots.sh <displayNNN> <enigma2-display-skins> <out>` runs
  it once for every display skin of one resolution. Needs the `enigma2-testenv` image,
  which builds enigma2 with `--with-fakelcd`.

- `DemoData` fills the test environment with demo data when `ENIGMA_DEMO_DATA=1` is set:
  13 made-up channels in a TV and a radio bouquet, picons, EPG from yesterday to seven days
  ahead (built from the current time on every start), timers and recordings. The demo
  channels play without a tuner: a fake playable service gives the skins name, EPG,
  video, CA and tuner data. It overwrites lamedb, bouquets and timers.xml, so never
  enable it on a real box.

## GitHub Pages

`site/build.py` builds the skin widget help page from `examples.py` and the screenshots.
On every push to `main` the workflow deploys it to GitHub Pages, together with `tour.html`
showing the ScreenshotTour screenshots and `display.html` showing the DisplayShots
screenshots of all display skins. Examples without a screenshot are drawn by the
browser from their XML.

Build it locally (browser previews only):

    python3 site/build.py --out /tmp/site

To add an example, add an entry to `examples.py`. Pages must be enabled once in the
repository settings with "GitHub Actions" as source.
