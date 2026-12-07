# Cookbook Code Reference

**Location:** `menu-manager/packages/formats/src/`  
**Updated:** 2026-11-20

## Module Structure

```
packages/formats/src/
├── index.ts                    # Exports for all formats
├── format-issue.ts             # Issue type for all readers
├── import-options.ts           # Import settings (eikon native vs convert)
├── zip-signature.ts            # ZIP file detection
├── zip-reader.ts               # Reusable ZIP utility
│
├── mccb/                       # conneX reader (MERGED)
│   ├── index.ts               # Public API
│   ├── types.ts               # Raw DTOs
│   ├── manifest.ts            # Manifest parser
│   ├── recipe-file.ts         # Recipe JSON parser
│   ├── mccb-reader.ts         # Main reader
│   └── mccb-reader.test.ts    # Tests
│
└── cbr/                        # eikon reader (IN PROGRESS)
    ├── index.ts               # Public API
    ├── types.ts               # Raw DTOs
    ├── layout.ts              # Layout detection (Standard/STAR)
    ├── bytes.ts               # Binary unpacking utilities
    ├── header.ts              # Header parsing
    ├── recipe.ts              # Recipe structure parsing
    ├── categories.ts          # Category/menu parsing
    ├── parameters.ts          # Parameter block parsing
    ├── cbr-reader.ts          # Main reader
    └── cbr-reader.test.ts     # Tests
```

---

## conneX Reader (`mccb/`)

### Entry Point

```typescript
// packages/formats/src/mccb/index.ts
export { readMccbPackage } from './mccb-reader';
export type { McbbPackageData } from './types';
```

### API

```typescript
readMccbPackage(blob: Blob | File)
  → Promise<Result<
      { json: Record<string, unknown>; otherPaths: string[] },
      Issue[]
    >>
```

**Returns:**
- `json` — All `.json` files from the ZIP, keyed by path
  - `manifest.json` — Manifest metadata
  - `<name>.cbr.json` — Recipe/menu file
  - `settings_*.json` — Oven settings files
- `otherPaths` — Paths of non-JSON assets (images, audio, etc.)

**Example:**
```typescript
const result = await readMccbPackage(mccbBlob);
if (result.ok) {
  const { json, otherPaths } = result.value;
  
  // Parse manifest
  const manifest = json['manifest.json'];
  console.log(manifest.compatibility); // Model list
  
  // Find recipe file
  const recipeFile = Object.entries(json)
    .find(([k]) => k.endsWith('.cbr.json'))?.[1];
  if (recipeFile && 'recipes' in recipeFile) {
    console.log(recipeFile.recipes.length);
  }
  
  // List assets
  console.log(otherPaths);
} else {
  // result.errors: Issue[] with reason and context
}
```

### Types

```typescript
// Source: mccb/types.ts (not all fields shown)

interface McbbPackageData {
  json: Record<string, unknown>;      // Parsed JSON files
  otherPaths: string[];               // Asset file paths
}

interface RawManifest {
  compatibility: Array<{ model: string; version: string }>;
  available_components: {
    menus: Array<{ source: string }>;
    settings: Array<{ source: string }>;
    resources: { audio?: string[]; images?: string[] };
  };
}

interface RawRecipeFile {
  id: string;
  name: string;
  edit_date: string;
  recipes: RawRecipe[];
  menus?: RawMenu[];
  PressAndGoItems?: unknown[];
  enabled_languages?: string[];
  [key: string]: unknown;             // passthrough for extensions
}

interface RawRecipe {
  id: string;
  name: LocalizedText | string;
  image?: string;
  ordered_steps: RawRecipeStep[];
  settings?: {
    portion?: number;
    state?: string;
    weight?: number;
  };
  [key: string]: unknown;
}

interface RawRecipeStep {
  duration: number;
  actions?: {
    set_point?: { value: number; units: string };
    fan?: number;
    microwave?: number;
    prompt?: LocalizedText;
  };
}

interface LocalizedText {
  [languageCode: string]: string;
}

interface RawOvenSettings {
  mode?: string;
  languages?: { default?: string };
  units?: string;
  preheat_list?: unknown[];
  [key: string]: unknown;
}
```

### Implementation Details

1. **ZIP Reading** — Uses `fflate` for in-memory unzipping
2. **Validation** — Zod schemas with `.passthrough()` to preserve unknown fields
3. **Lazy Loading** — JSON files extracted on-demand; binary assets not read
4. **Error Handling** — ZIP errors and JSON parse failures returned as `Issue[]`
5. **No Disk I/O** — All bytes stay in memory

---

## eikon Reader (`cbr/`)

### Entry Point (Unstaged)

```typescript
// packages/formats/src/cbr/index.ts
export { readCbrFile } from './cbr-reader';
export type { CbrRawData } from './types';
```

### API

```typescript
readCbrFile(blob: Blob | File)
  → Result<CbrRawData, Issue[]>
```

**Returns:**
```typescript
interface CbrRawData {
  layout: 'standard' | 'star';        // Detected layout
  header: RawHeader;
  recipes: RawRecipe[];               // Listed recipes, not allocated slots
  categories: RawCategory[];          // Menus and groups
  parameters: Map<number, RawParameter>;
  images: RawImageMeta[];             // Header and offset only
}

interface RawHeader {
  version: number;
  configName: string;
  productId: number;
  recipeCount: number;
  categoryCount: number;
  languages: string[];  // Not decoded; language slot IDs
  // ... other raw fields
}

interface RawRecipe {
  slot: number;
  name: [string, string];       // Two 10-char lines, not joined
  stages: RawRecipeStage[];
  iconIndex: number;
  settings: RawRecipeSettings;
}

interface RawRecipeStage {
  temperature: number;           // Tenths of °F
  duration: number;              // Seconds
  fan: number;
  microwave: number;             // 0–100%
  instructions: [string, string]; // Two 10-char lines
}

interface RawCategory {
  index: number;
  name: [string, string];
  iconIndex: number;
  recipes: number[];             // Indices into ordered recipe list
  subcategories?: RawCategory[]; // STAR layout only
}

interface RawParameter {
  id: number;
  value: Uint8Array | number[];
  // No decoding of password fields yet
}

interface RawImageMeta {
  type: 'recipe' | 'category' | 'screen_saver';
  index: number;
  offset: number;
  width: number;
  height: number;
  // Pixel data not read
}
```

### Implementation Details

1. **Header Parsing** — Big-endian 198-byte header with block offsets
2. **Layout Detection** — Distinguishes Standard (flat categories) from STAR (nested)
3. **Block Reading** — Derives sizes from sorted offsets, reads only declared counts
4. **Text as Bytes** — No language decoding yet; names and instructions are raw 10-char slots
5. **Parameter Preservation** — All entries kept, including passwords (not masked yet)
6. **Image Headers** — Offset and dimensions only; pixels not extracted
7. **Raw Recipe Order** — Follows the recipe-order list, respects sparse slots

### Key Reader Functions

```typescript
// bytes.ts — Binary unpacking
readBE32(view: DataView, offset: number): number;
readBE16(view: DataView, offset: number): number;
readBytes(view: DataView, offset: number, length: number): Uint8Array;
zeroPad(arr: Uint8Array, length: number): string; // cp1252 stops at \0

// layout.ts — Layout detection
detectLayout(header: RawHeader): 'standard' | 'star';

// header.ts — Header unpacking
parseHeader(view: DataView): RawHeader;

// recipe.ts — Recipe parsing
parseRecipe(block: Uint8Array, slot: number): RawRecipe;

// categories.ts — Category tree
parseCategories(block: Uint8Array, layout: Layout): RawCategory[];
buildStarTree(entries: CategoryEntry[]): RawCategory[]; // ADR-0011

// parameters.ts — Settings block
parseParameters(block: Uint8Array): Map<number, RawParameter>;

// cbr-reader.ts — Main orchestration
readCbrFile(blob: Blob | File): Result<CbrRawData, Issue[]>;
```

---

## Shared Utilities

### Result Type

```typescript
// packages/domain/src/result.ts (or similar)

type Result<T, E> =
  | { ok: true; value: T }
  | { ok: false; errors: E[] };

function isOk<T, E>(r: Result<T, E>): r is { ok: true; value: T };
function isErr<T, E>(r: Result<T, E>): r is { ok: false; errors: E[] };

function mapResult<T, U, E>(
  r: Result<T, E>,
  f: (t: T) => U
): Result<U, E>;

function flatMapResult<T, U, E>(
  r: Result<T, E>,
  f: (t: T) => Result<U, E>
): Result<U, E>;

function collectResults<T, E>(
  rs: Result<T, E>[]
): Result<T[], E[]>;
```

### Issue Type

```typescript
// packages/formats/src/format-issue.ts

interface Issue {
  code: string;           // e.g., 'eikon.invalid-header', 'mccb.json-parse'
  severity: 'error' | 'warning';
  message: string;        // User-facing description
  context?: unknown;      // For debugging: { offset, bytes, expected, got }
}
```

### ZIP Reader Utility

```typescript
// packages/formats/src/zip-reader.ts (reused by MCCB reader)

class ZipReader {
  constructor(buffer: ArrayBuffer);
  
  listEntries(): { name: string; size: number }[];
  
  getText(path: string): Result<string, Issue[]>;
  
  getJson(path: string): Result<unknown, Issue[]>;
  
  getBytes(path: string): Result<Uint8Array, Issue[]>;
}
```

---

## Writing Tests

### Test Structure

Tests in format modules follow this pattern:

```typescript
// packages/formats/src/mccb/mccb-reader.test.ts

describe('readMccbPackage', () => {
  it('rejects non-ZIP blobs', async () => {
    const blob = new Blob(['not a zip'], { type: 'text/plain' });
    const result = await readMccbPackage(blob);
    expect(result.ok).toBe(false);
    expect(result.errors[0].code).toContain('zip');
  });

  it('extracts manifest and recipe files', async () => {
    const blob = /* actual .mccb file */;
    const result = await readMccbPackage(blob);
    expect(result.ok).toBe(true);
    if (result.ok) {
      expect(result.value.json).toHaveProperty('manifest.json');
      const recipe = Object.values(result.value.json)
        .find(f => typeof f === 'object' && 'recipes' in f);
      expect(recipe).toBeDefined();
    }
  });
});
```

### Using Local Samples in Tests

```typescript
// Load from meta/docs/ for integration tests
const samplePath = '/meta/docs/connecx/samples/v5 - latest/package-*.mccb';
const blob = await fetch(samplePath).then(r => r.blob());

// Keep real files as optional local checks only
// Commit synthetic zero-CRC fixtures instead
```

---

## Common Patterns

### Validating with Zod

```typescript
import { z } from 'zod';

const RecipeSchema = z.object({
  id: z.string().uuid(),
  name: z.string(),
  ordered_steps: z.array(StepSchema),
}).passthrough(); // Keep unknown fields

const result = RecipeSchema.safeParse(rawRecipe);
if (!result.success) {
  return { ok: false, errors: zodErrorsToIssues(result.error) };
}
return { ok: true, value: result.data };
```

### Error Translation

```typescript
// Convert low-level errors to user-facing Issues

function zipReadError(error: unknown, file: string): Issue {
  if (error instanceof RangeError) {
    return {
      code: 'mccb.truncated-zip',
      severity: 'error',
      message: `ZIP file is truncated or incomplete`,
      context: { file, error: error.message }
    };
  }
  // ... more cases
}
```

### Preserving Unknown Fields

```typescript
// Zod schema that keeps everything except known fields
const Recipe = z.object({
  id: z.string(),
  name: z.string(),
  // ... known fields
}).passthrough();

// Now recipe.other_field is preserved
// Export will round-trip unknown fields
```

---

## Debugging

### Gallery Demo

The web app's gallery can inspect raw cookbook data:

```bash
cd menu-manager
pnpm --filter @menu-connect/web dev  # Port 5173
# Open http://localhost:5173
# Pick a .cbr or .mccb file to see raw parsed data
```

### Testing Reader Functions Directly

```typescript
import { readMccbPackage } from '@menu-connect/formats';

const blob = new File([buffer], 'test.mccb', { type: 'application/zip' });
const result = await readMccbPackage(blob);

if (result.ok) {
  console.log(JSON.stringify(result.value.json, null, 2));
} else {
  console.log(result.errors);
}
```

### Converter Trial Output

The Merrychef converter can be used to verify real-world format compliance. Output is at `/tmp/eikon-convert-run.XfWg9g` after running (see `meta/docs/eicon/knowledge.md` §8).

---

## Domain Mapping (Next Steps)

After raw readers are complete, the next layer translates to domain types:

```typescript
// Not yet implemented

// packages/formats/src/mccb/mccb-to-domain.ts
export function mapMccbToDomain(
  raw: McbbPackageData,
  options: ImportOptions
): Result<ImportedCookbook, Issue[]>;

// packages/formats/src/cbr/cbr-to-domain.ts
export function mapCbrToDomain(
  raw: CbrRawData,
  options: ImportOptions
): Result<ImportedCookbook, Issue[]>;

// packages/formats/src/converters/eikon-to-connex.ts
export function convertEikonToConeX(
  eikon: ImportedCookbook,
  targetModel: string,
  settings: ConversionSettings
): Result<ImportedCookbook, Issue[]>;

interface ImportedCookbook {
  cookbook: Cookbook;
  recipes: Recipe[];
  images: Image[];
  issues: Issue[];  // Warnings and expected problems
}

interface ConversionSettings {
  targetModel: string;
  includeSettings: Set<number>; // Parameter IDs
  includeImages: boolean;
}
```

---

## References

- **Full data model:** `menu-manager/docs/data-formats.md`
- **conneX spec fields:** `menu-manager/docs/eikon-to-connex-mapping.md` (§1–3)
- **eikon spec fields:** `meta/docs/eicon/Specification CBR V 0.6.pdf` and `meta/docs/eicon/knowledge.md`
- **Domain types:** `menu-manager/packages/domain/src/`
- **Storage layer:** `menu-manager/packages/storage/src/`
