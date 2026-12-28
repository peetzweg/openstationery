# Peetzweg Stationery

[Browse the 2027 calendar collection](https://peetzweg.github.io/stationery-studio/) · [Open the specimen book](docs/2027-specimens.pdf) · [See the writing tests](docs/in-use.pdf)

A collection of 56 annual calendars and 54 monthly sets. Choose a paper size, pick an ink, or enter your own hex color. The browser generates the PDF or SVG on your device.

- **Write-in** shows 28 planners with handwriting and typed examples. Download the blank editable PDF to enter your own dates.
- **Off duty** explores wide weekends, month flags, folded weekly rows and playful display lettering.
- **Single ink** includes eight presets with [A4](docs/inks-a4.pdf) and [Letter](docs/inks-letter.pdf) print proofs.
- **Archive** includes an additional 118 earlier Typst templates and studies at their native sizes and on standard paper.

## Run locally

Open `docs/index.html` in a browser. The gallery, sample layers, paper sizes and downloads work without a server. The published files use relative paths for GitHub Pages and custom domains.

## Development

The [production guide](edition27/README.md) covers the vector renderer, forms, print specifications and requirements. Art lives in [edition27/series](edition27/series). The [drawing guide](edition27/brief.md) explains how to add a series. Browser code is under [edition27/browser](edition27/browser).

Use Python 3.14, Node with npm, Typst and librsvg. Chrome is needed for the browser checks. Set `CHROME` to an installed Chromium executable if needed.

```sh
make test             # smoke-test the checked-in site
make edition27        # rebuild the offline press library and compact site
make edition27-check  # verify PDF geometry, fields, SVGs and archives
make site             # refresh docs/ from the press library
```

The previous Typst archive is a rendered snapshot in `docs/archive/`. The standalone build reads that snapshot directly. The generated full-size production library stays outside version control.

GitHub Pages serves `docs/` from `main`. For a subdomain, set it in the repository’s Pages settings first, then point its DNS CNAME to `peetzweg.github.io`. See [GitHub's custom domain instructions](https://docs.github.com/en/pages/configuring-a-custom-domain-for-your-github-pages-site/managing-a-custom-domain-for-your-github-pages-site).

[Type credits](docs/fonts.txt) and [browser library licenses](docs/credits.txt) accompany the site. The drawing fonts include their respective licenses alongside the font files.
