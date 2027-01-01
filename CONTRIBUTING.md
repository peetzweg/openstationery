# Contribute a template

Start with a wall calendar for 2027. We accept an annual sheet or a complete January–December set. For stationery beyond calendars, see the [issue index](WISHLIST.md) and [open work](https://github.com/peetzweg/openstationery/issues).

## License your contribution

Contribute only material you are authorised to share on these terms. You retain your copyright. By submitting a contribution, you agree to license the code under [MIT](LICENSE) and original template layouts and artwork under [CC BY 4.0](LICENSES/CC-BY-4.0.txt), including commercial reuse with attribution. This distinction applies even when drawing code and the design it renders live in the same source file.

Give the author name you want people to credit. Identify adaptations, earlier credits, third-party work and any required notices in your pull request. Fonts and libraries keep their own licenses. Document their provenance and verify that distribution and the intended uses are permitted.

## Discovery and translation

The [v1 protocol](PROTOCOL.md) explains the published catalog. Add optional keywords, related design IDs and print languages to the source manifest. Use [the pocket series](edition27/series/pocket.py) as a translation example. Keep the date and writing area coordinates independent of translations. Check every declared language on the longest labels and both week starts. Include proof images and flag any translation still awaiting a fluent reader. Search uses the template name, description, series, author, languages, format, styles and keywords. Use words people might type, including alternate names for the layout.

## Publication and sharing

Record the slug once in [releases.json](edition27/releases.json) under the first publication time in UTC, for example `2027-01-01T11:13:23Z`. Group templates released together. Keep the date when you revise a design so Newest reflects the first release.

Every template needs its own 1200 × 630 JPEG for Open Graph and Twitter. After the new plates have been built, run `make web`. The [card generator](edition27/browser/cards.mjs) uses the actual template art, title and format. Check the image at thumbnail size. Adapt the crop or background when the defining details are hard to see. Big year shows how to magnify a detail. Keep personal photos out of previews.

Include the generated catalog, permanent HTML page and `docs/cards/<slug>.jpg` with the change. Run `make check-sharing` to validate all source IDs against the catalog and check the sitemap, canonical URLs, distinct cards, dimensions and Twitter metadata. The PR workflow and Pages deployment both run this check.

## Add a series

Pick a module name such as `typewriter`. Add `edition27/series/typewriter.py` and `edition27/templates/typewriter.json`. The gallery discovers the pair automatically. For a variation in an existing series, add a design to its current files. Keep the existing slugs stable so links, stars and activity records survive.

```json
{
  "series": "Typewriter",
  "author": {"name": "Your display name", "url": "https://example.org"},
  "designs": {
    "typewriter-grid": {
      "styles": ["terminal", "typography", "planner"],
      "sunday": true,
      "languages": ["en"],
      "keywords": ["monospace", "agenda"],
      "related": ["linefeed", "longhand"]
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
