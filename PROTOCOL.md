# Open Stationery template protocol v1.2

A client can search the collection, check supported settings and open a configured template with one static JSON file. The contract covers calendars and writing paper. A writing paper record has type `paper`, period `sheet`, one sheet and an empty `weekStarts` list. Its ruling stays at physical scale across sizes. Earlier Typst studies now resolve to native reissues. See the [mapping](edition27/reissues.json).

- [Catalog](docs/templates.json) · [JSON Schema 2020-12](edition27/template.schema.json) · [Source manifest example](edition27/templates/pocket.json)
- The catalog is at `templates.json` relative to the gallery root. HTML pages advertise it through a JSON alternate link. Resolve `href`, `cover` and `$schema` relative to the catalog URL.
- Read `version` as major.minor. Ignore unknown fields in the same major version. Reject unsupported major versions and skip unfamiliar template types. Keep IDs stable when translating or renaming a design. Save settings by ID, never by gallery order.
- The catalog contains data only. Render labels as text and treat optional author URLs as external links. Opening the gallery lets the browser do the rendering. The internal JS artwork bundles are outside this contract.

## Find a Korean monthly planner with a fillable PDF

```js
const url = new URL("https://openstationery.com/templates.json")
const catalog = await (await fetch(url)).json()
if (catalog.version.split(".")[0] !== "1") throw Error("Unsupported catalog")
const options = catalog.templates.filter(t =>
  t.type === "calendar" && t.period === "month" && t.languages.includes("ko") &&
  t.capabilities.formats.includes("pdf-fillable") && t.capabilities.paper.includes("a5"))
for (const t of options) {
  const page = new URL(t.href, url)
  page.hash = new URLSearchParams({design: t.id, lang: "ko", sheet: "5", size: "a5"})
  console.log(t.title, page.href)
}
```

## Fields and links

| Field | Meaning |
| --- | --- |
| `id`, `series`, `title`, `description`, `author` | Stable slug, series name, English catalog copy and public credit with optional HTTPS link |
| `license`, `licenseUrl`, `attribution` | Template SPDX identifier, public license URL and copyable source credit. Added in v1.1. Older catalogs can omit these fields |
| `type`, `year`, `period`, `sheets` | A calendar has one annual sheet, twelve monthly sheets or 53 weekly sheets (period `week`, added in v1.2). Sheet 1 contains January 1. Weeks are numbered by sheet, independently of ISO numbering. Only dates inside 2027 appear |
| `styles`, `keywords` | Controlled filters and free search terms. Terms can include native script, motifs and layout names |
| `related`, `recommendations` | Contributor suggestions and the gallery’s ranked neighbours. Both contain IDs. Filter neighbours against requested capabilities |
| `languages` | Supported BCP 47 print language tags. The first is the default. The top-level map gives native display names |
| `orientation`, `capabilities.paper`, `defaultPaper` | Read allowed paper IDs from capabilities. Look up short and long edges in `paperMM` and reverse for landscape |
| `weekStarts`, `weekendStyles` | Choices in capabilities. An empty style list means the treatment is fixed |
| `formats`, `customInk`, `photoSlots` | Capabilities for PDF, bleed PDF, fillable PDF, SVG, custom single ink and the number of replaceable images |

The current collection uses `CC-BY-4.0` for original template designs. When sharing an adaptation, include the credit and describe any changes. Keep prior notices. These terms apply to the design, separate from the [MIT-licensed code](LICENSE), fonts, third-party assets and user content. If a catalog omits the licensing fields, check with its publisher before reuse.

The clean template URL opens its static print details. To go straight to the editor, set the fragment on the template page with `URLSearchParams`. Include `design` and optionally `lang`, `sheet`, `size`, `week=sun`, `mark=tint` or `mark=dot`, and `ink` (original, carbon, iris or an encoded hex colour). Only choose supported settings. English and Monday are the defaults. Keep photos and private notes out of links. Language is saved with personal favourites and omitted from public activity.

## Contribute a translation

1. Follow [the contribution guide](CONTRIBUTING.md). The optional manifest fields default to `languages: ["en"]`, `keywords: []` and `related: []`. Supply up to 16 unique search terms and six other existing IDs. The build combines these with visual tags and computes the recommendation list.
2. Use `c.month_label`, `c.weekday_label` and `c.label` in the renderer. Pass the real weekday index after applying the selected week start. Keep handwriting boxes unchanged. Declare a language only after every printed label works.
3. For a new language, add its native display name and formatting in [locales.py](edition27/locales.py). Provide licensed glyphs and their license. Current subsets use Google Fonts Noto Sans KR, SC, TC and JP at weight 600, converted to TrueType with fontTools. They cover printed labels only. Calendar exports use outlines, so the reader needs no local fonts. Text entered into PDF fields depends on the viewer and its font support.
4. Run `make preflight SERIES=pocket` with the affected series. Review the smallest print size, the longest label, six-week months and both week starts with a fluent reader. Maintainers build the artwork before running `make web` and `make test`. The catalog is validated against the schema on every web build.
