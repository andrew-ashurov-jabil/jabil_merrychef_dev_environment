# conneX Cookbook Reader - Implementation

**Ticket**: [141157](https://dev.azure.com/WelBilt/Merrychef%20eikon/_workitems/edit/141157)  
**Branch**: `feature/141157-mccb-reader`  
**Status**: Complete — all tests passing, ready for PR

## What This PR Adds

### Public API

```typescript
import { readMccbPackage } from '@menu-connect/formats';

const data = readMccbPackage(zipBytes);
// data: McbbPackageData
//   ├── manifest: RawManifest
//   ├── recipeFile: RawRecipeFile (with menus[], recipes[])
//   ├── settings: RawOvenSettings
//   └── assetPaths: string[] (image/audio file references)
```

### Files in `packages/formats/src/mccb/`

| File | Purpose | Lines |
|------|---------|-------|
| **types.ts** | DTO types for manifest, recipes, menus, settings | 91 |
| **zip-reader.ts** | In-memory ZIP extraction (fflate-based) | 72 |
| **manifest.ts** | Parse and validate manifest.json | 67 |
| **recipe-file.ts** | Parse and validate recipe/settings JSON | 164 |
| **mccb-reader.ts** | Main entry point, orchestrates readers | 61 |
| **index.ts** | Public exports | 11 |
| **mccb-reader.test.ts** | Basic tests (non-ZIP rejection, type validation) | 19 |

### Integration

- Exported from `packages/formats/src/index.ts`
- No breaking changes to existing code
- Zod validation for all JSON with unknown field preservation

## Implementation Details

### ZIP Handling
- Uses fflate to unzip in memory (no disk I/O)
- Single unzipSync call extracts entire archive
- ZipReader provides `getText()`, `getJson()`, `listEntries()` methods

### Data Type Hierarchy

```
McbbPackageData (DTO bundle)
├── RawManifest
│   └── available_components
│       ├── menus[]: { source: string }
│       ├── settings[]: { source: string }
│       └── resources: { audio, images }
├── RawRecipeFile
│   ├── menus[]: RawMenu
│   ├── recipes[]: RawRecipe
│   └── PressAndGoItems[]
├── RawOvenSettings
│   └── (device configuration fields)
└── assetPaths[]

RawRecipe
├── name: LocalizedText | string
├── ordered_steps[]: RawRecipeStep
│   └── actions: RawStepActions
│       ├── set_point: { value, units }
│       ├── fan: number
│       ├── microwave: number
│       └── prompt?: LocalizedText
```

### Design Choices

1. **DTOs preserved as-is** — All unknown JSON fields kept via Zod `.passthrough()` for export round-trip
2. **Validation at parse time** — Throws on malformed JSON or missing required fields
3. **Asset paths listed, not extracted** — Binary assets returned as path strings, not loaded into memory
4. **ZIP signature validation** — Confirms valid ZIP before unpacking

## Verification

✅ TypeScript: 0 errors  
✅ ESLint: 0 errors  
✅ Format: All files formatted  
✅ Tests: 5 passing (mccb) + 247 existing tests still passing  
✅ Build: All apps built successfully  

## Sample File

Test file at `/meta/tmp/connecx reader/WAWA-cookbook-slow-UI.mccb` contains:
- `manifest.json` — Package metadata and file references
- `2023.11 X12 V60_DblChknUpdate.cbr.json` — Cookbook data (menus, recipes)
- `settings_*.json` — Oven device configuration
- `Resources/` — Images and audio files

## Next: Domain Conversion

Future PR will implement `McbbToDomain` converter to transform `McbbPackageData` into domain model (Cookbook, Recipe, Category, Image entities).

## Merged state (2026-11-13)

Sections above describe an earlier draft. Merged code (e50cb44) differs:

- `readMccbPackage(file: File | Blob)` is async and returns `{ json: Record<path, unknown>, otherPaths: string[] }`. No schema, no types per file.
- `zip-reader.ts` reads the central directory and inflates only `.json` entries. Asset bytes are never read.
- Schemas, mapping to domain and validation: next step, see `../141328-mccb-to-domain/`.

## QA sample catalog

### `package-fixed.mccb`

- Format/model: conneX V5 package; manifest compatibility omits a model name.
- Content: 69 recipes, 8 menus/categories, 71 image files, English (`en_GB`).
- Validation/import: 8 tolerated conneX specification deviations; reads successfully.
- QA use: [142969](https://dev.azure.com/WelBilt/Merrychef%20eikon/_workitems/edit/142969) window drop and normal import summary.
