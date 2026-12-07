# Using Cookbook Samples for Development and Testing

**Location:** `meta/docs/eicon/sample_coockbooks/` and `meta/docs/connecx/samples/`  
**Updated:** 2026-11-20

## eikon Samples

Three production cookbooks, never committed to the repo. Use locally for testing.

### E1S Sample (`e1SGMEUXXXXXX-001C.cbr`, 2.5 MB)

**Configuration name:** `e1SGMEUXXXXXX-001C`  
**Oven model:** E1S (Standard layout, old)  
**Content:**
- 27 recipes
- 6 categories (flat, no nesting)
- 2 languages (`en_GB`, `en_US`)
- 27 user icons
- Capacity: 1,024 recipe slots

**Use for:**
- Basic Standard layout tests
- Flat category handling
- Language slot parsing
- Icon extraction
- Recipe-order list validation

### E2S Sample (`e2SGMUKXXXXXX-001C.cbr`, 2.5 MB)

**Configuration name:** `e2SGMUKXXXXXX-001C`  
**Oven model:** E2S (Standard layout, newer)  
**Content:**
- 45 recipes (more than E1S)
- 9 categories (flat)
- 2 languages (`en_GB`, `en_US`)
- 36 user icons (fewer than recipes; icons are reused)
- Capacity: 1,024 recipe slots

**Use for:**
- Icon deduplication
- More complex Standard layouts
- Sparse recipe slots
- Higher recipe and category counts

### STAR Sample (`menu-Fall-24-25-US-Ver1.cbr`, 1.7 MB)

**Configuration name:** `Fall-24-25-US-Ver1.cbr`  
**Oven model:** E2S STAR (nested layout, current)  
**Content:**
- 64 recipes (at capacity)
- 40 categories (hierarchical: groups → products → recipes)
- 1 language (`en_US`)
- 40 user icons
- Capacity: 512 recipe slots, 75 category groups

**Use for:**
- STAR nested category tree interpretation (ADR-0011)
- Recipes outside categories (falls back in conneX)
- Sparse slots and sparse trees
- Heater-off stages
- Long recipe names (>20 chars when lines joined)
- Long instruction text (>30 chars)
- Recipes at the capacity boundary

**Key for STAR testing:** The Fall file already appears in the project's source materials (D10 in sources.md). This note's inventory observation (E1S/E2S) are new for this dev environment.

---

## conneX Samples

Two conneX packages in ZIP format.

### Latest Sample (`v5 - latest/package-*.mccb`)

**Version:** V5 (current format)  
**File:** `package-20261911114531.mccb` (precise version varies)  
**Contains:**
- Manifest (`manifest.json`)
- Recipe file (`.cbr.json` with recipes and menus)
- Settings file (JSON)
- Images and optional audio

**Use for:**
- conneX ZIP structure validation
- JSON schema tests
- Round-trip verification
- Asset path and resource enumeration

### Previous Version Sample (`prevous_versions/WAWA-cookbook-slow-UI.mccb`)

**Version:** Older format  
**Use for:**
- Schema version compatibility checks
- Migration testing
- Backwards compatibility

---

## How to Load and Inspect

### In the Gallery (Web App)

```bash
cd menu-manager
pnpm --filter @menu-connect/web dev  # Port 5173
# Open http://localhost:5173
# "Gallery" > "Pick a file"
# Select a .cbr or .mccb
# See raw parsed data displayed
```

**What it shows:**
- For `.mccb`: Extracted JSON files and asset paths
- For `.cbr`: Header metadata, recipe list, categories, parameters as text

### Programmatically in Tests

**conneX:**
```typescript
import { readMccbPackage } from '@menu-connect/formats';
import fs from 'fs/promises';

const buffer = await fs.readFile('./meta/docs/connecx/samples/v5 - latest/package-*.mccb');
const blob = new File([buffer], 'test.mccb', { type: 'application/zip' });
const result = await readMccbPackage(blob);

if (result.ok) {
  console.log(result.value.json.manifest);
}
```

**eikon (unstaged):**
```typescript
import { readCbrFile } from '@menu-connect/formats';
import fs from 'fs/promises';

const buffer = await fs.readFile('./meta/docs/eicon/sample_coockbooks/e1SGMEUXXXXXX-001C.cbr');
const blob = new File([buffer], 'test.cbr');
const result = readCbrFile(blob);

if (result.ok) {
  console.log(result.value.layout);           // 'standard'
  console.log(result.value.recipes.length);   // 27
  console.log(result.value.categories.length); // 6
}
```

---

## What Not To Do

### ❌ Never Commit These Files

Customer cookbooks contain:
- Proprietary recipes
- Branding and menus
- Oven device IDs and settings
- Potentially sensitive information

**Keep them locally only.** Add to `.gitignore` if not already listed.

### ❌ Never Extract or Print Raw Parameters

The eikon binary specification identifies parameter IDs 23–26 as passwords. All three local samples have non-empty values in IDs 24–25.

```typescript
// ❌ BAD: Don't do this
const parameters = readCbrFile(blob).value.parameters;
console.log(parameters); // Could leak password bytes

// ✅ OK: Mask password fields
const safe = new Map();
for (const [id, param] of parameters) {
  if (![23, 24, 25, 26].includes(id)) {
    safe.set(id, param);
  }
}
```

### ❌ Never Silently Modify Values

```typescript
// ❌ BAD: Truncating without reporting
const name = twoLines.join(' ').slice(0, 20);

// ✅ GOOD: Keep full value and report
const name = twoLines.join(' ');
if (name.length > 20) {
  issues.push({
    code: 'eikon.name-too-long',
    severity: 'warning',
    message: `Recipe name exceeds 20 characters`,
    context: { name, length: name.length }
  });
}
```

---

## Testing Strategy

### Unit Tests (Committed)

Use **synthetic zero-CRC fixtures** for unit tests. These are small, deterministic and do not require real cookbooks:

```typescript
// packages/formats/src/cbr/cbr-reader.test.ts

describe('readCbrFile', () => {
  it('rejects truncated header', () => {
    const truncated = new Uint8Array(100); // Too short
    const blob = new File([truncated], 'too-short.cbr');
    const result = readCbrFile(blob);
    expect(result.ok).toBe(false);
    expect(result.errors[0].code).toContain('truncated');
  });

  it('detects Standard layout', () => {
    // Synthetic minimal header with Standard layout markers
    const header = createSyntheticCbrHeader({ layout: 'standard' });
    const blob = new File([header], 'minimal.cbr');
    const result = readCbrFile(blob);
    expect(result.value?.layout).toBe('standard');
  });

  it('detects STAR layout', () => {
    const header = createSyntheticCbrHeader({ layout: 'star' });
    const blob = new File([header], 'minimal.cbr');
    const result = readCbrFile(blob);
    expect(result.value?.layout).toBe('star');
  });
});

// Helper to build a minimal but valid CBR header
function createSyntheticCbrHeader(opts: { layout: 'standard' | 'star' }): Uint8Array {
  const view = new DataView(new ArrayBuffer(198));
  // Fill in just enough to pass basic validation
  // Real test: load one of the three samples for integration checks
  return new Uint8Array(view.buffer);
}
```

### Integration Tests (Local, Not Committed)

Load real samples locally to verify against actual format:

```typescript
// In a separate test file or comment marked "LOCAL INTEGRATION ONLY"
describe.skip('eikon integration (use real samples)', () => {
  it('parses E1S sample correctly', async () => {
    // ⚠️ Requires ./meta/docs/eicon/sample_coockbooks/e1SGMEUXXXXXX-001C.cbr
    const buffer = await fs.readFile('./meta/docs/eicon/sample_coockbooks/e1SGMEUXXXXXX-001C.cbr');
    const blob = new File([buffer], 'e1s.cbr');
    const result = readCbrFile(blob);

    expect(result.ok).toBe(true);
    if (result.ok) {
      expect(result.value.recipes).toHaveLength(27);
      expect(result.value.categories).toHaveLength(6);
      expect(result.value.layout).toBe('standard');
    }
  });
});
```

### Manual Verification Checklist

After implementing a reader, check these on each sample:

**E1S Sample:**
- [ ] Detected layout: `standard`
- [ ] Recipes read: 27 / 27 declared
- [ ] Categories read: 6 / 6 declared
- [ ] Icons: 27 total
- [ ] Languages: 2 slots
- [ ] No parser crashes
- [ ] All parameters extracted

**E2S Sample:**
- [ ] Detected layout: `standard`
- [ ] Recipes read: 45 / 45 declared
- [ ] Categories read: 9 / 9 declared
- [ ] Icons: 36 total (fewer than recipes; dedup works)
- [ ] Languages: 2 slots
- [ ] No parser crashes

**STAR Sample:**
- [ ] Detected layout: `star`
- [ ] Recipes read: 64 / 64 declared
- [ ] Categories read: 40 / 40 declared (hierarchical count)
- [ ] Icons: 40 total
- [ ] Languages: 1 slot
- [ ] STAR tree built correctly per ADR-0011
- [ ] Fallback applied if any cycles/invalid refs found
- [ ] No parser crashes

---

## Gallery Demo Usage

The gallery is a debug UI for inspecting raw cookbook data. Use it to:

1. **Verify reader output** — Load a sample and see parsed data
2. **Compare implementations** — Load same file with eikon vs conneX reader
3. **Inspect edge cases** — Debug specific recipe or category
4. **Visual validation** — See that text decoding is correct (names make sense)

**To open the gallery:**

```bash
cd menu-manager
pnpm --filter @menu-connect/web dev
# Open http://localhost:5173
# Click "Gallery" or similar (exact name depends on current UI)
# Pick a file from meta/docs/
```

**Gallery capabilities (as of 2026-11-20):**
- Displays raw reader output as JSON/text
- Shows recipe names, categories, icons
- Lists parameters and their values
- Not a full import preview (no domain mapping, no validation issues yet)

---

## Converter Reference (Merrychef's Tool)

**Location:** `meta/docs/eicon/ConverterSource/`

This is Merrychef's existing Python desktop converter. It's reverse-engineered, not authoritative. Use it to:

- Understand field mappings
- Verify binary parsing approaches
- Compare JSON output with our implementation

**Do NOT:**
- Treat its output as the correct conneX schema
- Copy its dependencies into the app
- Run it without isolating to a separate environment

**To run it locally (optional):**

```bash
# In a separate Python environment
cd meta/docs/eicon/ConverterSource
pip install -r required_packages.txt

# Run with a sample
python App/main.py

# Select input: meta/docs/eicon/sample_coockbooks/e1SGMEUXXXXXX-001C.cbr
# Select output: /tmp/eikon-convert-run-01

# Output will be at /tmp/eikon-convert-run-01/
# - manifest.json
# - settings.json
# - <id>.cbr.json (recipes)
# - icons/ (extracted images)
# - custom.json (extra metadata)
```

**Known limitations:**
- Missing audio files (stops at sound file packing step)
- STAR categories treated as recipes (flattened incorrectly)
- Favourites dropped
- French mapped to en_US
- No CRC validation
- Output not validated against conneX schema

Compare the output field-by-field with `docs/eikon-to-connex-mapping.md` to verify rules.

---

## Summary: Testing Workflow

1. **Write unit tests** with synthetic data (committed)
2. **Run against samples locally** to verify before merging (not committed)
3. **Gallery check** — visual inspection of parsed data
4. **Converter comparison** — spot-check field mappings if needed
5. **Document findings** — update `meta/docs/eicon/knowledge.md` if samples reveal new info

---

## Next: When Samples Are Insufficient

If you need more:

1. **More eikon samples** — Contact Merrychef (Gary/Chandu) via leads
2. **conneX sample** — Available in `v5 - latest/`; ask leads if more versions needed
3. **eikon specification updates** — Only from Merrychef
4. **Field mapping clarification** — Ask leads to confirm open questions in `docs/open-questions.md`

**Do not guess or infer from one sample.** Ask if data is missing.

---

## Keeping Notes Updated

If you discover:
- **New eikon binary patterns** → Update `meta/docs/eicon/knowledge.md` §3–4
- **Converter discrepancies** → Note in §8 (trial results)
- **Field mappings confirmed** → Update `docs/eikon-to-connex-mapping.md`
- **New layout edge cases** → Document in `docs/data-formats.md` §4.1–4.4

This keeps future devs from having to re-discover the same facts.
