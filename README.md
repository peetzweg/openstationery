<p>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/brand/readme-hero-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="docs/brand/readme-hero-light.svg">
    <img alt="Open Stationery" src="docs/brand/readme-hero-light.svg" width="440">
  </picture>
</p>

Open-source printable stationery, made in your browser. Pick a template, choose paper and ink, then download a PDF to print or an SVG to edit. No account or file upload is required.

[Browse the collection](https://openstationery.com/) · [Calendar index](https://openstationery.com/calendars/) · [Brand & press kit](https://openstationery.com/brand/) · [Template protocol](https://openstationery.com/protocol/) · [Contribute on GitHub](https://github.com/peetzweg/openstationery/blob/main/CONTRIBUTING.md)

## The project

Open Stationery is an open-source library of print and stationery templates in all shapes and sizes. The first collection ranges from an A5 notebook insert to a continuous wall planner. We want to grow it with letter paper, to-do lists and everyday forms. [Read about Open Stationery](https://openstationery.com/about/).

Contributions can be as small as a print proof or a correction to a weekday label. To add a design, pair its renderer with a [series manifest](edition27/templates/pocket.json). The manifest credits the author and describes styles, keywords, print languages and related templates. The [v1 protocol](PROTOCOL.md) explains how to use the [public catalog](https://openstationery.com/templates.json) and [JSON Schema](https://openstationery.com/template.schema.json) in another application.

## Licensing

- **Code** is available under the [MIT License](LICENSE). Keep the copyright and permission notice with copies or substantial portions of the software. This includes the code that renders templates.
- **Original templates** are available under [Creative Commons Attribution 4.0 International](https://creativecommons.org/licenses/by/4.0/) ([legal text](LICENSES/CC-BY-4.0.txt)). This covers the original layouts, illustrations and other template artwork, including the original designs in the archive and their rendered forms. You may print, adapt, redistribute and sell them.
- **Other material** keeps its own terms. See the [font notices](docs/fonts.txt) and [library notices](docs/credits.txt). The template license does not apply to third-party material, personal photos or notes added by users.

When sharing or selling a design, credit the named creator, link to the source and license, retain supplied notices and identify any changes, including previous modifications. Give credit in a way that suits the medium, such as a product listing or a printed colophon. Avoid implying endorsement or imposing further restrictions on the licensed material.

Example for an adapted design

> [Blueprint 21](https://openstationery.com/calendars/blueprint-21/) by Open Stationery, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Changed the ink and added a logo.

Use **Copy credit** in the editor for the original attribution. New exports from the main browser editor also carry the credit in PDF and SVG metadata.

## 2027 calendars

The 134 templates include 65 annual calendars, 62 monthly sets, a 53-sheet weekly planner and six metric and imperial writing papers. Choose from A5 through A0, US Letter, Legal, Tabloid and ARCH C or D. Try the [annual specimens](docs/2027-annual.pdf), [monthly specimens](docs/2027-monthly.pdf), [A5 sampler](docs/2027-notebooks.pdf) or [writing tests](docs/in-use.pdf).

- **Print language** filters the collection by the wording printed on the sheet. Try [Korean Sidenote](https://openstationery.com/calendars/sidenote/#design=sidenote&lang=ko) or [Simplified Chinese Reservoir](https://openstationery.com/calendars/reservoir/#design=reservoir&lang=zh-Hans). The site interface is in English. The reissues, white-paper terminals and Cobalt index support English, German, French, Spanish, Portuguese, Hindi, Japanese, Korean, Simplified Chinese and Traditional Chinese.
- **All** opens the full catalogue. The gallery ranks popular templates first and uses the editorial order to break ties. Filter by style, author or series.
- **Photos** turns your images into one of ten vector print treatments on this device. Try [Silverprint](https://openstationery.com/calendars/silverprint/) or [Contact strip](https://openstationery.com/calendars/contact-strip/).
- **Terminal** uses IBM Plex Mono, character shading and weekend strips. Start with [Linefeed](https://openstationery.com/calendars/linefeed/).
- **Write-in** shows 32 planners with handwriting and typed examples. Download the blank editable PDF to enter your own dates.
- **[A5 notebooks](https://openstationery.com/#notebooks)** includes Longhand, Sidenote and Rest days. Each month has a separate notes field. Choose a month and paper size to see the smallest day box and the notes area in millimetres.
- **Off duty** explores wide weekends, month flags, folded weekly rows and playful display lettering.
- **Single ink** includes eight presets with [A4](docs/inks-a4.pdf) and [Letter](docs/inks-letter.pdf) print proofs.
- **Reissues** brings six early layouts to the editor. [Big year](https://openstationery.com/calendars/big-year/) restores the landscape three-week grid on A3 with shaded weekends and 365 fillable fields. Running head, Six pairs, Orbit 365 and Verso are annual sheets. [Seven lines](https://openstationery.com/calendars/seven-lines/) has a page for every week.
- **Paper terminals** brings four white-paper ASCII layouts to the editor. Try [Carriage](https://openstationery.com/calendars/carriage/) or [Fanfold](https://openstationery.com/calendars/fanfold/).
- Every template page offers a downloadable 1600 × 1280 PNG mockup made from the print cover and a Blender scene matched to the paper format. Rebuild the stages with `blender -b -P edition27/studio_scene.py`, followed by `make web`.

## Position and print photos

Drag the photograph directly on the sheet. Use the wheel, pinch with two fingers or adjust Photo zoom. At 100% one edge already fits the frame. Zoom in to move in both directions. **Close-up** enlarges the selected frame for fine positioning. **Sheet** lets you pan and zoom the calendar without changing the crop. Double-tap to magnify and use Fit to reset. The preview also supports +, −, 0 and the arrow keys.

Use **Compare all 10 filters** to see your own crop in the selected ink. Try engraving for a portrait, crosshatch for architectural lines or error diffusion for gradients. Use coarse detail on small sheets and check fine marks on a physical proof. The filter, detail and negative settings apply to all frames. Each frame has its own rotation, density and crop.

The browser decodes photos in memory and generates opaque vector paths. Exported files contain the visible print, with no embedded source photo, filename or camera metadata. Photo settings never appear in the public feed. The same aggregate design counts apply to photo templates. The site still fetches static calendar artwork as you browse and export. Use a local copy of the site for fully offline access.

## Discovery and privacy

Each design has six related calendars selected by layout, use, typography, colour and hand-picked pairings. Try [Blueprint 21](https://openstationery.com/calendars/blueprint-21/) to start. Following a recommendation keeps compatible ink, month, size and week settings. The edition link includes your changes.

Save an open design to keep the current sheet, paper, ink, week and photo adjustments. Choose **Update saved settings** to replace them. Photos and text entered in a PDF stay out of the list. Saved bookmarks live in this browser and sync between tabs. Open **Saved** to transfer a shortlist as a text file between devices or domains.

The [Print room](https://openstationery.com/live/) shows the last 100 counted downloads, the last 100 shared prints, live saves, all-time design and saved rankings, and the ten most popular shared configurations. Choose a row to open the design. The gallery shows a live total and the latest template on desktop and mobile. A download without shared settings contributes only its template ID to the ordered history, without a timestamp.

The gallery gives one point for an open, three for a save and six for each download start. Opens and saves count once per design per tab session. The Print room ranks designs by download starts alone. By default the counter gets only the design ID and action. Do Not Track and Global Privacy Control disable these events.

Public sharing of print settings is off by default for new visitors. To share download settings for a non-photo template, enable the checkbox next to the download buttons. The choice persists locally. Global Privacy Control and Do Not Track turn sharing off. An event records only the design, ink, paper, week start, weekend treatment, file type and individual sheet when relevant. The Worker timestamps shared downloads. Favourites, form contents and files stay on the device. Counts measure initiated downloads and may include repeats.

On openstationery.com and www.openstationery.com, the [Plausible integration](edition27/browser/metrics.html) runs inside a sandboxed frame. It counts public page paths, outbound links and clicks on static files. WebKit uses the same service’s Events API when sandbox restrictions prevent updating the frame path. Query strings, edition fragments, generated files and shortlist exports stay out of analytics. Do Not Track and Global Privacy Control disable analytics. Local copies and the Pages mirrors skip analytics entirely. [Privacy details](https://openstationery.com/privacy/).

[Collection film](docs/stationery-2027.mp4) · [Social cover](docs/stationery-2027.png) · [Support the project on Ko-fi](https://ko-fi.com/peetzweg)

## Run locally

Open `docs/index.html` in a browser. The gallery, sample layers, paper sizes and downloads work without a server. The published files use relative paths for GitHub Pages and custom domains.

## Contributing

[Read the v1 template protocol](PROTOCOL.md) or [download the catalog](docs/templates.json). [Add a series](CONTRIBUTING.md) or explore the [issue index](WISHLIST.md). [Launch notes](LAUNCH.md) cover naming, competition and traffic limits.

## Development

The [production guide](edition27/README.md) covers the vector renderer, forms, print specifications and requirements. Art lives in [edition27/series](edition27/series). The [drawing guide](edition27/brief.md) explains how to add a series. Browser code is under [edition27/browser](edition27/browser).

Use Python 3.14, Node with npm and librsvg. Chrome is needed for the browser checks. Set `CHROME` to an installed Chromium executable if needed.

```sh
make test             # exercise the site, recommendations, mock feed and social metadata
make test-worker      # test live counts with two WebSocket clients and a real browser
make web              # update the gallery, metadata and Worker catalog from the checked-in prints
make social           # regenerate the PNG, MP4 and individual cards with Chrome and FFmpeg
make edition27        # rebuild the offline press library and compact site
make edition27-check  # verify PDF geometry, fields and SVGs
make site             # refresh docs/ from the press library
```

The generated full-size production library stays outside version control.

## Static pages and link previews

[The page generator](edition27/pages.py) builds the project, privacy, protocol and directory pages and one permanent HTML page per main calendar. A clean URL such as [Blueprint 21](https://openstationery.com/calendars/blueprint-21/) contains the preview, print options, credits and six related links. Adding an edition fragment opens the interactive editor. The directory, sitemap and canonical links use clean URLs.

Run `make web` after editing content. It rebuilds each template’s canonical HTML page, search metadata, image sitemap entry and 1200 × 630 sharing card from the original artwork. The print language and paper settings travel in the URL fragment. All editions share the public template preview. For example, [Big year](https://openstationery.com/calendars/big-year/) and its [Sunday edition](https://openstationery.com/calendars/big-year/#design=big-year&week=sun) use the same [card](https://openstationery.com/cards/big-year.jpg?v=2). Check `make test` before deployment.

## Publishing

Cloudflare Pages serves the static files in [docs](docs) via direct upload. GitHub Pages also serves that folder from main as a [mirror](https://peetzweg.github.io/openstationery/). Run `make pages` after signing into Wrangler to publish the checked-in files. The print library fits on both hosts. The annual and monthly volumes have separate size checks. The original combined specimen remains available for old links.

The [activity Worker](worker/index.js) is a separate deployment. Run `npm --prefix worker run deploy` after the local tests. One SQLite Durable Object stores recent events and aggregate counts. Hibernating WebSockets send a compact count and latest design to gallery visitors, and full updates to readers in the Print room. An HTTP snapshot provides a fallback while reconnecting. Requests have a size bound, an origin check, a catalog allowlist and per-IP rate limits at the edge. The database has no IP or visitor ID column. The public endpoints accept browser reports, so treat rankings as indicative. Exports also work offline and during an activity outage.

For a new domain, add it in Pages, update HOST in [web.py](edition27/web.py) and the site URLs in [the client](edition27/browser/activity.js), [the Worker](worker/wrangler.jsonc) and tests. Rebuild, test and deploy both services. Export your saved lists before moving.

[Type credits](docs/fonts.txt) and [browser library licenses](docs/credits.txt) accompany the site. The drawing fonts include their respective licenses alongside the font files.
