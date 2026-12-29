# Open Stationery

[Browse the 2027 calendar collection](https://openstationery.pages.dev/) · [Annual specimens](docs/2027-annual.pdf) · [Monthly specimens](docs/2027-monthly.pdf) · [A5 sampler](docs/2027-notebooks.pdf) · [See the writing tests](docs/in-use.pdf)

A collection of 58 annual calendars and 60 monthly sets. Choose a paper size, pick an ink, or enter your own hex color. The browser generates the PDF or SVG on your device.

- **Print language** filters the collection by the wording printed on the sheet. Try [Korean Sidenote](https://openstationery.pages.dev/calendars/sidenote/#design=sidenote&lang=ko) or [Simplified Chinese Reservoir](https://openstationery.pages.dev/calendars/reservoir/#design=reservoir&lang=zh-Hans). The site interface is in English.
- **Picks** opens the reviewed selection. All shows the entire catalogue. Filter by style, author or series.
- **Photos** turns your images into one of ten vector print treatments on this device. Try [Silverprint](https://openstationery.pages.dev/calendars/silverprint/) or [Contact strip](https://openstationery.pages.dev/calendars/contact-strip/).
- **Terminal** uses IBM Plex Mono, character shading and weekend strips. Start with [Linefeed](https://openstationery.pages.dev/calendars/linefeed/).
- **Write-in** shows 31 planners with handwriting and typed examples. Download the blank editable PDF to enter your own dates.
- **[A5 notebooks](https://openstationery.pages.dev/#notebooks)** includes Longhand, Sidenote and Rest days. Each month has a separate notes field. Choose a month and paper size to see the smallest day box and the notes area in millimetres.
- **Off duty** explores wide weekends, month flags, folded weekly rows and playful display lettering.
- **Single ink** includes eight presets with [A4](docs/inks-a4.pdf) and [Letter](docs/inks-letter.pdf) print proofs.
- **Archive** includes an additional 118 earlier Typst templates and studies at their native sizes and on standard paper.

## Position and print photos

Drag the photograph directly on the sheet. Use the wheel, pinch with two fingers or adjust Photo zoom. At 100% one edge already fits the frame. Zoom in to move in both directions. **Close-up** enlarges the selected frame for fine positioning. **Sheet** lets you pan and zoom the calendar without changing the crop. Double-tap to magnify and use Fit to reset. The preview also supports +, −, 0 and the arrow keys.

Use **Compare all 10 filters** to see your own crop in the selected ink. Try engraving for a portrait, crosshatch for architectural lines or error diffusion for gradients. Use coarse detail on small sheets and check fine marks on a physical proof. The filter, detail and negative settings apply to all frames. Each frame has its own rotation, density and crop.

The browser decodes photos in memory and generates opaque vector paths. Exported files contain the visible print, with no embedded source photo, filename or camera metadata. Photo templates never report to the live feed. The site still fetches static calendar artwork as you browse and export. Use a local copy of the site for fully offline access.

## Explore

Each design has six related calendars selected by layout, use, typography, colour and hand-picked pairings. Try [Blueprint 21](https://openstationery.pages.dev/calendars/blueprint-21/) to start. Following a recommendation keeps compatible ink, month, size and week settings. The edition link includes your changes.

Star an open design to keep the current sheet, paper, ink, week and photo adjustments. Choose **Update saved settings** to replace them. Photos and text entered in a PDF stay out of the list. Stars live in this browser and sync between tabs. Open **Saved** to transfer a shortlist as a text file between devices or domains. The main collection and Typst archive have separate shortlists.

The [Print room](https://openstationery.pages.dev/#live) shows the latest 16 shared downloads, the all-time design ranking and the ten most popular configurations. Select a row to reopen a design. The gallery bar also shows recent prints on wide screens after your first visit to the Print room.

For other templates, the public setting next to the download buttons starts checked on the published sites. Uncheck it to keep your selections private. The choice persists locally. Global Privacy Control and Do Not Track turn sharing off. An event records only the design, ink, paper, week start, weekend treatment, file type and individual sheet when relevant. The Worker timestamps shared downloads. Favourites, form contents and files stay on the device. Counts measure initiated downloads and may include repeats.

[Collection film](docs/stationery-2027.mp4) · [Social cover](docs/stationery-2027.png) · [Support the project on Ko-fi](https://ko-fi.com/peetzweg)

## Run locally

Open `docs/index.html` in a browser. The gallery, sample layers, paper sizes and downloads work without a server. The published files use relative paths for GitHub Pages and custom domains.

## Contributing

[Read the v1 template protocol](PROTOCOL.md) or [download the catalog](docs/templates.json). [Add a series](CONTRIBUTING.md) or explore the [issue index](WISHLIST.md). [Launch notes](LAUNCH.md) cover naming, competition and traffic limits.

## Development

The [production guide](edition27/README.md) covers the vector renderer, forms, print specifications and requirements. Art lives in [edition27/series](edition27/series). The [drawing guide](edition27/brief.md) explains how to add a series. Browser code is under [edition27/browser](edition27/browser).

Use Python 3.14, Node with npm, Typst and librsvg. Chrome is needed for the browser checks. Set `CHROME` to an installed Chromium executable if needed.

```sh
make test             # exercise the site, recommendations, mock feed and social metadata
make test-worker      # exercise a local Worker with two WebSocket clients
make web              # update the gallery, metadata and Worker catalog from the checked-in prints
make social           # regenerate the PNG, MP4 and individual cards with Chrome and FFmpeg
make edition27        # rebuild the offline press library and compact site
make edition27-check  # verify PDF geometry, fields, SVGs and archives
make site             # refresh docs/ from the press library
```

The previous Typst archive is a rendered snapshot in `docs/archive/`. The standalone build reads that snapshot directly. The generated full-size production library stays outside version control.

## Publishing

Cloudflare Pages serves the static files in [docs](docs) via direct upload. GitHub Pages also serves that folder from main as a [mirror](https://peetzweg.github.io/openstationery/). Run `make pages` after signing into Wrangler to publish the checked-in files. The print library fits on both hosts. The annual and monthly volumes have separate size checks. The original combined specimen remains available for old links.

The [activity Worker](worker/index.js) is a separate deployment. Run `npm --prefix worker run deploy` after the local tests. One SQLite Durable Object stores recent events and aggregate counts. A hibernating WebSocket broadcasts updates. Requests have a size bound, an origin check, a catalog allowlist and per-IP rate limits at the edge. The database has no IP or visitor ID column. The public endpoints accept browser reports, so treat rankings as indicative. Exports also work offline and during an activity outage.

For a new domain, add it in Pages, update HOST in [web.py](edition27/web.py) and the site URLs in [the client](edition27/browser/activity.js), [the Worker](worker/wrangler.jsonc) and tests. Rebuild, test and deploy both services. Export your saved lists before moving.

[Type credits](docs/fonts.txt) and [browser library licenses](docs/credits.txt) accompany the site. The drawing fonts include their respective licenses alongside the font files.
