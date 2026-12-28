// Shared page-format registry for the calendar layouts.
//
// Every layout reads `--input format=<name>` and resolves it here to concrete
// (width, height) lengths, which drive both `set page(..)` and the layout's
// internal geometry. No layout keeps its own dimension table, so any layout
// works on any format — and adding a format here lights it up everywhere.
//
// Print sizes include ISO, US and roll formats. Screen sizes are device-native panels
// expressed as points: 1px = 1pt at 72 ppi, so rendering a screen format with
// `--ppi 72` yields an image at the exact native resolution (use `--ppi 144`
// for a 2× "retina" asset). SVG output is resolution-independent — only the
// aspect ratio matters there.
//
// Dimensions are stored portrait (width <= height); `dimensions(..)` swaps
// them to honour the requested orientation.

#let formats = (
  // ISO A-series (print).
  "2a0": (width: 1189mm, height: 1682mm),  // "A−1" — twice A0
  "a0": (width: 841mm, height: 1189mm),
  "a1": (width: 594mm, height: 841mm),
  "a2": (width: 420mm, height: 594mm),
  "a3": (width: 297mm, height: 420mm),
  "a4": (width: 210mm, height: 297mm),
  "a5": (width: 148mm, height: 210mm),

  // US office and architectural sheets, plus a panorama cut from a 24-inch roll.
  "letter": (width: 215.9mm, height: 279.4mm),
  "legal": (width: 215.9mm, height: 355.6mm),
  "tabloid": (width: 279.4mm, height: 431.8mm),
  "arch-c": (width: 457.2mm, height: 609.6mm),
  "arch-d": (width: 609.6mm, height: 914.4mm),
  "panorama": (width: 600mm, height: 1600mm),

  // Twelve A4 portrait tiles on one sheet, for a year of month strips
  // (cal09-year-strips-12up-v1). No ISO size fits either grid without waste —
  // neither 3:4 nor 4:3 of A4 is an A-series ratio — so these sheets are cut to
  // the grid, with 15 mm gutters and 20 mm margins:
  //   3 across x 4 down: 3*210+2*15+2*20 = 700, 4*297+3*15+2*20 = 1273
  //   4 across x 3 down: 4*210+3*15+2*20 = 925, 3*297+2*15+2*20 =  961
  // The tall one fits a 36-inch roll; the wide one needs 42 inches.
  "a4-12up-3x4": (width: 700mm, height: 1273mm),
  "a4-12up-4x3": (width: 925mm, height: 961mm),

  // Apple device-native panels (screen), portrait pixel dims as points.
  "macbook-16": (width: 2234pt, height: 3456pt),        // 16" MacBook Pro — 3456×2234
  "macbook-14": (width: 1964pt, height: 3024pt),        // 14" MacBook Pro — 3024×1964
  "iphone-16-pro": (width: 1206pt, height: 2622pt),     // iPhone 16 Pro — 1206×2622
  "iphone-16-pro-max": (width: 1320pt, height: 2868pt), // iPhone 16 Pro Max — 1320×2868
  "iphone-15-pro": (width: 1179pt, height: 2556pt),     // iPhone 15 Pro / 14 Pro — 1179×2556
)

// Resolve a format name + orientation to (width, height) lengths.
// orientation: "portrait" | "landscape".
#let dimensions(format, orientation: "portrait") = {
  let f = formats.at(format, default: none)
  if f == none {
    panic("unknown page format '" + format + "' — see lib/formats.typ for the list")
  }
  let lo = calc.min(f.width, f.height)
  let hi = calc.max(f.width, f.height)
  if orientation == "landscape" { (width: hi, height: lo) } else { (width: lo, height: hi) }
}

// Convenience for layouts: read the `format` input (with `paper` honoured as a
// back-compat alias) and the `orientation` input, each falling back to the
// layout's own defaults, then resolve to (width, height).
#let page-dimensions(default-format: "a3", orientation: "portrait") = {
  let fmt = sys.inputs.at("format", default: sys.inputs.at("paper", default: default-format))
  let ori = sys.inputs.at("orientation", default: orientation)
  dimensions(fmt, orientation: ori)
}
