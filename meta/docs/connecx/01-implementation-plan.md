# Implementation: conneX Cookbook Reader

## Architecture

### ZIP Handling Strategy
- **Approach**: In-memory unzip with fflate (no disk I/O)
- **Method**: Single `unzipSync()` call to extract entire archive
- **Reasoning**: Simpler than streaming, fflate is optimized for typical file sizes (< 10 MB)
- **Trade-off**: Binary assets loaded into memory even if unused

### Parsing & Validation
- **Framework**: Zod for all JSON schemas
- **Unknown Fields**: `.passthrough()` on all schemas preserves fields not in type definition
- **Purpose**: Enables byte-identical round-trip (import → export produces original file)

### Error Handling
- **Strategy**: Throw on structural errors (missing files, invalid JSON)
- **Rationale**: Reader validates file format; data issues handled later during domain conversion
- **Follows**: Pattern in `packages/domain/validation`

### UTF-8 Decoding
- **Challenge**: TextDecoder type not available in strict TS config
- **Solution**: Access via `globalThis as Record<string, unknown>` to get runtime reference
- **Fallback**: Character-by-character ASCII conversion if TextDecoder unavailable

## Type Hierarchy

```
McbbPackageData
├── manifest: RawManifest
│   └── available_components
│       ├── menus[]: { source }
│       ├── settings[]: { source }
│       └── resources: { audio?, images? }
├── recipeFile: RawRecipeFile
│   ├── menus[]: RawMenu
│   │   ├── id, name, recipe_items[]
│   │   └── [key]: unknown (preserved)
│   ├── recipes[]: RawRecipe
│   │   ├── id, name, image
│   │   ├── ordered_steps[]: RawRecipeStep
│   │   │   ├── duration (ISO 8601)
│   │   │   └── actions: RawStepActions
│   │   │       ├── set_point, fan, microwave
│   │   │       └── prompt?
│   │   └── [key]: unknown
│   ├── PressAndGoItems[]
│   └── [key]: unknown
├── settings: RawOvenSettings
│   ├── id, author, mode, units
│   ├── sounds: { door_open, end_of_cycle, error, pad_press }
│   ├── preheat_list[]: { name, set_point }
│   └── [key]: unknown
└── assetPaths: string[]
```

## Implementation Details

### ZipReader Class
- `constructor(zipBytes)` — Unzip entire archive into `Map<string, Uint8Array>`
- `getText(name)` — Decode entry to UTF-8 string
- `getJson<T>(name)` — Parse entry as JSON with type
- `listEntries(prefix?)` — Enumerate all files, optionally filtered by prefix
- `has(name)` — Check entry existence

### Manifest Parser
- Validates structure with Zod
- Extracts file source references (recipe, settings)
- Provides helpers: `getRecipeFileSource()`, `getSettingsFileSource()`, `getResourcePaths()`

### Recipe File Parser
- Comprehensive schema for menus, recipes, steps, actions
- Handles both object and string representations of localized text
- Preserves all unknown fields via passthrough

### Main Reader (`readMccbPackage`)
1. Validates ZIP signature before unpacking
2. Extracts and parses manifest.json
3. Locates recipe file via manifest
4. Extracts and parses recipe JSON
5. Locates settings file via manifest
6. Extracts and parses settings JSON
7. Lists all asset paths (without extracting binaries)
8. Returns `McbbPackageData`

Throws descriptive errors if any required file is missing or invalid.

## Design Decisions Documented in Code

Each non-obvious choice has an inline comment:
- UTF-8 decoding workaround (zip-reader.ts:6-9)
- Unknown field preservation rationale (recipe-file.ts schemas)
- ZIP signature validation (mccb-reader.ts:13-16)
- Asset listing strategy (mccb-reader.ts:58-62)
