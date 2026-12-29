# Contribute a template

Start with a wall calendar for 2027. We accept an annual sheet or a complete January–December set. For stationery beyond calendars, see the [issue index](WISHLIST.md) and [open work](https://github.com/peetzweg/openstationery/issues).

## Add a series

Pick a module name such as `typewriter`. Add `edition27/series/typewriter.py` and `edition27/templates/typewriter.json`. The gallery discovers the pair automatically. For a variation in an existing series, add a design to its current files. Keep the existing slugs stable so links, stars and activity records survive.

```json
{
  "series": "Typewriter",
  "author": {"name": "Your display name", "url": "https://example.org"},
  "designs": {
    "typewriter-grid": {
      "styles": ["terminal", "typography", "planner"],
      "sunday": true
    }
  }
}
```

An author name is required and the HTTPS portfolio link is optional. Only submit details you want shown publicly. Give each slug one to four styles from [the vocabulary](edition27/manifest.py). Styles feed search, filters and recommendations. Set `sunday` to true when the layout also works Sunday first.

The Python file contains the title, category, orientation, palette and description for each slug, plus the drawing routine. Follow [the drawing interface](edition27/brief.md). The [photo layouts](edition27/series/darkroom.py) demonstrate both month and year grids. Use the calendar helpers for week starts. Register each date once with `c.day`. A writing area alone does not create fillable PDF controls. Those also need field geometry, registration and writing samples in [notes.py](edition27/notes.py).

## Proof the design

Use Python 3.14 and librsvg. Replace `typewriter` with your module name.

```sh
make preflight SERIES=typewriter
make proof SERIES=typewriter
build/e27env/bin/python edition27/build.py proof typewriter --month 5
```

Preflight checks the manifest, dates, distinct positions, label coverage, date margins and supported vector elements. Every month, ink and declared week start is exercised. Inspect the proofs in `build/proofs/`. Save the January proof before running May because the second command replaces it. To test imposed PDFs, install Typst and run the following.

```sh
build/e27env/bin/python edition27/build.py export typewriter
build/e27env/bin/python edition27/build.py check typewriter
```

## Review before merging

- A reader can find a month, weekday and weekend without learning a code. Show the start and end of months, including the sixth week in May and August.
- Verify title spacing, date order, line weights and contrast on paper. Use Carbon to test whether key distinctions survive without colour.
- For a planner, state the intended writing size and show a real or simulated note. For an art print, show the smallest size at which the dates remain readable.
- Include a phone-width preview and a print proof. Report what you tested and what remains untested. Keep example photos and unpublished notes out of the repository.
- Submit original work or document permission for contributed artwork, code and fonts. Keep drawing modules deterministic and local.

Submit the series files and proof images in the pull request discussion. Maintainers rebuild the published collection and review output before deployment. The landing selection is a separate editorial decision in [gallery.py](edition27/gallery.py). Accepted designs are available in All and through their permanent links.

## Maintainer release

Review new drawing code before running it. Run `make preflight`, then `make edition27` and `make site`. Run `make social` after the covers are current, followed by `make test` and `make test-worker`. Check the size and page count of each specimen volume. Commit generated gallery assets and the Worker allowlist together. Deploy the Worker and Pages following the [publishing notes](README.md#publishing). Check that a new download can be generated with sharing disabled.
