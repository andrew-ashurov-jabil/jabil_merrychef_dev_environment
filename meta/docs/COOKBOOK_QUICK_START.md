# Cookbook Development Quick Start

**Last updated:** 2026-11-20

## TL;DR

This workspace has two cookbook formats and comprehensive development knowledge:

| Format | Extension | Location | Use |
|--------|-----------|----------|-----|
| **eikon** | `.cbr` | Binary file | Legacy oven format; import/edit/export supported |
| **conneX** | `.mccb` | ZIP package | Current oven format; import/export supported |

**Local knowledge** is in this folder and `meta/docs/connecx/` and `meta/docs/eicon/`. Code samples are in `menu-manager/packages/formats/src/`.

---

## What You Have

### Sample Cookbooks

**eIcon samples** (`meta/docs/eicon/sample_coockbooks/`):
- `e1SGMEUXXXXXX-001C.cbr` — 27 recipes, 6 categories (E1S Standard layout)
- `e2SGMUKXXXXXX-001C.cbr` — 45 recipes, 9 categories (E2S Standard layout)
- `menu-Fall-24-25-US-Ver1.cbr` — 64 recipes, 40 categories (STAR layout, nested)

**conneX samples** (`meta/docs/connecx/samples/`):
- `v5 - latest/package-*.mccb` — Current conneX package format
- `v5 - latest/package-*.mcsf` — conneX settings file (for reference)
- `prevous_versions/WAWA-cookbook-slow-UI.mccb` — Earlier conneX version

### Documentation

**In menu-manager** (the source of truth):
- `docs/data-formats.md` — Full data model, file layouts and conversion rules
- `docs/eikon-to-connex-mapping.md` — Field-by-field conversion rules
- `docs/decisions/0011-eikon-star-category-tree.md` — STAR category handling
- `docs/sources.md` — References and source material IDs (D3–D15)
- `docs/open-questions.md` — Outstanding format and conversion questions

**In meta/docs** (working notes and analysis):
- `eicon/knowledge.md` — Detailed eikon binary structure, known samples, converter notes
- `eicon/Specification CBR V 0.6.pdf` — ELREHA's binary specification (reference, verify against samples)
- `connecx/README.md` — conneX reader implementation status
- `connecx/SUMMARY.txt` — Quick summary of conneX reader

---

## Development Path

### 1. Reading cookbooks into the app

**Merged:** conneX reader
- Code: `menu-manager/packages/formats/src/mccb/`
- API: `readMccbPackage(blob) → { json, otherPaths }`
- Reads ZIP, extracts JSON files, lists binary assets
- No schema validation or domain mapping yet

**In progress:** eikon raw reader (unstaged)
- Reads binary header, block offsets, recipe and category metadata
- Returns raw bytes; no text decoding or semantic mapping
- Can distinguish Standard and STAR layouts
- Tests pass on all three local samples

### 2. Converting raw data to domain model

**Next step:** Mappers that turn raw file data into domain types
- `McbbToDomain` — conneX → app domain model
- `CbrToDomain` — eikon → app domain model (after raw reader merges)
- eikon-to-conneX conversion pipeline

**Where domain types live:** `menu-manager/packages/domain/`

### 3. Storing and exporting

**Future:** Writers that reverse the pipeline
- `DomainToMccb` — app model → conneX package
- `DomainToCbr` — app model → eikon file
- Asset management and OPFS storage

---

## Key Architecture Points

### Ground Rules (from data-formats.md §1.2)

1. **Our model is not a file format** — Readers translate files to domain; writers do the reverse. App code never touches file quirks.
2. **Accept messy files, write clean ones** — Readers preserve unknown fields and report oddities. Writers enforce schema.
3. **Never silently change a value** — Out-of-range values are kept and flagged, not truncated.
4. **Keep what we don't understand** — Unknown JSON fields preserved; unknown eikon parameters kept.
5. **Nothing is saved until the user confirms** — Import is in-memory only. Library updates in one go.
6. **Expected problems are return values** — `Result<T, Issue[]>`, not exceptions. Only bugs throw.

### Data Flow

```
Raw files
  ↓
[Raw reader: zip/binary unpacking]
  ↓
Raw DTOs (McbbPackageData, CbrRawData)
  ↓
[Domain mapper: validation, UUID generation, semantic building]
  ↓
Domain model (Cookbook, Recipe, Category, Image)
  ↓
[Storage: IndexedDB + OPFS]
  ↓
Library
```

Reverse flow on export.

### Type Layers

- **Raw types** (`*.ts` in `mccb/` and `cbr/`) — Exact shape of the file. Zod schemas for JSON.
- **Domain types** (`packages/domain/`) — What the app works with. No file format knowledge.
- **Result<T, Issue[]>** — Every operation that can fail returns this, not exceptions.

---

## Common Tasks

### Inspect a cookbook

**conneX:**
```typescript
import { readMccbPackage } from '@menu-connect/formats';
const result = await readMccbPackage(blob);
if (result.ok) {
  console.log(result.value.json);        // manifest, recipes, settings
  console.log(result.value.otherPaths);  // asset paths
}
```

**eikon (unstaged):**
```typescript
import { readCbrFile } from '@menu-connect/formats';
const result = readCbrFile(blob);
if (result.ok) {
  const { header, recipes, categories, parameters } = result.value;
  // Raw binary data, no text decoding yet
}
```

### Add a validator

Domain validation rules live in `packages/domain/` and are reused by all readers. Add new validation there, not in format modules.

### Test with a real cookbook

Place `.cbr` or `.mccb` files in `meta/docs/eicon/sample_coockbooks/` or `meta/docs/connecx/samples/`. They won't be committed. Load them in the gallery to debug parsing:

```bash
cd menu-manager
pnpm --filter @menu-connect/web dev  # Port 5173
# In gallery, pick a file to inspect raw data
```

### Add conversion rules

The eikon-to-conneX mapping is in `docs/eikon-to-connex-mapping.md`. Each field is classified:
- **Direct** — Copy as-is
- **Default** — Fill in a conneX default
- **Dropped** — Don't map; include in warning
- **Setting** — Include/exclude in conversion settings step

Implement the mapping in `McbbToDomain` or the upcoming eikon-to-conneX converter.

---

## Important Constraints

### From conventions and decisions

- **No conneX → eikon conversion.** Only eikon → conneX.
- **Native eikon editing is in scope.** Users can import `.cbr` and export it again without converting.
- **Keep original files untouched.** Conversion happens in memory before saving to library.
- **Review flag on converted recipes.** Cleared only when the user opens and saves.
- **No silent value changes.** Out-of-range values kept and reported.
- **Low-res images as placeholders.** No upscaling; keep eikon images and flag them; let user replace.
- **Settings are opt-in on export.** Default exclude; user picks which settings to include.

### File format differences

| Aspect | eikon | conneX |
|--------|-------|--------|
| Container | Binary, all-in-one | ZIP, structured |
| Encoding | cp1252 (usually), multi-slot languages | UTF-8 JSON |
| Temperature | Tenths of °F | Decimal °F, C or other |
| Recipes | 1,448 bytes/record, up to 6 stages | JSON with nested stages |
| Duration | Up to 1,800 s (30 min) | Up to 600 s (10 min) limit is proposed |
| Images | 43×43 BGR565 pixels | 400×400+ PNG minimum (proposed) |
| Categories | STAR has 3 levels: groups → products → recipes | 2 levels: menus → items |
| Settings | Parameter ID blocks; oven-specific | JSON files; model-specific defaults |
| Identifiers | No UUIDs; slot numbers + order position | Full UUIDs; deterministic |

### Open questions

See `menu-manager/docs/open-questions.md`. Most are blocked on:
- Final conneX specification and representative files
- Merrychef's culinary team agreement on defaults and field mapping
- eikon writer acceptance and oven testing
- Exact image specs and heater-off encoding

---

## Running Checks

From `menu-manager/`:

```bash
pnpm verify                           # All checks (lint, types, test, build)
pnpm typecheck                        # TypeScript only
pnpm lint                             # ESLint only
pnpm test                             # Jest tests
pnpm --filter @menu-connect/formats test  # Just formats package
pnpm build                            # Build all apps
pnpm smoke:desktop                    # Desktop app smoke test
```

---

## Branches and Tickets

| Ticket | Branch | Status | Purpose |
|--------|--------|--------|---------|
| 141157 | `feature/141157-mccb-reader` | Merged | conneX reader |
| 141342 | `feature/141342-cbr-reader` | In progress | eikon raw reader |
| 141344 | — | Planned | eikon → domain mapper |
| 141328 | — | Planned | conneX → domain mapper |

---

## References

- **eikon binary spec:** `meta/docs/eicon/Specification CBR V 0.6.pdf`
- **Merrychef's converter:** `meta/docs/eicon/ConverterSource/` (reverse-engineered; use as evidence, not authority)
- **Email requirements:** `meta/docs/eicon/emails.md` (summarized in D13 of sources.md)
- **Field mapping proposal:** `menu-manager/docs/eikon-to-connex-mapping.md`
- **Domain model:** `menu-manager/docs/data-formats.md`
- **Detailed eikon notes:** `meta/docs/eicon/knowledge.md`

---

## For the Next Dev

If you're picking this up:

1. Read `menu-manager/docs/data-formats.md` first (20 min). It's the current spec.
2. Check `menu-manager/docs/open-questions.md` for blockers.
3. Look at the ticket in Azure Boards to see what's being built.
4. Use the local samples in `meta/docs/eicon/` and `meta/docs/connecx/` to test your code.
5. If the PDF or converter source disagrees with the samples, trust the samples.
6. Update this document if you find new things, especially if you're answering open questions.

**Never commit customer cookbooks or `.env` contents.**
