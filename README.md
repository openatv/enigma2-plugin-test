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

`site/build.py` builds the skin widget help page from `examples.py` and the screenshots,
together with `tour.html` showing the ScreenshotTour screenshots and the display skin pages
from `site/display.py`:

- `display/index.html` lists all resolutions with links to every skin.
- `display/<res>/index.html` shows every skin of one resolution with a preview and counts.
- `display/<res>/compare.html` shows every screen side by side for all skins.
- `display/<res>/<skin>.html` shows all screenshots of one skin, the display skin screen
  used for each of them and the failures.

Examples without a screenshot are drawn by the browser from their XML.

Workflows:

- `test.yml` (Test) runs the plugins and the ScreenshotTour and SkinWidgetShots screenshots.
- `display96.yml` … `display800.yml` (Display NNN) each take the screenshots of every display
  skin of one resolution from the `openATV` branch of
  [enigma2-display-skins](https://github.com/oe-alliance/enigma2-display-skins/tree/openATV).
  They all call the reusable `display-skins.yml`. Start one by hand with "Run workflow" to
  test a single resolution.
- On `main` each of them replaces only its own asset (`tour.zip`, `display<NNN>.zip`) in the
  `screenshots` release, see `scripts/release-upload.sh`. The workflows run independently,
  the release always holds the newest result of every workflow and adds no commits.
- `pages.yml` (Pages) runs whenever one of them finished on `main`, downloads all assets of
  the `screenshots` release and deploys the site.

Build it locally (browser previews only):

    python3 site/build.py --out /tmp/site

To add an example, add an entry to `examples.py`. Pages must be enabled once in the
repository settings with "GitHub Actions" as source.
