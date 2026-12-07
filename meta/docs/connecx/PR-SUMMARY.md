# PR: conneX Cookbook Reader Implementation

## Summary

Adds stream-based reader for `.mccb` files (conneX cookbook ZIP packages). Extracts JSON files in memory with Zod validation, preserves unknown fields for export, returns structured DTO layer ready for domain conversion.

**Branch**: `feature/141157-mccb-reader`  
**Files**: 8 created, 1 modified (564 lines added)  
**Status**: ✅ All checks passing

## What's Added

### Public API
```typescript
export function readMccbPackage(zipBytes: Uint8Array): McbbPackageData
```

Returns bundle of parsed DTOs:
- `manifest: RawManifest` — Package metadata
- `recipeFile: RawRecipeFile` — Cookbook with menus, recipes, press&go items
- `settings: RawOvenSettings` — Device configuration
- `assetPaths: string[]` — References to image/audio files

### Module Structure
```
packages/formats/src/mccb/
├── types.ts              Raw file type definitions
├── zip-reader.ts         ZIP extraction (fflate-based)
├── manifest.ts           Manifest parsing & validation
├── recipe-file.ts        Recipe/settings parsing & validation
├── mccb-reader.ts        Main entry point
├── index.ts              Public exports
└── mccb-reader.test.ts   Tests
```

### Key Features
- ✅ No disk I/O — reads ZIP in memory
- ✅ Zod validation for all JSON
- ✅ Unknown fields preserved via `.passthrough()` for round-trip export
- ✅ Asset paths enumerated for export support
- ✅ Throws descriptive errors for missing/invalid files

## Test Results

```
✅ typecheck: 0 errors
✅ lint: 0 errors
✅ format: all files formatted
✅ test: 5 mccb tests passing + 247 existing tests still passing
✅ build: all apps built successfully
```

## Files Modified

### Created
- `packages/formats/src/mccb/types.ts`
- `packages/formats/src/mccb/zip-reader.ts`
- `packages/formats/src/mccb/manifest.ts`
- `packages/formats/src/mccb/recipe-file.ts`
- `packages/formats/src/mccb/mccb-reader.ts`
- `packages/formats/src/mccb/index.ts`
- `packages/formats/src/mccb/mccb-reader.test.ts`

### Modified
- `packages/formats/src/index.ts` (export mccb module)

## No Breaking Changes

- Existing code unaffected
- New module is self-contained
- All existing tests still passing

## Related

Ticket: [141157](https://dev.azure.com/WelBilt/Merrychef%20eikon/_workitems/edit/141157)
