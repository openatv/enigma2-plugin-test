# enigma2-testenv

Runs enigma2 from the `enigma2-testenv` image under Xvfb and checks the log for errors.

## Plugins

- `ScreenshotTour` opens the setup and menu screens and takes a screenshot of each.
- `SkinWidgetShots` waits for the tour, then draws every skin widget example from
  `Plugins/Extensions/SkinWidgetShots/examples.py` as its own screen and saves a cropped
  screenshot to `/tmp/widgetshots`.

## GitHub Pages

`site/build.py` builds the skin widget help page from `examples.py` and the screenshots.
On every push to `main` the workflow deploys it to GitHub Pages, together with `tour.html`
showing the ScreenshotTour screenshots. Examples without a screenshot are drawn by the
browser from their XML.

Build it locally (browser previews only):

    python3 site/build.py --out /tmp/site

To add an example, add an entry to `examples.py`. Pages must be enabled once in the
repository settings with "GitHub Actions" as source.
