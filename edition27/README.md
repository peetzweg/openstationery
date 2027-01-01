# Edition 27

Open [the gallery](../docs/index.html) in a browser. The 134 designs comprise 65 annual posters, 62 twelve-page monthly sets, one weekly planner and six writing papers. Each specimen volume ([annual](../docs/2027-annual.pdf), [monthly](../docs/2027-monthly.pdf)) has one bookmarked page per design, using January for monthly sets. The gallery shows every month at full vector resolution.

The [six reissues](series/reissues.py) bring classic grid layouts into the same native renderer as the main collection. The weekly planner has 53 sheets, including two partial weeks, for both Monday and Sunday starts.

Use `build/e27env/bin/python edition27/refresh.py console reissues` to rebuild selected series in the web package. Then run `make web` to update the catalog, links and social cards.

## Writing on A5

Print the [three January pages](../docs/2027-notebooks.pdf) at 100%. The landscape insert has its own orientation. These are individual sheets for binders or notebook inserts. For a saddle-stitched booklet, use the booklet setting in your print dialog.

- **Longhand** gives each day a 46.6 × 7.0 mm writing line and reserves four ruled lines for monthly notes.
- **Sidenote** has a continuous 31-day column and a 50.3 × 171.1 mm dot grid.
- **Rest days** reserves 32 mm of clear width on Saturdays and Sundays. Boxes grow taller in shorter months.

The measurements come from the artwork. Use the actual paper and pen to check bleed-through and dry time. The fillable edition has 365 daily fields and 12 multiline notes fields.

## Compare layouts

- Start with **Write-in**. Pen and Typed show the same example appointments on the fillable designs. Pen uses the Kalam typeface with small variations and hand-drawn marks. The [writing study](../docs/in-use.pdf) pairs the two treatments on nine designs.
- **Big year** follows the A3 landscape reference with 21 days per row, 5 mm margins and 19.5 × 15.9 mm day boxes. Rendering uses Avenir Next on macOS and falls back to Inter elsewhere. The published PDF and SVG use vector outlines.
- **Blueprint 21** repeats the month after every line break, and puts a heavy tab on day one. **Day train** follows a fortnight and gives each Saturday and Sunday a reservation circle. **Weekend index** and **Reservoir** double the space for weekend plans. **Relay** has a separate 1600 × 600 mm roll layout with four weeks per line.
- **Search** runs locally. Press `/` to focus the field and try `weekly planner`, `A5 notes` or `Korean photo`. Exact names take priority, and longer words allow small typos.
- **Popular** uses gallery activity and switches to relevance during search. [Newest](https://openstationery.com/#newest) uses the first publication of each template page. **A–Z** sorts by name. [Shuffle](https://openstationery.com/#shuffle) draws one design from each series per round and holds that order as you narrow the selection.
- **Filters** offers series, orientation, ink, week flexibility, preferred download paper and designer. The paper selection sets the default print PDF. All standard sizes exist for every design. Panorama narrows the collection to Relay.
- **Saved** stores a shortlist with print settings in the current browser when local storage is available. Export the list before moving between browsers. No account or network is required. Click the artwork to magnify it and use the arrow keys to compare adjacent designs.
- Use the **Designer** control to compare the Astra, Neon and Helium contributions with Studio work. These are art direction groups. There was no controlled same-brief comparison, and each set received different editing.

## Custom inks and exports

Choose any of the eight swatches in the detail view, use the color well or type a six-digit hex value. The darkest tone becomes the new ink and the lightest becomes white. A warning appears for faint inks. The [A4](../docs/inks-a4.pdf) and [Letter](../docs/inks-letter.pdf) proofs show the same month boundary, fine rules, tint steps and reversed type in each preset. Single-ink colors are RGB simulations. A printer can use the grayscale edition to make a one-color plate.

The browser loads one compressed sheet at a time. Ink and size selections are applied locally to the same vector paths for SVG, PDF, PDF forms and ZIPs. Links preserve the design, page, color, size, week start and weekend treatment.

## Print and screen

Print the [A4](../docs/writing-a4.pdf) or [Letter](../docs/writing-letter.pdf) pen test at actual size. The control rule should measure 50 mm. The cutouts reproduce the scale of A1 year sheets and A2 monthly sheets. Additional [A4](../docs/proof-a4.pdf) and [Letter](../docs/proof-letter.pdf) print samples test fine rules, microtype and chrome contours.

- For handwriting, start at A1 or larger for a full year and A3 or larger for a month. A5 is useful as a reference. Check dense designs at final size before a print run.
- Print PDFs cover A5 through A0, US Letter, Legal, Tabloid, Arch C and Arch D. The composition is centered and scaled uniformly. Wider or narrower paper adds space in the paper color. The selected print PDF contains either the whole year or all twelve months.
- The separate press PDFs at your selected size have 3 mm bleed on all sides and explicit TrimBox and BleedBox entries. They enlarge the artwork slightly past the trim. Roll PDFs use their trim size.
- Edition 27 press artwork is vector with outlined text. Carbon PDFs use DeviceGray. Original and Iris are RGB artwork. Process conversions, vendor profiles, spot separations, overprinting and binding holes depend on the printer. Request a hard proof for fluorescent, very fine or dark-ground work.
- The browser sizes Edition 27 SVGs to the selected stock. Monthly and weekly ZIPs contain 12 or 53 SVGs. Day positions are machine-readable in the SVG metadata. Preview marks are separate files and the regular downloads are clean.
- The separate fillable PDFs use standard AcroForm text fields on the selected paper size. Open in a form-capable PDF reader, type a short entry, then save a copy. Each date has its own field. Daybook and Drawing office include a second field per date. Viewer highlighting and text sizing vary. A stylus can also annotate the ordinary PDF in a notes app.
- 83 designs offer Monday and Sunday versions with Monday selected initially. Some designs run sequentially or use a fixed arrangement. ISO week labels refer to Monday. The ten Technical grids also offer hatching, dots and a tint for weekends.

## Build

Run from the repository root. The full collection takes about 7 GB. It uses librsvg and the Python packages in [requirements.txt](requirements.txt). The current build was tested with Python 3.14 on macOS.

```sh
brew install python@3.14 librsvg poppler node
make edition27
make edition27-check
```

The compact site is `build/openstationery/`. The full press library stays in `build/edition27/`. Serve its contents as static files with relative paths intact, or open the HTML files directly. The build directory is ignored by Git and may be deleted after exporting.

For smaller iterations, set up the environment with `make build/e27env/.ready edition27/browser/node_modules/.ready`, then use these commands.

```sh
PY=build/e27env/bin/python
$PY edition27/build.py proof plotter cobalt --month 5
$PY edition27/build.py export plotter --only blueprint-21
$PY edition27/build.py notes
$PY edition27/build.py gallery
$PY edition27/build.py check --jobs 6
```

A partial export updates the selected masters. Run the notes and gallery steps after changing art. They expect a populated build. The [drawing interface](brief.md) describes the calendar API.

The preflight report in `build/edition27/preflight.json` counts dates, dimensions, vector content, month ZIPs, fillable fields and sample overlays. The check compares all original-ink SVGs with fresh renders. It independently checks weekday positions on supported regular grids. These checks do not replace physical proofing.

PDF and SVG have no intrinsic raster resolution. For a print service requesting a TIFF, use Poppler through the optional raster exporter. The gallery build does not require TIFFs.

```sh
build/e27env/bin/python edition27/raster.py build/edition27/proof-a4.pdf --ppi 1200
build/e27env/bin/python edition27/raster.py build/edition27/proof-letter.pdf --ppi 1200
```

## Reference points

The supplied long planner and [Monoplan](https://foxandpoet.de/produkt/monoplan-wandkalender-2027/) prompted the experiments with time running across a sheet. [Rikiki](https://www.modulor.de/en/rikiki-annual-calendar-screen-printing-neon.html) and the [tall](https://www.modulor.de/en/dot-on-yearly-planner-tall-both-sides-usable.html) and [broad](https://www.modulor.de/en/dot-on-yearly-planner-broad-both-sides-usable.html) dot planners informed the ink and orientation studies. The [Making Software reference](https://designtaste.wtf/sites/making-software/) informed the blue technical drawings. [Tyler Hobbs on flow fields](https://www.tylerxhobbs.com/words/flow-fields) informed the generative work. The drawings are generated locally.

Font licenses accompany the new typefaces in [fonts](fonts/). Inter and Cooper use the existing repository font assets and licenses.
