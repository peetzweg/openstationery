/**
 * Comprehensive verification suite for edition27/browser/related.js.
 * Tests all main gallery designs (extracted from docs/index.html).
 */
import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import { resolve, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import vm from 'node:vm';

const here = dirname(fileURLToPath(import.meta.url));
const repoRoot = resolve(here, '..', '..');

const scriptSrc = await readFile(resolve(here, 'related.js'), 'utf8');

// 1. Classic script checks: no ESM syntax or fetch
assert(!/^\s*(import|export)\b/m.test(scriptSrc), 'related.js must not use ESM import/export syntax');
assert(!/\bfetch\s*\(/.test(scriptSrc), 'related.js must not call fetch()');

// Load into an isolated classic-script VM context with a simulated browser window
const sandbox = { window: {} };
sandbox.globalThis = sandbox;
vm.createContext(sandbox);
new vm.Script(scriptSrc, { filename: 'related.js' }).runInContext(sandbox);

const relatedDesigns = sandbox.window.relatedDesigns;
assert.equal(typeof relatedDesigns, 'function', 'window.relatedDesigns must be a function');

// 2. Load main items from docs/index.html
const indexHtml = await readFile(resolve(repoRoot, 'docs/index.html'), 'utf8');
const match = indexHtml.match(/const\s+\{[^}]*items[^}]*\}\s*=\s*(\{[\s\S]*?\});/);
assert(match, 'Could not extract catalog JSON from docs/index.html');
const mainData = JSON.parse(match[1]);
const mainItems = mainData.items;
assert(mainItems.length>=110);

// Helper: deterministic Fisher-Yates shuffle
function shuffled(arr, seed = 42) {
  const copy = arr.slice();
  let s = seed >>> 0;
  for (let i = copy.length - 1; i > 0; i--) {
    s = (Math.imul(s, 1664525) + 1013904223) >>> 0;
    const j = s % (i + 1);
    const tmp = copy[i];
    copy[i] = copy[j];
    copy[j] = tmp;
  }
  return copy;
}

// 4. Edge cases & contract invariants
assert.equal(relatedDesigns([], mainItems[0]).length, 0);
assert.equal(relatedDesigns(null, mainItems[0]).length, 0);
assert.equal(relatedDesigns(mainItems, null).length, 0);
assert.equal(relatedDesigns(mainItems, mainItems[0], 0).length, 0);
assert.equal(relatedDesigns(mainItems, mainItems[0], -3).length, 0);
assert.equal(relatedDesigns([mainItems[0]], mainItems[0], 6).length, 0);
assert.equal(relatedDesigns(mainItems, mainItems[0], 1).length, 1);
assert.equal(relatedDesigns(mainItems, mainItems[0], 12).length, 12);
assert.equal(relatedDesigns(mainItems, mainItems[0], 500).length, mainItems.length-1);

// String slug/id lookup support
const byObj = [...relatedDesigns(mainItems, mainItems.find(x => x.id === 'blueprint-21'), 6)];
const bySlug = [...relatedDesigns(mainItems, 'blueprint-21', 6)];
assert.deepEqual(bySlug, byObj, 'Passing slug string should match passing item object');

// Non-mutation check
const beforeSnapshot = JSON.stringify(mainItems);
relatedDesigns(mainItems, mainItems[0], 6);
assert.equal(JSON.stringify(mainItems), beforeSnapshot, 'Input items array must not be mutated');

// 5. Exhaustive test over ALL main designs
const mainById = new Map(mainItems.map(it => [it.id, it]));
const mainShuffled = shuffled(mainItems, 1337);
const mainFreq = new Map();
const mainRecSets = new Map();
let totalSameGroup = 0;

for (const item of mainItems) {
  const recs = relatedDesigns(mainItems, item);
  assert.equal(recs.length, 6, `${item.id}: expected 6 recommendations`);

  // Original object identity, no self, no duplicates
  const seen = new Set();
  const groups = new Set();
  for (const r of recs) {
    assert(mainItems.includes(r), `${item.id}: returned item is not an original reference`);
    assert.notEqual(r, item, `${item.id}: must not include current item`);
    assert.notEqual(r.id, item.id, `${item.id}: must not include same id`);
    assert(!seen.has(r.id), `${item.id}: duplicate recommendation ${r.id}`);
    seen.add(r.id);
    groups.add(r.group);
    if (r.group === item.group) totalSameGroup++;
    mainFreq.set(r.id, (mainFreq.get(r.id) || 0) + 1);
  }

  // Strict family diversity across all 6 recommendations (19 families available)
  assert.equal(groups.size, 6, `${item.id}: expected 6 distinct families, got ${groups.size} (${recs.map(r => r.group).join(', ')})`);

  // Determinism & stability under input shuffling
  const recsAgain = relatedDesigns(mainItems, item);
  assert.deepEqual(recsAgain, recs, `${item.id}: non-deterministic repeat call`);
  const recsShuffled = relatedDesigns(mainShuffled, item);
  assert.deepEqual(recsShuffled.map(r => r.id), recs.map(r => r.id), `${item.id}: order changed when items array was shuffled`);

  mainRecSets.set(item.id, recs.map(r => r.id));
}

// Verify personalization: every design has a unique recommendation list (no generic static list)
const uniqueMainLists = new Set([...mainRecSets.values()].map(a => a.join(',')));
assert.equal(uniqueMainLists.size, mainItems.length, `Expected distinct recommendation lists, got ${uniqueMainLists.size}`);

// Verify healthy catalog coverage and no extreme popularity collapse
const maxMainFreq = Math.max(...mainFreq.values());
assert(mainFreq.size >= 85, `Expected broad catalog coverage (>=85 recommended), got ${mainFreq.size}`);
assert(maxMainFreq <= 24, `No single item should dominate (>24 appearances), got max ${maxMainFreq}`);

// 6. Verify clear close siblings for the 6 named user picks
const expectedCloseSiblings = {
  'blueprint-21': ['section-21', 'tide-21', 'relay'],
  'section-21': ['blueprint-21', 'tide-21', 'relay'],
  'reservoir': ['long-weekend', 'date-wheel', 'section-a'],
  'carbon-copy': ['slipcase', 'fins', 'membrane'],
  'register': ['section-21', 'blueprint-21', 'swiss-matrix-37'],
  'perforation': ['splices', 'counterfoil', 'day-train']
};

console.log('\n--- User Pick Recommendations ---');
for (const [slug, mustInclude] of Object.entries(expectedCloseSiblings)) {
  const cur = mainById.get(slug);
  assert(cur, `Missing pick ${slug}`);
  const recs = relatedDesigns(mainItems, cur, 6);
  const recIds = recs.map(r => r.id);
  console.log(`${cur.title} (${cur.group}, ${cur.kind}/${cur.landscape ? 'L' : 'P'}):`);
  console.log('  -> ' + recs.map(r => `${r.title} [${r.group}]`).join(' | '));
  for (const sib of mustInclude) {
    assert(recIds.includes(sib), `${slug}: expected close sibling ${sib} in top 6, got [${recIds.join(', ')}]`);
  }
}

// Single-family subset gracefully relaxes cap without dropping results
const formsOnly = mainItems.filter(x => x.group === 'forms');
const formsRecs = relatedDesigns(formsOnly, formsOnly[0], 6);
assert.equal(formsRecs.length, 6, 'Single-family subset should still return 6 items');
assert(!formsRecs.includes(formsOnly[0]), 'Single-family subset must exclude current');

// Performance check (all catalog calls)
const t0 = performance.now();
for (const it of mainItems) relatedDesigns(mainItems, it, 6);
const elapsedMs = performance.now() - t0;

console.log('\n--- Summary Metrics ---');
console.log(`Main catalog: 100% 6/6 distinct families, ${uniqueMainLists.size} unique lists, coverage=${mainFreq.size}, maxFreq=${maxMainFreq}, avgSameFamily=${(totalSameGroup / mainItems.length).toFixed(2)}`);
console.log(`Benchmark: ${elapsedMs.toFixed(1)} ms`);
console.log('ALL TESTS PASSED');
