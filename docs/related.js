/**
 * Deterministic visual, structural, and stylistic similarity engine
 * for the 2027 wall calendar gallery (edition27 designs + 118 archive items).
 *
 * Classic standalone script — exposes window.relatedDesigns(items, current, limit = 6).
 */
(function (root) {
  'use strict';

  // Hand-curated taxonomy for all edition27 designs, keyed by slug.
  // Fields:
  //   u: utility tier ('pen' | 'plan' | 'hybrid' | 'art')
  //   l: layout structure tags
  //   s: visual & typographic style tags
  //   p: palette / paper-and-ink mood tags
  //   m: distinctive detail / motif tags
  //   t: hand-curated close sibling slugs (symmetric affinity boost)
  var TAXONOMY = {
    'dot-grid-metric': {u:'pen',l:['matrix'],s:['draft','swiss'],p:['cobalt','mono'],m:['dots'],t:['sidenote','blueprint-21','marginalia','modular-rack','register','square-grid-metric']},
    'dot-grid-imperial': {u:'pen',l:['matrix'],s:['draft','craft'],p:['cobalt','mono'],m:['dots'],t:['longhand','counterfoil','perforation','reservoir','day-train','dot-grid-metric']},
    'square-grid-metric': {u:'pen',l:['matrix'],s:['draft','swiss'],p:['cobalt','mono'],m:['rules'],t:['section-21','modular-rack','daybook','swiss-matrix-37','cantilever-study','dot-grid-metric']},
    'square-grid-imperial': {u:'pen',l:['matrix'],s:['draft','arch'],p:['cobalt','mono'],m:['rules'],t:['section-a','plan-view','register','rationalist-sheet','turntable-draft','square-grid-metric']},
    'lined-metric': {u:'pen',l:['agenda'],s:['minimal','swiss'],p:['mono','earth'],m:['rules'],t:['rest-days','atelier','slipcase','daybook','bodoni-folio','dot-grid-metric']},
    'lined-imperial': {u:'pen',l:['agenda'],s:['minimal','craft'],p:['signal','earth'],m:['rules'],t:['longhand','vermilion-broadsheet','bodoni-folio','soundings','field-trip','lined-metric']},
    'longhand': {u:'pen',l:['agenda'],s:['playful'],p:['earth'],m:['serif-cooper','rules'],t:['sidenote','vermilion-broadsheet','daybook','field-trip']},
    'sidenote': {u:'pen',l:['agenda','flow'],s:['draft','swiss'],p:['cobalt'],m:['rules','dots'],t:['longhand','atelier','linefeed','daybook']},
    'rest-days': {u:'pen',l:['7col','wide-wknd'],s:['minimal'],p:['earth'],m:['rules'],t:['long-weekend','reservoir','longhand','bodoni-folio']},
    // --- weekend (Off duty) ---
    'long-weekend': {
      u: 'pen', l: ['7col', 'wide-wknd'], s: ['playful', 'swiss'], p: ['primary', 'earth'], m: ['serif-cooper'],
      t: ['reservoir', 'date-wheel', 'color-field', 'field-trip', 'section-a']
    },
    'tide-21': {
      u: 'pen', l: ['3wk', 'wide-wknd', 'flow'], s: ['draft', 'swiss'], p: ['cobalt'], m: ['rules', 'wave'],
      t: ['blueprint-21', 'section-21', 'relay', 'weekend-index', 'quarter-towers-4']
    },
    'field-trip': {
      u: 'pen', l: ['7col', 'wide-wknd'], s: ['playful', 'craft'], p: ['primary', 'earth'], m: ['serif-cooper', 'dots'],
      t: ['long-weekend', 'carbon-copy', 'vermilion-broadsheet', 'matisse-cutouts', 'fins']
    },
    'slipcase': {
      u: 'pen', l: ['fold', 'wide-wknd'], s: ['craft', 'draft'], p: ['mono'], m: ['rules'],
      t: ['carbon-copy', 'fins', 'lenticular-fold', 'marginalia', 'bodoni-folio']
    },
    'counterfoil': {
      u: 'pen', l: ['2wk', 'wide-wknd', 'flow'], s: ['craft', 'draft'], p: ['mono'], m: ['dots', 'rules'],
      t: ['perforation', 'splices', 'day-train', 'folio', 'monolith-cascade-53']
    },
    'playbook': {
      u: 'pen', l: ['matrix', '4q', 'wide-wknd'], s: ['playful', 'swiss'], p: ['primary'], m: ['seasons'],
      t: ['bauhaus-ledger-2x6', 'twelve-faces', 'supergraphic-27', 'plan-view', 'relay']
    },
    'index-twelve': {
      u: 'pen', l: ['12col', '12row'], s: ['draft', 'swiss'], p: ['cobalt'], m: ['rules'],
      t: ['swiss-matrix-37', 'noir-ledger-12', 'register', 'tabs', 'blueprint-21']
    },
    'soundings': {
      u: 'pen', l: ['agenda', 'wide-wknd'], s: ['draft', 'craft'], p: ['cobalt'], m: ['rules', 'wave'],
      t: ['reservoir', 'daybook', 'atelier', 'chronicle-31', 'date-wheel']
    },

    // --- plotter (Blue ink) ---
    'big-year': {
      u: 'pen', l: ['3wk', 'flow'], s: ['minimal', 'swiss'], p: ['mono'], m: ['rules'],
      t: ['section-21', 'blueprint-21', 'running-head', 'day-train']
    },
    'blueprint-21': {
      u: 'pen', l: ['3wk', 'flow'], s: ['draft', 'swiss'], p: ['cobalt'], m: ['dots', 'rules'],
      t: ['section-21', 'tide-21', 'relay', 'register', 'quarter-towers-4', 'day-train']
    },
    'perforation': {
      u: 'pen', l: ['2wk', 'wide-wknd', 'flow'], s: ['draft', 'craft'], p: ['cobalt'], m: ['dots', 'rules'],
      t: ['splices', 'counterfoil', 'day-train', 'folio', 'monolith-cascade-53']
    },
    'weekend-index': {
      u: 'pen', l: ['flow', 'wide-wknd'], s: ['draft', 'swiss'], p: ['cobalt'], m: ['rules'],
      t: ['tide-21', 'section-21', 'relay', 'quarter-towers-4', 'register']
    },
    'reservoir': {
      u: 'pen', l: ['7col', 'wide-wknd'], s: ['draft', 'swiss'], p: ['cobalt'], m: ['dots', 'rules'],
      t: ['long-weekend', 'date-wheel', 'section-a', 'rationalist-sheet', 'weekend-index']
    },
    'carbon-copy': {
      u: 'pen', l: ['fold', '7col'], s: ['craft', 'draft'], p: ['cobalt'], m: ['rules'],
      t: ['slipcase', 'fins', 'membrane', 'lenticular-fold', 'atelier', 'field-trip', 'bodoni-folio']
    },
    'daybook': {
      u: 'pen', l: ['agenda'], s: ['draft', 'swiss'], p: ['cobalt'], m: ['rules'],
      t: ['atelier', 'soundings', 'vermilion-broadsheet', 'bodoni-folio', 'track']
    },

    // --- posters (Year prints) ---
    'register': {
      u: 'pen', l: ['12row', 'flow'], s: ['swiss', 'draft'], p: ['signal', 'mono'], m: ['dots', 'hatch'],
      t: ['section-21', 'blueprint-21', 'swiss-matrix-37', 'relay', 'index-twelve', 'interval']
    },
    'advection': {
      u: 'art', l: ['4q', 'matrix'], s: ['optic', 'swiss'], p: ['primary', 'signal'], m: ['wave'],
      t: ['drift', 'signal-wavefield', 'undula-wave', 'supergraphic-27', 'silica']
    },
    'epicycle': {
      u: 'art', l: ['radial', 'matrix'], s: ['mech', 'optic'], p: ['cobalt', 'mono'], m: ['rules'],
      t: ['day-train', 'day-drum', 'impeller', 'radial-shutter', 'signal-circuit']
    },
    'fault': {
      u: 'art', l: ['fold', 'matrix'], s: ['sculpt', 'optic'], p: ['signal', 'mono'], m: ['rules'],
      t: ['torsion-sheets', 'monolith-axon', 'signal-wavefield', 'undula-wave', 'overcrank']
    },
    'interval': {
      u: 'hybrid', l: ['12row', 'flow'], s: ['swiss', 'optic'], p: ['dark', 'acid'], m: ['dots', 'transit'],
      t: ['obsidian-punch-28', 'signal-scanline', 'mono-kinetik', 'neon-ribbon-53', 'register']
    },
    'twelve-faces': {
      u: 'hybrid', l: ['matrix'], s: ['playful', 'swiss'], p: ['primary'], m: ['dots'],
      t: ['playbook', 'supergraphic-27', 'color-field', 'bauhaus-ledger-2x6', 'railway']
    },

    // --- material (Material studies) ---
    'quicksilver': {
      u: 'art', l: ['agenda'], s: ['sculpt', 'optic'], p: ['signal', 'mono'], m: ['wave'],
      t: ['molten-meridian', 'undula-wave', 'overcrank', 'helical-torsion', 'fault']
    },
    'afterimage': {
      u: 'art', l: ['agenda', 'fold'], s: ['optic', 'sculpt'], p: ['dark', 'signal'], m: ['hatch'],
      t: ['fluted-refraction', 'kinetic-moire', 'signal-scanline', 'concertina', 'escher-year']
    },
    'spore': {
      u: 'art', l: ['radial'], s: ['optic', 'sculpt'], p: ['dark', 'acid'], m: ['dots', 'hatch'],
      t: ['radial-shutter', 'signal-scanline', 'kinetic-moire', 'impeller', 'concertina']
    },
    'membrane': {
      u: 'art', l: ['fold', '7col'], s: ['sculpt', 'optic'], p: ['cobalt'], m: ['wave'],
      t: ['lenticular-fold', 'carbon-copy', 'helical-torsion', 'signal-transit', 'undula-wave']
    },
    'silica': {
      u: 'art', l: ['matrix'], s: ['optic', 'sculpt'], p: ['signal', 'cobalt'], m: ['wave'],
      t: ['overcrank', 'torsion-sheets', 'advection', 'helical-torsion', 'fault']
    },
    'glasshouse': {
      u: 'art', l: ['4q'], s: ['optic', 'sculpt'], p: ['dark', 'cobalt'], m: ['seasons'],
      t: ['fluted-refraction', 'kinetic-moire', 'escher-year', 'obsidian-punch-28', 'nocturne-blueprint']
    },

    // --- instrument (Instruments) ---
    'day-drum': {
      u: 'hybrid', l: ['radial', '12row'], s: ['mech', 'draft'], p: ['mono'], m: ['hatch', 'rules'],
      t: ['epicycle', 'day-train', 'turntable-draft', 'impeller', 'optical-section']
    },
    'impeller': {
      u: 'art', l: ['radial'], s: ['mech', 'draft'], p: ['mono'], m: ['rules', 'hatch'],
      t: ['radial-shutter', 'optical-section', 'date-wheel', 'epicycle', 'day-drum']
    },

    // --- imprint (Type in relief) ---
    'concertina': {
      u: 'art', l: ['fold'], s: ['sculpt', 'craft'], p: ['dark', 'acid'], m: ['type-hero'],
      t: ['fluted-refraction', 'lenticular-fold', 'afterimage', 'signal-scanline', 'carbon-copy']
    },
    'overcrank': {
      u: 'art', l: ['matrix'], s: ['sculpt', 'swiss'], p: ['signal'], m: ['type-hero'],
      t: ['torsion-sheets', 'molten-meridian', 'silica', 'supergraphic-27', 'fault']
    },

    // --- cobalt (Cobalt index) ---
    'day-train': {
      u: 'pen', l: ['2wk', 'flow'], s: ['swiss', 'draft'], p: ['cobalt'], m: ['dots', 'rules'],
      t: ['perforation', 'counterfoil', 'epicycle', 'splices', 'date-wheel', 'day-drum']
    },
    'date-wheel': {
      u: 'pen', l: ['7col', 'radial', 'wide-wknd'], s: ['mech', 'draft'], p: ['cobalt'], m: ['rules', 'dots'],
      t: ['reservoir', 'long-weekend', 'impeller', 'section-a', 'day-train']
    },

    // --- forms (Technical grids) ---
    'section-21': {
      u: 'pen', l: ['3wk', 'flow'], s: ['draft', 'swiss'], p: ['mono'], m: ['rules', 'hatch'],
      t: ['blueprint-21', 'tide-21', 'relay', 'register', 'swiss-matrix-37', 'quarter-towers-4']
    },
    'fins': {
      u: 'pen', l: ['fold', '7col'], s: ['draft', 'craft'], p: ['signal', 'mono'], m: ['rules'],
      t: ['carbon-copy', 'slipcase', 'lenticular-fold', 'bodoni-folio', 'field-trip']
    },
    'parallel': {
      u: 'pen', l: ['flow', '12col'], s: ['draft', 'swiss'], p: ['signal', 'mono'], m: ['rules'],
      t: ['monolith-cascade-53', 'perforation', 'noir-ledger-12', 'folio', 'counterfoil']
    },
    'drift': {
      u: 'pen', l: ['7col'], s: ['draft', 'optic'], p: ['signal', 'cobalt'], m: ['wave', 'rules'],
      t: ['advection', 'undula-wave', 'carbon-copy', 'monolith-31', 'soundings']
    },
    'section-a': {
      u: 'pen', l: ['7col'], s: ['draft', 'swiss'], p: ['mono'], m: ['rules'],
      t: ['reservoir', 'rationalist-sheet', 'date-wheel', 'long-weekend', 'modular-rack']
    },
    'plan-view': {
      u: 'pen', l: ['4q'], s: ['draft', 'arch'], p: ['cobalt'], m: ['rules'],
      t: ['quarter-towers-4', 'blueprint-21', 'staves', 'atelier-axon', 'playbook']
    },
    'marginalia': {
      u: 'pen', l: ['7col'], s: ['draft', 'swiss'], p: ['mono'], m: ['rules', 'dots'],
      t: ['bodoni-folio', 'slipcase', 'monolith-31', 'cantilever-study', 'daybook']
    },
    'atelier': {
      u: 'pen', l: ['agenda'], s: ['draft', 'swiss'], p: ['cobalt'], m: ['rules'],
      t: ['daybook', 'vermilion-broadsheet', 'soundings', 'carbon-copy', 'bodoni-folio']
    },
    'splices': {
      u: 'pen', l: ['2wk', 'flow'], s: ['draft', 'craft'], p: ['mono'], m: ['rules', 'hatch'],
      t: ['perforation', 'counterfoil', 'folio', 'day-train', 'monolith-cascade-53']
    },
    'track': {
      u: 'pen', l: ['7col', 'agenda'], s: ['draft', 'swiss'], p: ['signal'], m: ['rules', 'transit'],
      t: ['daybook', 'chronicle-31', 'reservoir', 'rationalist-sheet', 'signal-transit']
    },

    // --- sculpt (Sculptural type) ---
    'torsion-sheets': {
      u: 'art', l: ['fold', 'matrix'], s: ['sculpt', 'swiss'], p: ['signal', 'mono'], m: ['type-hero'],
      t: ['overcrank', 'fault', 'helical-torsion', 'silica', 'monolith-axon']
    },
    'fluted-refraction': {
      u: 'art', l: ['12col', 'matrix'], s: ['sculpt', 'optic'], p: ['dark', 'signal'], m: ['type-hero', 'hatch'],
      t: ['afterimage', 'glasshouse', 'concertina', 'mono-kinetik', 'helical-torsion']
    },
    'molten-meridian': {
      u: 'art', l: ['matrix'], s: ['sculpt', 'swiss'], p: ['mono'], m: ['type-hero', 'wave'],
      t: ['quicksilver', 'overcrank', 'lenticular-fold', 'penrose-foundry', 'vasarely-matrix']
    },

    // --- volume (Optical volumes) ---
    'helical-torsion': {
      u: 'art', l: ['flow'], s: ['sculpt', 'optic'], p: ['dark', 'mono'], m: ['hatch', 'wave'],
      t: ['torsion-sheets', 'fluted-refraction', 'mono-kinetik', 'escher-year', 'quicksilver']
    },
    'radial-shutter': {
      u: 'art', l: ['radial'], s: ['optic', 'mech'], p: ['mono'], m: ['hatch', 'dots'],
      t: ['impeller', 'optical-section', 'spore', 'epicycle', 'undula-wave']
    },
    'lenticular-fold': {
      u: 'art', l: ['fold'], s: ['optic', 'sculpt'], p: ['mono'], m: ['hatch'],
      t: ['carbon-copy', 'slipcase', 'membrane', 'concertina', 'fins']
    },

    // --- drafting (Exploded views) ---
    'cantilever-study': {
      u: 'hybrid', l: ['7col'], s: ['draft', 'arch'], p: ['mono'], m: ['rules'],
      t: ['monolith-axon', 'penrose-foundry', 'marginalia', 'signal-wiretower', 'nocturne-blueprint']
    },
    'optical-section': {
      u: 'hybrid', l: ['7col'], s: ['draft', 'mech'], p: ['mono'], m: ['hatch', 'rules'],
      t: ['impeller', 'radial-shutter', 'day-drum', 'penrose-foundry', 'marginalia']
    },
    'turntable-draft': {
      u: 'hybrid', l: ['matrix'], s: ['draft', 'mech'], p: ['mono'], m: ['rules'],
      t: ['day-drum', 'signal-circuit', 'plan-view', 'vasarely-matrix', 'epicycle']
    },
    'atelier-axon': {
      u: 'hybrid', l: ['matrix'], s: ['draft', 'arch'], p: ['mono'], m: ['rules'],
      t: ['monolith-axon', 'plan-view', 'twelve-towers', 'noir-ledger-12', 'escher-year']
    },
    'modular-rack': {
      u: 'hybrid', l: ['7col'], s: ['draft', 'arch'], p: ['mono'], m: ['rules', 'dots'],
      t: ['section-a', 'penrose-foundry', 'rationalist-sheet', 'bauhaus-loom', 'vertical-tempo']
    },

    // --- flow (Continuous years) ---
    'relay': {
      u: 'pen', l: ['3wk', 'flow'], s: ['swiss', 'playful'], p: ['primary', 'acid'], m: ['transit', 'rules'],
      t: ['blueprint-21', 'section-21', 'tide-21', 'neon-ribbon-53', 'register']
    },
    'folio': {
      u: 'plan', l: ['2wk', 'flow'], s: ['swiss', 'draft'], p: ['mono'], m: ['rules'],
      t: ['splices', 'perforation', 'counterfoil', 'monolith-cascade-53', 'noir-ledger-12']
    },
    'new-wave': {
      u: 'plan', l: ['12col', 'flow'], s: ['playful', 'swiss'], p: ['primary', 'cobalt'], m: ['wave'],
      t: ['bauhaus-ledger-2x6', 'supergraphic-27', 'index-twelve', 'monolith-cascade-53', 'axon-metropolis']
    },
    'typecase': {
      u: 'plan', l: ['2wk', 'matrix'], s: ['craft', 'swiss'], p: ['primary', 'earth'], m: ['rules'],
      t: ['bauhaus-ledger-2x6', 'perforation', 'splices', 'atelier-blocks-4x3', 'counterfoil']
    },
    'staves': {
      u: 'plan', l: ['4q', '12col'], s: ['swiss', 'playful'], p: ['primary', 'earth'], m: ['rules'],
      t: ['quarter-towers-4', 'plan-view', 'playbook', 'atelier-blocks-4x3', 'four-seasons-frieze']
    },
    'tabs': {
      u: 'plan', l: ['12row'], s: ['craft', 'swiss'], p: ['primary', 'signal'], m: ['rules'],
      t: ['swiss-matrix-37', 'register', 'index-twelve', 'psyche-horizon', 'playbook']
    },
    'postmark': {
      u: 'plan', l: ['12col', 'agenda'], s: ['craft', 'swiss'], p: ['earth', 'signal'], m: ['rules'],
      t: ['noir-ledger-12', 'vermilion-broadsheet', 'atelier-blocks-4x3', 'bauhaus-ledger-2x6', 'parallel']
    },
    'railway': {
      u: 'plan', l: ['12col', 'flow'], s: ['swiss', 'playful'], p: ['primary', 'cobalt'], m: ['transit', 'rules'],
      t: ['signal-transit', 'neon-ribbon-53', 'swiss-matrix-37', 'twelve-faces', 'axon-metropolis']
    },

    // --- signal (Signal) ---
    'signal-wiretower': {
      u: 'art', l: ['agenda'], s: ['draft', 'arch'], p: ['signal', 'mono'], m: ['rules'],
      t: ['monolith-axon', 'cantilever-study', 'axon-metropolis', 'monolith-31', 'fault']
    },
    'signal-transit': {
      u: 'art', l: ['agenda'], s: ['draft', 'mech'], p: ['cobalt', 'mono'], m: ['transit', 'rules'],
      t: ['railway', 'track', 'rationalist-sheet', 'chronicle-31', 'membrane']
    },
    'signal-wavefield': {
      u: 'art', l: ['flow'], s: ['draft', 'optic'], p: ['signal', 'mono'], m: ['wave', 'hatch', 'seasons'],
      t: ['advection', 'fault', 'undula-wave', 'mono-kinetik', 'helical-torsion']
    },
    'signal-scanline': {
      u: 'art', l: ['agenda'], s: ['optic', 'draft'], p: ['dark', 'acid'], m: ['dots', 'hatch'],
      t: ['interval', 'spore', 'kinetic-moire', 'afterimage', 'obsidian-punch-28']
    },
    'signal-circuit': {
      u: 'art', l: ['matrix', 'flow'], s: ['mech', 'draft'], p: ['earth', 'mono'], m: ['transit', 'rules'],
      t: ['turntable-draft', 'epicycle', 'quarter-towers-4', 'neon-ribbon-53', 'plan-view']
    },

    // --- architecture (Built forms) ---
    'monolith-axon': {
      u: 'art', l: ['7col'], s: ['arch', 'sculpt'], p: ['signal', 'mono'], m: ['hatch', 'rules'],
      t: ['cantilever-study', 'atelier-axon', 'signal-wiretower', 'torsion-sheets', 'fault']
    },
    'penrose-foundry': {
      u: 'art', l: ['7col'], s: ['arch', 'sculpt'], p: ['mono'], m: ['hatch'],
      t: ['vasarely-matrix', 'modular-rack', 'cantilever-study', 'molten-meridian', 'woodcut-timberline']
    },
    'la-muralla': {
      u: 'art', l: ['7col'], s: ['arch', 'print'], p: ['earth', 'primary'], m: ['arch-frame'],
      t: ['dusk-archway', 'terracotta-herbarium', 'shin-hanga-vista', 'citrus-orchard', 'matisse-cutouts']
    },
    'domino-pavilion': {
      u: 'art', l: ['agenda'], s: ['arch', 'playful'], p: ['earth', 'primary'], m: ['rules'],
      t: ['chronicle-31', 'ridge-panorama', 'color-field', 'bauhaus-loom', 'citrus-orchard']
    },
    'nocturne-blueprint': {
      u: 'art', l: ['7col'], s: ['arch', 'draft'], p: ['dark', 'cobalt'], m: ['rules'],
      t: ['nocturne-arch', 'aegean-botanica', 'pelagic-nocturne', 'cantilever-study', 'glasshouse']
    },
    'twelve-towers': {
      u: 'art', l: ['matrix'], s: ['arch', 'print'], p: ['earth'], m: ['seasons'],
      t: ['atelier-axon', 'botanical-year-arch', 'four-seasons-frieze', 'shin-hanga-vista', 'supergraphic-27']
    },
    'escher-year': {
      u: 'art', l: ['matrix'], s: ['arch', 'sculpt'], p: ['dark', 'signal'], m: ['hatch'],
      t: ['helical-torsion', 'mono-kinetik', 'fluted-refraction', 'glasshouse', 'obsidian-punch-28']
    },
    'axon-metropolis': {
      u: 'art', l: ['12col'], s: ['arch', 'draft'], p: ['cobalt', 'signal'], m: ['rules'],
      t: ['signal-wiretower', 'four-seasons-frieze', 'index-twelve', 'railway', 'new-wave']
    },

    // --- optics (Optical studies) ---
    'undula-wave': {
      u: 'art', l: ['7col'], s: ['optic', 'swiss'], p: ['signal', 'mono'], m: ['wave'],
      t: ['drift', 'quicksilver', 'advection', 'monolith-31', 'signal-wavefield']
    },
    'bauhaus-loom': {
      u: 'hybrid', l: ['7col'], s: ['optic', 'print'], p: ['earth', 'primary'], m: ['serif-cooper', 'hatch'],
      t: ['color-field', 'citrus-orchard', 'modular-rack', 'domino-pavilion', 'atelier-blocks-4x3']
    },
    'kinetic-moire': {
      u: 'art', l: ['7col'], s: ['optic'], p: ['dark', 'acid'], m: ['hatch'],
      t: ['afterimage', 'signal-scanline', 'spore', 'glasshouse', 'concertina']
    },
    'chroma-vortex': {
      u: 'art', l: ['7col'], s: ['optic', 'playful'], p: ['primary'], m: ['serif-cooper', 'wave'],
      t: ['long-weekend', 'matisse-cutouts', 'color-field', 'vertical-tempo', 'field-trip']
    },
    'supergraphic-27': {
      u: 'hybrid', l: ['matrix'], s: ['swiss', 'playful'], p: ['primary'], m: ['type-hero'],
      t: ['bauhaus-ledger-2x6', 'overcrank', 'new-wave', 'playbook', 'twelve-faces']
    },
    'vasarely-matrix': {
      u: 'art', l: ['matrix'], s: ['optic', 'sculpt'], p: ['earth'], m: ['hatch'],
      t: ['penrose-foundry', 'turntable-draft', 'atelier-blocks-4x3', 'molten-meridian', 'twelve-towers']
    },
    'mono-kinetik': {
      u: 'art', l: ['12col'], s: ['optic', 'swiss'], p: ['dark', 'mono'], m: ['hatch'],
      t: ['helical-torsion', 'escher-year', 'interval', 'fluted-refraction', 'signal-wavefield']
    },
    'psyche-horizon': {
      u: 'art', l: ['12row'], s: ['optic', 'playful'], p: ['primary'], m: ['wave'],
      t: ['tabs', 'swiss-matrix-37', 'twelve-faces', 'harvest-tapestry', 'dusk-archway']
    },

    // --- garden (Paper garden) ---
    'matisse-cutouts': {
      u: 'art', l: ['7col'], s: ['print', 'playful', 'craft'], p: ['primary', 'earth'], m: ['flora', 'serif-cooper'],
      t: ['field-trip', 'shin-hanga-vista', 'la-muralla', 'chroma-vortex', 'color-field']
    },
    'citrus-orchard': {
      u: 'hybrid', l: ['7col'], s: ['print'], p: ['earth'], m: ['flora', 'serif-cooper'],
      t: ['ridge-panorama', 'bauhaus-loom', 'color-field', 'bodoni-folio', 'domino-pavilion']
    },
    'terracotta-herbarium': {
      u: 'art', l: ['7col'], s: ['print'], p: ['earth'], m: ['flora'],
      t: ['dusk-archway', 'la-muralla', 'shin-hanga-vista', 'bodoni-folio', 'woodcut-timberline']
    },
    'aegean-botanica': {
      u: 'art', l: ['7col'], s: ['print'], p: ['dark', 'cobalt'], m: ['flora'],
      t: ['pelagic-nocturne', 'nocturne-blueprint', 'nocturne-arch', 'glasshouse', 'kinetic-moire']
    },
    'botanical-year-arch': {
      u: 'art', l: ['matrix'], s: ['print'], p: ['earth'], m: ['flora', 'arch-frame', 'seasons'],
      t: ['four-seasons-frieze', 'twelve-towers', 'dusk-archway', 'atelier-blocks-4x3', 'la-muralla']
    },
    'harvest-tapestry': {
      u: 'art', l: ['matrix'], s: ['print'], p: ['earth'], m: ['flora', 'arch-frame', 'seasons'],
      t: ['four-seasons-frieze', 'atelier-blocks-4x3', 'psyche-horizon', 'playbook', 'twelve-towers']
    },

    // --- editorial (Type studies) ---
    'bodoni-folio': {
      u: 'plan', l: ['7col'], s: ['swiss'], p: ['signal', 'earth'], m: ['serif-cooper', 'rules'],
      t: ['marginalia', 'atelier-blocks-4x3', 'dusk-archway', 'daybook', 'terracotta-herbarium']
    },
    'monolith-31': {
      u: 'hybrid', l: ['7col'], s: ['swiss'], p: ['signal', 'mono'], m: ['type-hero'],
      t: ['undula-wave', 'marginalia', 'signal-wiretower', 'torsion-sheets', 'drift']
    },
    'rationalist-sheet': {
      u: 'plan', l: ['7col'], s: ['swiss', 'draft'], p: ['cobalt'], m: ['rules'],
      t: ['reservoir', 'section-a', 'modular-rack', 'signal-transit', 'track']
    },
    'chronicle-31': {
      u: 'plan', l: ['agenda'], s: ['swiss', 'draft'], p: ['earth'], m: ['rules', 'transit'],
      t: ['track', 'domino-pavilion', 'ridge-panorama', 'soundings', 'signal-transit']
    },
    'vermilion-broadsheet': {
      u: 'plan', l: ['agenda'], s: ['swiss', 'craft'], p: ['signal', 'earth'], m: ['serif-cooper', 'rules'],
      t: ['daybook', 'atelier', 'field-trip', 'postmark', 'woodcut-timberline']
    },
    'nocturne-arch': {
      u: 'art', l: ['7col'], s: ['swiss', 'print'], p: ['dark', 'earth'], m: ['type-hero', 'serif-cooper', 'arch-frame'],
      t: ['nocturne-blueprint', 'dusk-archway', 'aegean-botanica', 'pelagic-nocturne', 'escher-year']
    },
    'vertical-tempo': {
      u: 'hybrid', l: ['7col'], s: ['swiss'], p: ['signal', 'cobalt'], m: ['type-hero', 'hatch'],
      t: ['section-a', 'chroma-vortex', 'modular-rack', 'penrose-foundry', 'reservoir']
    },
    'color-field': {
      u: 'hybrid', l: ['7col'], s: ['swiss', 'playful'], p: ['primary', 'earth'], m: ['seasons'],
      t: ['long-weekend', 'bauhaus-loom', 'domino-pavilion', 'citrus-orchard', 'twelve-faces']
    },

    // --- landscapes (Landscapes) ---
    'shin-hanga-vista': {
      u: 'art', l: ['7col'], s: ['print'], p: ['earth'], m: ['flora', 'seasons'],
      t: ['terracotta-herbarium', 'la-muralla', 'matisse-cutouts', 'twelve-towers', 'dusk-archway']
    },
    'woodcut-timberline': {
      u: 'art', l: ['7col'], s: ['print'], p: ['mono', 'earth'], m: ['flora', 'hatch'],
      t: ['penrose-foundry', 'vermilion-broadsheet', 'terracotta-herbarium', 'cantilever-study', 'optical-section']
    },
    'pelagic-nocturne': {
      u: 'art', l: ['agenda'], s: ['print'], p: ['dark', 'cobalt'], m: ['wave', 'flora'],
      t: ['aegean-botanica', 'nocturne-blueprint', 'nocturne-arch', 'glasshouse', 'afterimage']
    },
    'dusk-archway': {
      u: 'art', l: ['7col'], s: ['print', 'swiss'], p: ['earth'], m: ['arch-frame', 'serif-cooper', 'wave'],
      t: ['nocturne-arch', 'la-muralla', 'terracotta-herbarium', 'botanical-year-arch', 'bodoni-folio']
    },
    'ridge-panorama': {
      u: 'art', l: ['agenda'], s: ['print'], p: ['earth'], m: ['flora', 'wave'],
      t: ['citrus-orchard', 'domino-pavilion', 'chronicle-31', 'bauhaus-loom', 'soundings']
    },
    'four-seasons-frieze': {
      u: 'art', l: ['12col', '4q'], s: ['print'], p: ['earth'], m: ['flora', 'seasons'],
      t: ['harvest-tapestry', 'botanical-year-arch', 'twelve-towers', 'axon-metropolis', 'staves']
    },

    // --- planners (Annual planners) ---
    'swiss-matrix-37': {
      u: 'plan', l: ['12row'], s: ['swiss', 'draft'], p: ['signal'], m: ['rules'],
      t: ['register', 'section-21', 'index-twelve', 'tabs', 'railway']
    },
    'neon-ribbon-53': {
      u: 'plan', l: ['flow'], s: ['swiss', 'playful'], p: ['acid'], m: ['transit'],
      t: ['relay', 'railway', 'interval', 'signal-circuit', 'obsidian-punch-28']
    },
    'noir-ledger-12': {
      u: 'plan', l: ['12col'], s: ['draft', 'swiss'], p: ['signal', 'mono'], m: ['rules'],
      t: ['parallel', 'folio', 'postmark', 'index-twelve', 'atelier-axon']
    },
    'quarter-towers-4': {
      u: 'plan', l: ['4q'], s: ['draft', 'swiss'], p: ['earth', 'cobalt'], m: ['rules', 'seasons'],
      t: ['plan-view', 'staves', 'blueprint-21', 'section-21', 'signal-circuit']
    },
    'monolith-cascade-53': {
      u: 'plan', l: ['flow'], s: ['swiss', 'draft'], p: ['cobalt', 'signal'], m: ['rules'],
      t: ['parallel', 'perforation', 'folio', 'splices', 'counterfoil']
    },
    'atelier-blocks-4x3': {
      u: 'plan', l: ['matrix'], s: ['swiss', 'print'], p: ['earth'], m: ['serif-cooper', 'rules'],
      t: ['bodoni-folio', 'staves', 'harvest-tapestry', 'vasarely-matrix', 'typecase']
    },
    'obsidian-punch-28': {
      u: 'plan', l: ['4wk', 'flow'], s: ['swiss', 'draft'], p: ['dark', 'acid'], m: ['dots'],
      t: ['interval', 'escher-year', 'signal-scanline', 'glasshouse', 'perforation']
    },
    'bauhaus-ledger-2x6': {
      u: 'plan', l: ['matrix'], s: ['swiss', 'playful'], p: ['primary'], m: ['rules'],
      t: ['supergraphic-27', 'playbook', 'new-wave', 'typecase', 'twelve-faces']
    }
  };

  // Curated taxonomy for named non-numbered archive studies (classic + explore)
  var ARCHIVE_TAXONOMY = {
    'cal01-month-grid-v1': { u: 'plan', l: ['7col'], s: ['swiss', 'draft'], p: ['mono'], m: ['rules'], t: ['cal08-month-strip-v1', 'cal02-week-planner-v1', 'cal03-year-overview-v1', 'prototype-grid-tiles-months'] },
    'cal02-week-planner-v1': { u: 'plan', l: ['agenda', '7col'], s: ['swiss', 'draft'], p: ['mono'], m: ['rules'], t: ['cal01-month-grid-v1', 'prototype-grid-xd1', 'prototype-grid-xd2', 'cal08-month-strip-v1'] },
    'cal03-year-overview-v1': { u: 'plan', l: ['matrix'], s: ['swiss', 'draft'], p: ['mono'], m: ['rules'], t: ['cal04-year-grid-v1', 'prototype-grid-xb1', 'prototype-grid-tiles-months', 'cal01-month-grid-v1'] },
    'cal04-year-grid-v1': { u: 'plan', l: ['matrix'], s: ['swiss', 'draft'], p: ['mono'], m: ['rules'], t: ['cal03-year-overview-v1', 'cal05-year-columns-v1', 'prototype-grid-xb1', 'prototype-grid-tiles-months'] },
    'cal05-year-columns-v1': { u: 'plan', l: ['12col'], s: ['swiss', 'draft'], p: ['mono'], m: ['rules'], t: ['prototype-grid-xd1', 'prototype-grid-xa1', 'cal04-year-grid-v1', 'prototype-grid-xb2'] },
    'cal06-year-linear-v1': { u: 'plan', l: ['flow', '12row'], s: ['swiss', 'draft'], p: ['mono'], m: ['rules'], t: ['prototype-year-grid-variants-1', 'prototype-grid-tiles-run', 'cal06-year-linear-v2', 'prototype-grid-xb2'] },
    'cal06-year-linear-v2': { u: 'plan', l: ['flow', '12row'], s: ['swiss'], p: ['mono'], m: ['rules', 'type-hero'], t: ['cal06-year-linear-v3', 'prototype-grid-xd2', 'prototype-grid-xb3', 'cal06-year-linear-v1'] },
    'cal06-year-linear-v3': { u: 'plan', l: ['2wk', 'flow'], s: ['swiss', 'draft'], p: ['mono'], m: ['rules'], t: ['cal06-year-linear-v2', 'prototype-grid-xd2', 'prototype-grid-xd3', 'prototype-year-grid-variants-3'] },
    'cal07-year-poster-portrait-v1': { u: 'plan', l: ['matrix'], s: ['swiss'], p: ['mono'], m: ['rules'], t: ['prototype-year-quarter-tiles-editorial', 'prototype-grid-xb3', 'cal09-year-strips-12up-v1-3', 'prototype-grid-xc2'] },
    'cal08-month-strip-v1': { u: 'plan', l: ['agenda'], s: ['swiss', 'draft'], p: ['mono'], m: ['rules'], t: ['cal08-month-strip-v2', 'cal01-month-grid-v1', 'cal02-week-planner-v1', 'cal09-year-strips-12up-v1-3'] },
    'cal08-month-strip-v2': { u: 'plan', l: ['agenda'], s: ['swiss', 'draft'], p: ['mono'], m: ['rules'], t: ['cal08-month-strip-v1', 'cal01-month-grid-v1', 'cal06-year-linear-v2', 'cal09-year-strips-12up-v1-3'] },
    'cal09-year-strips-12up-v1-3': { u: 'plan', l: ['matrix', '12col'], s: ['swiss', 'draft'], p: ['mono'], m: ['rules'], t: ['cal09-year-strips-12up-v1-4', 'cal07-year-poster-portrait-v1', 'prototype-grid-xa2', 'prototype-grid-xd3'] },
    'cal09-year-strips-12up-v1-4': { u: 'plan', l: ['matrix', '12col'], s: ['swiss', 'draft'], p: ['mono'], m: ['rules'], t: ['cal09-year-strips-12up-v1-3', 'cal05-year-columns-v1', 'prototype-grid-xa3', 'prototype-year-quarter-tiles'] },
    'prototype-grid-xa1': { u: 'hybrid', l: ['flow', '12row'], s: ['swiss', 'optic'], p: ['cobalt'], m: ['wave'], t: ['prototype-grid-xa2', 'cal05-year-columns-v1', 'prototype-grid-tiles-bands', 'prototype-year-grid-variants-2'] },
    'prototype-grid-xa2': { u: 'hybrid', l: ['flow', 'agenda'], s: ['craft', 'swiss'], p: ['mono'], m: ['wave', 'rules'], t: ['prototype-grid-xd3', 'prototype-grid-xa1', 'cal09-year-strips-12up-v1-3', 'cal06-year-linear-v2'] },
    'prototype-grid-xa3': { u: 'art', l: ['radial'], s: ['optic', 'swiss'], p: ['mono'], m: ['rules'], t: ['prototype-grid-xc2', 'prototype-grid-xa1', 'cal09-year-strips-12up-v1-4', 'prototype-year-grid-variants-5'] },
    'prototype-grid-xb1': { u: 'plan', l: ['12row', 'matrix'], s: ['swiss', 'draft'], p: ['mono'], m: ['rules'], t: ['cal04-year-grid-v1', 'prototype-grid-xb2', 'prototype-year-grid-variants-1', 'prototype-grid-xd1'] },
    'prototype-grid-xb2': { u: 'plan', l: ['flow', 'agenda'], s: ['swiss', 'draft'], p: ['mono'], m: ['rules'], t: ['prototype-grid-xb1', 'cal06-year-linear-v1', 'prototype-grid-xd3', 'prototype-year-grid-variants-4'] },
    'prototype-grid-xb3': { u: 'hybrid', l: ['matrix'], s: ['swiss'], p: ['signal'], m: ['rules'], t: ['prototype-grid-xc3', 'cal07-year-poster-portrait-v1', 'prototype-year-quarter-tiles-editorial', 'prototype-grid-xc1'] },
    'prototype-grid-xc1': { u: 'hybrid', l: ['matrix'], s: ['print', 'playful'], p: ['signal', 'primary'], m: ['rules'], t: ['prototype-grid-xc3', 'prototype-grid-xc2', 'prototype-grid-tiles-bands', 'prototype-year-grid-variants-6'] },
    'prototype-grid-xc2': { u: 'art', l: ['radial', 'matrix'], s: ['playful', 'optic'], p: ['primary'], m: ['seasons'], t: ['prototype-grid-xa3', 'prototype-grid-xc1', 'cal07-year-poster-portrait-v1', 'prototype-year-quarter-tiles'] },
    'prototype-grid-xc3': { u: 'hybrid', l: ['matrix'], s: ['swiss', 'print'], p: ['cobalt', 'signal'], m: ['rules'], t: ['prototype-grid-xc1', 'prototype-grid-xb3', 'cal04-year-grid-v1', 'prototype-year-grid-variants-7'] },
    'prototype-grid-xd1': { u: 'plan', l: ['12col', 'flow'], s: ['draft', 'swiss'], p: ['mono'], m: ['rules'], t: ['cal05-year-columns-v1', 'prototype-grid-xd2', 'cal02-week-planner-v1', 'prototype-year-grid-variants-8'] },
    'prototype-grid-xd2': { u: 'plan', l: ['agenda', 'flow'], s: ['draft', 'swiss'], p: ['mono'], m: ['rules'], t: ['prototype-grid-xd3', 'prototype-grid-xd1', 'cal06-year-linear-v3', 'cal02-week-planner-v1'] },
    'prototype-grid-xd3': { u: 'plan', l: ['agenda', '12col'], s: ['draft', 'swiss'], p: ['mono'], m: ['rules'], t: ['prototype-grid-xd2', 'prototype-grid-xa2', 'cal06-year-linear-v3', 'prototype-grid-xb2'] },
    'prototype-grid-tiles-run': { u: 'plan', l: ['flow'], s: ['swiss', 'draft'], p: ['mono'], m: ['rules'], t: ['cal06-year-linear-v1', 'prototype-grid-tiles-bands', 'prototype-year-grid-variants-2', 'prototype-grid-xb2'] },
    'prototype-grid-tiles-bands': { u: 'plan', l: ['12row', 'flow'], s: ['swiss'], p: ['primary'], m: ['rules'], t: ['prototype-grid-tiles-run', 'prototype-grid-tiles-months', 'prototype-grid-xa1', 'prototype-year-grid-variants-4'] },
    'prototype-grid-tiles-months': { u: 'plan', l: ['matrix'], s: ['swiss'], p: ['mono'], m: ['rules'], t: ['cal04-year-grid-v1', 'prototype-grid-tiles-bands', 'prototype-year-quarter-tiles', 'cal03-year-overview-v1'] },
    'prototype-year-quarter-tiles': { u: 'plan', l: ['4q', 'matrix'], s: ['swiss', 'draft'], p: ['mono'], m: ['seasons', 'rules'], t: ['prototype-year-quarter-tiles-editorial', 'prototype-grid-tiles-months', 'cal07-year-poster-portrait-v1', 'cal09-year-strips-12up-v1-4'] },
    'prototype-year-quarter-tiles-editorial': { u: 'plan', l: ['4q', 'matrix'], s: ['swiss'], p: ['earth', 'mono'], m: ['serif-cooper', 'seasons'], t: ['prototype-year-quarter-tiles', 'cal07-year-poster-portrait-v1', 'prototype-grid-xb3', 'cal06-year-linear-v2'] }
  };

  var UTILITY_INDEX = { pen: 0, plan: 1, hybrid: 2, art: 3 };

  var LAYOUT_W = {
    '3wk': 1.65, '2wk': 1.55, '4wk': 1.45, 'fold': 1.55, 'radial': 1.55,
    'wide-wknd': 1.45, '4q': 1.4, '12row': 1.35, '12col': 1.25, 'agenda': 1.25,
    'flow': 1.0, 'matrix': 0.9, '7col': 0.85
  };

  var STYLE_W = {
    'mech': 1.35, 'craft': 1.3, 'print': 1.3, 'playful': 1.25, 'arch': 1.25,
    'sculpt': 1.25, 'optic': 1.2, 'draft': 1.15, 'swiss': 1.0
  };

  var PALETTE_W = {
    'acid': 1.35, 'dark': 1.3, 'cobalt': 1.2, 'primary': 1.15,
    'signal': 1.1, 'earth': 1.1, 'mono': 1.0
  };

  var MOTIF_W = {
    'arch-frame': 1.4, 'transit': 1.35, 'flora': 1.35, 'type-hero': 1.3,
    'serif-cooper': 1.25, 'wave': 1.25, 'seasons': 1.2, 'dots': 1.2,
    'hatch': 1.15, 'rules': 0.95
  };

  var STOPWORDS = {
    'the': 1, 'and': 1, 'for': 1, 'with': 1, 'from': 1, 'each': 1, 'that': 1, 'this': 1,
    'into': 1, 'over': 1, 'above': 1, 'below': 1, 'under': 1, 'along': 1, 'across': 1,
    'through': 1, 'down': 1, 'one': 1, 'two': 1, 'three': 1, 'four': 1, 'six': 1,
    'seven': 1, 'twelve': 1, 'year': 1, 'month': 1, 'months': 1, 'week': 1, 'weeks': 1,
    'day': 1, 'days': 1, 'date': 1, 'dates': 1, '2027': 1, 'calendar': 1, 'sheet': 1,
    'page': 1, 'wall': 1, 'study': 1, 'studies': 1, 'existing': 1, 'typst': 1,
    'collection': 1, 'native': 1, 'edition': 1, 'keeps': 1, 'original': 1, 'margins': 1,
    'type': 1, 'scale': 1, 'every': 1, 'its': 1, 'their': 1, 'are': 1, 'has': 1, 'have': 1
  };

  // Precompute symmetric curated peer maps for fast O(1) lookup.
  var PEER_DIRECT = Object.create(null);
  var PEER_REVERSE = Object.create(null);

  function indexPeers(table) {
    var keys = Object.keys(table);
    for (var i = 0; i < keys.length; i++) {
      var a = keys[i];
      var list = table[a].t;
      if (!list || !list.length) continue;
      if (!PEER_DIRECT[a]) PEER_DIRECT[a] = Object.create(null);
      for (var j = 0; j < list.length; j++) {
        var b = list[j];
        var w = Math.max(0.18, 0.36 - j * 0.03);
        PEER_DIRECT[a][b] = w;
        if (!PEER_REVERSE[b]) PEER_REVERSE[b] = Object.create(null);
        var rw = Math.max(0.14, 0.26 - j * 0.025);
        if (!PEER_REVERSE[b][a] || rw > PEER_REVERSE[b][a]) {
          PEER_REVERSE[b][a] = rw;
        }
      }
    }
  }
  indexPeers(TAXONOMY);
  indexPeers(ARCHIVE_TAXONOMY);

  function fnv1a(str) {
    var h = 0x811c9dc5;
    for (var i = 0; i < str.length; i++) {
      h ^= str.charCodeAt(i);
      h = Math.imul(h, 0x01000193);
    }
    return h >>> 0;
  }

  function unitHash(a, b) {
    return (fnv1a(a + '\u0000' + b) % 100000) / 100000;
  }

  function itemId(item) {
    if (!item || typeof item !== 'object') return '';
    if (typeof item.id === 'string' && item.id) return item.id;
    if (typeof item.slug === 'string' && item.slug) return item.slug;
    if (typeof item.title === 'string' && item.title) return item.title;
    return '';
  }

  function itemSlug(item) {
    if (!item || typeof item !== 'object') return '';
    if (typeof item.slug === 'string' && item.slug) return item.slug;
    var id = typeof item.id === 'string' ? item.id : '';
    if (!id) return '';
    var slash = id.lastIndexOf('/');
    return slash >= 0 ? id.slice(slash + 1) : id;
  }

  function tokenize(text) {
    var out = Object.create(null);
    if (typeof text !== 'string' || !text) return out;
    var parts = text.toLowerCase().match(/[a-z][a-z0-9]{2,}/g);
    if (!parts) return out;
    for (var i = 0; i < parts.length; i++) {
      var w = parts[i];
      if (!STOPWORDS[w]) out[w] = 1;
    }
    return out;
  }

  function stockLuminance(item) {
    var hex = item && item.stocks && item.stocks.original;
    if (typeof hex !== 'string' || !/^#?[0-9a-f]{6}$/i.test(hex)) return null;
    var h = hex.charAt(0) === '#' ? hex.slice(1) : hex;
    var r = parseInt(h.slice(0, 2), 16) / 255;
    var g = parseInt(h.slice(2, 4), 16) / 255;
    var b = parseInt(h.slice(4, 6), 16) / 255;
    return 0.299 * r + 0.587 * g + 0.114 * b;
  }

  function paperScale(item) {
    var n = item && item.native;
    if (!Array.isArray(n) || n.length < 2) return null;
    var area = n[0] * n[1];
    if (area < 75000) return 'a4';
    if (area < 165000) return 'a3';
    if (area < 340000) return 'a2';
    if (area < 620000) return 'a1';
    return 'oversize';
  }

  function parseVariantNum(slug) {
    var m = slug.match(/-variants-(\d+)$/);
    return m ? parseInt(m[1], 10) : null;
  }

  function archiveSubfamily(item, slug) {
    var g = item.group || '';
    if (g === 'type') {
      var n = parseVariantNum(slug);
      var orient = item.landscape ? 'L' : 'P';
      return n !== null ? ('type:' + orient + ':' + Math.floor((n - 1) / 8)) : ('type:' + orient);
    }
    if (g === 'lines') {
      var ln = parseVariantNum(slug);
      return ln !== null ? ('lines:' + Math.floor((ln - 1) / 2)) : 'lines';
    }
    if (g === 'explore') {
      var xm = slug.match(/^prototype-grid-x([a-d])/);
      if (xm) return 'explore:x' + xm[1];
      if (slug.indexOf('quarter-tiles') >= 0) return 'explore:quarter';
      if (slug.indexOf('tiles') >= 0) return 'explore:tiles';
      return 'explore:other';
    }
    if (g === 'classic') {
      var cm = slug.match(/^(cal\d+)/);
      return cm ? ('classic:' + cm[1]) : 'classic:other';
    }
    return g || 'default';
  }

  function inferProfile(item, slug) {
    var base = TAXONOMY[slug] || ARCHIVE_TAXONOMY[slug];
    var tokens = tokenize((item.title || '') + ' ' + (item.info || '') + ' ' + (item.series || '') + ' ' + slug.replace(/-/g, ' '));
    var variantNum = parseVariantNum(slug);
    var scale = paperScale(item);
    var lum = stockLuminance(item);

    if (base) {
      return {
        curated: !!TAXONOMY[slug],
        archiveNamed: !!ARCHIVE_TAXONOMY[slug],
        u: base.u,
        l: base.l,
        s: base.s,
        p: base.p,
        m: base.m,
        tokens: tokens,
        variantNum: variantNum,
        scale: scale,
        lum: lum,
        subfamily: TAXONOMY[slug] ? (item.group || slug) : archiveSubfamily(item, slug)
      };
    }

    // Fallback inference for numbered archive studies and any unknown future designs.
    var l = [];
    var s = [];
    var p = [];
    var m = [];
    var u = item.write ? 'pen' : 'plan';
    var g = item.group || '';
    var text = ((item.title || '') + ' ' + (item.info || '') + ' ' + slug).toLowerCase();

    if (g === 'lines' || /linear|fortnight|ribbon|continuous|run\b/.test(text)) {
      l.push('flow', '12row');
      s.push('draft', 'swiss');
      m.push('rules');
    } else if (g === 'type' || /editorial|serif|bodoni|broadsheet|masthead/.test(text)) {
      l.push(item.landscape ? '12row' : 'matrix');
      s.push('swiss');
      m.push('serif-cooper', 'rules');
    } else if (item.kind === 'week') {
      l.push('agenda', '7col');
      s.push('draft', 'swiss');
      m.push('rules');
    } else if (item.kind === 'month') {
      l.push(/strip|agenda|column/.test(text) ? 'agenda' : '7col');
      s.push('swiss');
      m.push('rules');
    } else {
      l.push('matrix');
      s.push('swiss');
      m.push('rules');
    }

    if (/quarter/.test(text)) l.push('4q');
    if (/ring|wheel|radial|clock|gear/.test(text)) { l.push('radial'); s.push('mech'); }
    if (/column|ledger|spalten/.test(text)) l.push('12col');
    if (/weekend|wide/.test(text)) l.push('wide-wknd');
    if (/fold|sleeve|accordion|cut/.test(text)) { l.push('fold'); s.push('craft'); }
    if (/wave|tide|optic|moire|refract|kinetic/.test(text)) { s.push('optic'); m.push('wave'); }
    if (/woodcut|linocut|botanic|flora|garden|landscape/.test(text)) { s.push('print'); m.push('flora'); u = 'art'; }
    if (/axon|isometric|tower|pavilion|blueprint/.test(text)) { s.push('arch'); }

    if (lum !== null && lum < 0.25) {
      p.push('dark');
    } else if (/blue|cobalt|navy|cyan/.test(text)) {
      p.push('cobalt');
    } else if (/red|vermilion|orange|riso/.test(text)) {
      p.push('signal');
    } else if (/colour|color|primary|bauhaus/.test(text)) {
      p.push('primary');
    } else {
      p.push('mono');
    }

    // Give numbered archive editorial/linear variants subtle, deterministic stylistic
    // variation so each study has its own distinct editorial neighborhood.
    if (variantNum !== null && g === 'type') {
      var bucket = variantNum % 4;
      if (bucket === 0) { l.push('12col'); m.push('type-hero'); }
      else if (bucket === 1) { l.push('flow'); s.push('draft'); }
      else if (bucket === 2) { l.push('4q'); p.push('earth'); }
      else { l.push('matrix'); p.push('signal'); }
    } else if (variantNum !== null && g === 'lines') {
      if (variantNum % 2 === 0) l.push('12col');
      else l.push('2wk');
    }

    return {
      curated: false,
      archiveNamed: false,
      u: u,
      l: l,
      s: s,
      p: p,
      m: m,
      tokens: tokens,
      variantNum: variantNum,
      scale: scale,
      lum: lum,
      subfamily: archiveSubfamily(item, slug)
    };
  }

  function weightedDice(a, b, weights) {
    if (!a || !b || !a.length || !b.length) return 0;
    var sumA = 0;
    var sumB = 0;
    var inter = 0;
    var setA = Object.create(null);
    var i, tag, w;
    for (i = 0; i < a.length; i++) {
      tag = a[i];
      if (!setA[tag]) {
        w = weights[tag] || 1;
        setA[tag] = w;
        sumA += w;
      }
    }
    var seenB = Object.create(null);
    for (i = 0; i < b.length; i++) {
      tag = b[i];
      if (!seenB[tag]) {
        seenB[tag] = 1;
        w = weights[tag] || 1;
        sumB += w;
        if (setA[tag]) inter += w;
      }
    }
    return (sumA + sumB) > 0 ? (2 * inter) / (sumA + sumB) : 0;
  }

  function tokenOverlap(a, b) {
    var keysA = Object.keys(a);
    var keysB = Object.keys(b);
    if (!keysA.length || !keysB.length) return 0;
    var inter = 0;
    for (var i = 0; i < keysA.length; i++) {
      if (b[keysA[i]]) inter++;
    }
    return inter === 0 ? 0 : (2 * inter) / (keysA.length + keysB.length);
  }

  function hasTag(arr, tag) {
    return arr && arr.indexOf(tag) >= 0;
  }

  function pairVisualSimilarity(pa, pb) {
    return (
      0.42 * weightedDice(pa.l, pb.l, LAYOUT_W) +
      0.36 * weightedDice(pa.s, pb.s, STYLE_W) +
      0.22 * weightedDice(pa.p, pb.p, PALETTE_W)
    );
  }

  function scoreCandidate(cur, curSlug, curP, cand, candSlug, candP, sameGroupPenalty) {
    var score = 0;
    if (cur.related?.includes(cand.id) || cand.related?.includes(cur.id)) score += .5;
    if (cur.keywords && cand.keywords) {
      score += .06 * Math.min(3, cur.keywords.filter(k=>cand.keywords.includes(k)).length);
    }
    if (cur.styles && cand.styles) {
      score += .055 * cur.styles.filter(function(tag){return cand.styles.includes(tag)}).length;
      if (cur.frames && cand.frames) score += 1.4;
      if (cur.styles.includes('terminal') && cand.styles.includes('terminal')) score += .45;
    }

    // 1. Hand-curated symmetric peer boost
    var dPeer = PEER_DIRECT[curSlug] && PEER_DIRECT[curSlug][candSlug] || 0;
    var rPeer = PEER_REVERSE[curSlug] && PEER_REVERSE[curSlug][candSlug] || 0;
    if (dPeer && rPeer) {
      score += Math.max(dPeer, rPeer) + 0.52;
    } else if (dPeer || rPeer) {
      score += dPeer || rPeer;
    }

    // 2. Utility / functional tier affinity
    var uDist = Math.abs((UTILITY_INDEX[curP.u] || 1) - (UTILITY_INDEX[candP.u] || 1));
    if (uDist === 0) score += 0.30;
    else if (uDist === 1) score += 0.14;
    else if (uDist === 2) score -= 0.08;
    else score -= 0.28;

    if (cur.write && cand.write) score += 0.10;
    else if (!cur.write && !cand.write) score += 0.03;

    // 3. Structural layout similarity
    score += 0.42 * weightedDice(curP.l, candP.l, LAYOUT_W);

    // 4. Visual & typographic style similarity
    score += 0.36 * weightedDice(curP.s, candP.s, STYLE_W);

    // 5. Palette & ground tone similarity
    score += 0.24 * weightedDice(curP.p, candP.p, PALETTE_W);
    var curDark = hasTag(curP.p, 'dark');
    var candDark = hasTag(candP.p, 'dark');
    if (curDark && candDark) score += 0.10;
    else if (curDark !== candDark) score -= 0.05;

    // 6. Distinctive detail motifs
    score += 0.22 * weightedDice(curP.m, candP.m, MOTIF_W);

    // 7. Period, orientation, and flexibility metadata
    if (cur.kind && cand.kind) {
      if (cur.kind === cand.kind) score += 0.20;
      else if ((cur.kind === 'week' && cand.kind === 'month') || (cur.kind === 'month' && cand.kind === 'week')) {
        score += 0.08;
      }
    }
    if (typeof cur.landscape === 'boolean' && typeof cand.landscape === 'boolean' && cur.landscape === cand.landscape) {
      score += (!curP.curated && !candP.curated) ? 0.11 : 0.07;
    }
    if (cur.flex && cand.flex) score += 0.02;

    // 8. Lexical overlap on title/description
    var lexWeight = (curP.curated && candP.curated) ? 0.10 : 0.20;
    score += lexWeight * tokenOverlap(curP.tokens, candP.tokens);

    // 9. Native paper scale / stock luminance (especially helpful for archive items)
    if (curP.scale && candP.scale) {
      if (curP.scale === candP.scale) score += 0.12;
    }
    if (!curP.curated && !candP.curated && curP.lum !== null && candP.lum !== null) {
      score += 0.06 * (1 - Math.abs(curP.lum - candP.lum));
    }

    // 10. Archive variant-number proximity & personalization spread
    if (curP.variantNum !== null && candP.variantNum !== null && cur.group === cand.group) {
      var diff = Math.abs(curP.variantNum - candP.variantNum);
      if (diff >= 1 && diff <= 3) score += 0.08 - diff * 0.015;
    }

    // 11. Avoid over-favoring current's own family
    if (cur.group && cand.group && cur.group === cand.group) {
      score -= sameGroupPenalty;
    }

    // 12. Deterministic, input-order-independent personalization & tie-breaker
    var curKey = itemId(cur) || curSlug;
    var candKey = itemId(cand) || candSlug;
    var jitterScale = (!curP.curated && !curP.archiveNamed) ? 0.09 : 0.008;
    score += jitterScale * unitHash(curKey, candKey);

    return score;
  }

  function relatedDesigns(items, current, limit) {
    if (!Array.isArray(items) || !items.length || current === null || current === undefined) {
      return [];
    }

    var maxCount = limit === undefined ? 6 : Math.floor(Number(limit));
    if (!isFinite(maxCount) || maxCount <= 0) return [];

    // Allow passing either an item object or a slug/id string for current.
    var cur = null;
    if (typeof current === 'string') {
      for (var i = 0; i < items.length; i++) {
        var it = items[i];
        if (it && (itemId(it) === current || itemSlug(it) === current)) {
          cur = it;
          break;
        }
      }
      if (!cur) cur = { id: current, slug: current };
    } else if (typeof current === 'object') {
      cur = current;
    } else {
      return [];
    }

    var curId = itemId(cur);
    var curSlug = itemSlug(cur);
    var curP = inferProfile(cur, curSlug);

    // Filter out current and deduplicate by canonical id while preserving exact original item objects.
    var seenIds = Object.create(null);
    if (curId) seenIds[curId] = 1;

    var eligible = [];
    var distinctGroups = Object.create(null);
    var groupTotal = 0;

    for (var j = 0; j < items.length; j++) {
      var cand = items[j];
      if (!cand || typeof cand !== 'object') continue;
      if (cand === cur) continue;
      var cid = itemId(cand);
      var cslug = itemSlug(cand);
      if (cid && seenIds[cid]) continue;
      if (!cid && curSlug && cslug === curSlug) continue;
      if (cid) seenIds[cid] = 1;

      var g = cand.group || ('__ungrouped_' + (cid || j));
      if (!distinctGroups[g]) {
        distinctGroups[g] = 1;
        groupTotal++;
      }
      eligible.push({
        item: cand,
        id: cid || cslug || String(j),
        slug: cslug,
        group: g,
        profile: inferProfile(cand, cslug),
        baseScore: 0
      });
    }

    if (!eligible.length) return [];

    var target = Math.min(maxCount, eligible.length);
    var strictFamilyCap = groupTotal >= target;
    var maxPerGroup = strictFamilyCap ? 1 : Math.max(1, Math.ceil(target / Math.max(1, groupTotal)));
    var sameGroupPenalty = strictFamilyCap ? 0.20 : 0.08;

    for (var k = 0; k < eligible.length; k++) {
      var entry = eligible[k];
      entry.baseScore = scoreCandidate(cur, curSlug, curP, entry.item, entry.slug, entry.profile, sameGroupPenalty);
    }

    // Canonical deterministic pre-sort (independent of original items array order).
    eligible.sort(function (a, b) {
      if (b.baseScore !== a.baseScore) return b.baseScore - a.baseScore;
      return a.id < b.id ? -1 : a.id > b.id ? 1 : 0;
    });

    // Greedy diverse selection: enforce family diversity + gentle MMR redundancy damping.
    var picked = [];
    var used = Object.create(null);
    var groupCounts = Object.create(null);
    var subfamCounts = Object.create(null);

    while (picked.length < target) {
      var bestIdx = -1;
      var bestAdj = -Infinity;

      // Determine whether any unused candidate still satisfies the per-group cap.
      var hasUnderCap = false;
      for (var c = 0; c < eligible.length; c++) {
        if (used[c]) continue;
        if ((groupCounts[eligible[c].group] || 0) < maxPerGroup) {
          hasUnderCap = true;
          break;
        }
      }

      for (var idx = 0; idx < eligible.length; idx++) {
        if (used[idx]) continue;
        var candEntry = eligible[idx];
        var gCount = groupCounts[candEntry.group] || 0;
        if (hasUnderCap && gCount >= maxPerGroup) continue;

        var adj = candEntry.baseScore;

        // Strong penalty for repeating any family when caps are relaxed or > 1
        if (gCount > 0) {
          adj -= 0.28 * gCount;
        }

        // Sub-family diversity (keeps archive studies varied across sub-series)
        var sf = candEntry.profile.subfamily;
        var sfCount = subfamCounts[sf] || 0;
        if (sfCount > 0) {
          adj -= 0.16 * sfCount;
        }

        // Gentle MMR redundancy damping against already-picked items
        if (picked.length > 0) {
          var maxRedundancy = 0;
          for (var p = 0; p < picked.length; p++) {
            var sim = pairVisualSimilarity(candEntry.profile, picked[p].profile);
            if (sim > maxRedundancy) maxRedundancy = sim;
          }
          adj -= 0.08 * maxRedundancy;
        }

        if (adj > bestAdj || (adj === bestAdj && bestIdx >= 0 && candEntry.id < eligible[bestIdx].id)) {
          bestAdj = adj;
          bestIdx = idx;
        }
      }

      if (bestIdx < 0) break;
      used[bestIdx] = 1;
      var chosen = eligible[bestIdx];
      picked.push(chosen);
      groupCounts[chosen.group] = (groupCounts[chosen.group] || 0) + 1;
      subfamCounts[chosen.profile.subfamily] = (subfamCounts[chosen.profile.subfamily] || 0) + 1;
    }

    var result = [];
    for (var r = 0; r < picked.length; r++) {
      result.push(picked[r].item);
    }
    return result;
  }

  // The static catalog can expose the same signals without a browser runtime.
  root.designKeywords = function (item) {
    var p = Object.prototype.hasOwnProperty.call(TAXONOMY,item.id) && TAXONOMY[item.id];
    return p ? [].concat(p.l, p.s, p.p, p.m) : [];
  };
  root.relatedDesigns = relatedDesigns;
})(typeof window !== 'undefined' ? window : globalThis);
