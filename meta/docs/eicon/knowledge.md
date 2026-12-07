# Cookbook files: working knowledge

Updated: 2026-11-18. Local research note, not an agreed implementation specification.

## 1. Start here

Menu Connect works with two different oven file formats:

| Format | Contents | What it is useful for |
| --- | --- | --- |
| eikon `.cbr` | Packed binary cookbook: recipes, categories, small icons, oven settings and firmware-related blocks | Importing existing eikon menus; eikon editing/export is also requested in the emails below |
| conneX `.mccb` | ZIP package: manifest, recipe/menu JSON, settings JSON, images and sounds | Importing/exporting conneX cookbooks; target of eikon-to-conneX conversion |
| conneX `*.cbr.json` | Recipe/menu JSON inside an `.mccb` package | Inspecting conneX recipes and categories; **not** the binary eikon `.cbr` format |

The app's internal model is separate from both formats. Readers translate files into that model; writers translate it back. A cookbook includes recipe membership, category order and references, not just recipes.

**This folder contains three eikon cookbooks, an eikon PDF specification, converter source and email correspondence. It contains no conneX `.mccb` sample or conneX specification.** Those are described in the linked project docs, but are not attachments here.

Keep the original attachments unchanged. Work on copies when running conversion tools. Customer cookbooks can contain branding, proprietary recipes and oven passwords. Do not commit them, extracted settings or raw parameter dumps. Use synthetic fixtures for committed tests.

## 2. Attachment guide

### Specification CBR V 0.6.pdf

[Open PDF](Specification%20CBR%20V%200.6.pdf)

ELREHA's legacy "Specification MerryChef CBR file". It defines headers, block offsets, recipe and category structures, icons, parameter IDs and CRC checksums. The title table lists revision 0.6 as 09.04.2018; page footers show 04/10/2018. Do not treat either as proof that this is the current firmware specification.

Use it to:

- Understand where the binary blocks live and what their fields mean.
- Build a parser checklist and synthetic binary fixtures.
- Find which oven settings exist by parameter ID.
- Compare the documented structures with actual bytes and the converter.

Do not implement it literally without checking samples:

- The PDF says the header is little-endian; the three local samples have big-endian headers.
- Known STAR files use 8 entries per category rather than the documented general limit of 64.
- Existing project analysis identifies icon pixels as BGR565, not the PDF's RGB565 description.
- Some header constants, parameter value types/lengths and text encodings are not fully specified.
- The PDF describes a separate E2 record layout. Project decisions exclude that old layout; **E2S is not E2**.

The practical reading rules are collected in [data-formats.md, section 4](../../../menu-manager/docs/data-formats.md#4-eikon-cbr-read-only). When evidence disagrees, record the difference instead of silently choosing a value.

### The three `.cbr` cookbooks

The table below comes from a read-only inspection of these actual files on 2026-11-04. Counts are header menu-count values, not results of a complete validated import.

| Attachment | Bytes | Product ID / name | Layout from block sizes | Declared recipes | Declared categories | Declared icons |
| --- | ---: | --- | --- | ---: | ---: | ---: |
| [e1SGMEUXXXXXX-001C.cbr](e1SGMEUXXXXXX-001C.cbr) | 2,484,977 | 12 / E1S | Standard | 27 | 6 | 27 |
| [e2SGMUKXXXXXX-001C.cbr](e2SGMUKXXXXXX-001C.cbr) | 2,478,787 | 9 / E2S | Standard | 45 | 9 | 36 |
| [menu-Fall-24-25-US-Ver1.cbr](menu-Fall-24-25-US-Ver1.cbr) | 1,730,400 | 11 / E2S STAR | STAR | 64 | 40 | 40 |

All three have header size 198, header version 2 and Merrychef vendor ID 0.

#### E1S sample

Internal configuration name: `e1SGMEUXXXXXX-001C`.

Use this as a smaller Standard-layout import case. Check recipe count, flat category membership, recipe order and shared icons. It adds coverage beyond the four older customer samples listed in the project's source inventory.

The categories block is 5,824 bytes: 64 records of 91 bytes. The groups block is 8,322 bytes: 64 groups of 65 two-byte words, plus a two-byte checksum. Recipe storage has capacity for 1,024 records of 1,448 bytes, not just the 27 declared recipes.

#### E2S sample

Internal configuration name: `e2SGMUKXXXXXX-001C`.

Use this as a second Standard-layout case with more recipes and categories. It has the same category/group capacities as the E1S file. It demonstrates why the parser must inspect layout rather than infer an old E2 structure from the name "E2S".

The recipe count exceeds the icon count. Do not assume one distinct icon per recipe; resolve references and deduplicate image content where appropriate.

#### Fall STAR sample

Internal configuration name: `Fall-24-25-US-Ver1.cbr`.

Use this to test sparse recipe slots, nested category interpretation and eikon-to-conneX tree conversion. It is also one of the files already analysed as source D10 in the project docs.

The categories block is 6,825 bytes: 75 records of 91 bytes. The groups block is 1,352 bytes: 75 groups of 9 two-byte words, plus a two-byte checksum. Recipe storage has capacity for 512 records of 1,448 bytes.

The existing analysis reports heater-off stages, names that become longer than 20 characters when lines are joined, and recipes outside categories in the STAR samples. Use these as checks, not as permission to alter data automatically.

**Verification boundary:** this note's direct inspection checked header metadata and block sizes only. It did not decode all recipes, validate CRCs, inspect parameter values or confirm languages. Earlier full-analysis claims in the project docs cover the older D10 files, including Fall, not these newly inventoried E1S/E2S files.

### ConverterSource/

[Source folder](ConverterSource/)

Merrychef's existing Python desktop tool, "Eikon to Connex Menu Converter". The emails say it was reverse-engineered: use it as evidence, not as an authoritative implementation or a dependency to copy into Menu Connect.

| File | Role | What to learn from it |
| --- | --- | --- |
| [con_extractor.py](ConverterSource/App/con_extractor.py) | Binary reader and extraction logic | Block offsets, recipe layouts, category references, language decoding, icon extraction and parameter handling |
| [con_writer.py](ConverterSource/App/con_writer.py) | conneX output generation | Recipe/menu JSON shape, IDs, defaults, resource paths, settings and package construction |
| [cbr_to_connex.py](ConverterSource/App/cbr_to_connex.py) | Conversion entry point | How reader and writer are connected; output handling |
| [main.py](ConverterSource/App/main.py) | GUI entry point | How the supplied desktop tool starts |
| [app_widget.py](ConverterSource/App/app_widget.py) | Main window | Conversion controls and progress handling |
| [app_thread.py](ConverterSource/App/app_thread.py) | Background worker | How the GUI runs conversion work |
| [app_address_bar.py](ConverterSource/App/app_address_bar.py) | File/folder selection | Input and output selection |
| [app_constants.py](ConverterSource/App/app_constants.py) | Shared constants and helpers | Tool labels, filters and shared behaviour |
| [required_packages.txt](ConverterSource/required_packages.txt) | Pinned dependency list | Old Qt, NumPy, OpenCV and packaging dependencies; not Menu Connect dependencies |
| `App/__pycache__/` | Generated Python bytecode | Nothing needed for the format specification; not source or test evidence |

Best use: follow one known recipe from its binary bytes through the extractor to the generated JSON, then compare that mapping with the project rules. Inspect images separately to catch colour-channel or orientation errors.

Running the tool is optional. Read its paths and side effects first, use a separate Python environment and an output folder outside the originals. The project source notes say the supplied audio assets are missing; no audio asset folder is present here. Successful output would still need validation against conneX rules and an oven-approved sample. Do not install this old dependency list into the app's toolchain.

Known limitations recorded in [sources.md, D11](../../../menu-manager/docs/sources.md#d11-merrychef-converter-source):

- STAR category entries are treated as recipes, corrupting the upper category levels.
- Every exported menu is top-level; Favourites are dropped.
- French is mapped to `en_US`.
- Heater-off temperature is written as `0 degF`; the correct conneX representation remains an open question.
- It does not enforce conneX limits or check CRCs.
- It copies oven settings rather than following the requested explicit include/exclude choice.

These are reasons to compare outputs, not to adopt them as expected results.

### emails.md

[Open emails](emails.md)

Customer requirements and attachment-delivery context, not a binary specification. The latest reply is recorded as D13 (2026-11-04) in the project source inventory; use that record and the current project decisions for status.

Michael's messages establish these requested behaviours, now recorded in D13 and the current project docs:

- Classify every field as **direct mapping**, **needs a default**, or **dropped**. Defaults need agreement; dropped data feeds the user warning.
- Convert eikon to conneX. conneX-to-eikon conversion is not required.
- Also support importing, editing and exporting eikon **without conversion**.
- At eikon import, let the user keep the cookbook as eikon or choose **Convert to conneX** before anything is saved. Conversion stores only the conneX cookbook; the original file stays untouched.
- Mark converted recipes as needing review. Clear that flag only after the user opens and saves the recipe.
- Exporting recipes still marked for review should **warn, not block**. This concerns the review flag; it does not by itself permit invalid oven values.
- Keep low-resolution eikon images as placeholders, flag them and allow replacement. Do not upscale.
- Show a conversion summary before library writes: recipes found, dropped fields, undersized images and oven settings.
- List eikon settings individually with include/exclude, defaulting to exclude. Use the same choice on conneX export to avoid spreading settings such as the scheduler.
- Do not build conneX-to-eikon conversion; it is not required.
- Keep the original eikon file untouched.

Gary's messages explain how the converter was delivered and point to [140123](https://dev.azure.com/WelBilt/Merrychef%20eikon/_workitems/edit/140123). The email also contains an archive password; it is deliberately not repeated here. It is not a cookbook-format field or an app requirement.

## 3. Binary facts that affect implementation

- Read offsets from the header. Physical block order can differ from header field order; do not assume fixed sequential placement.
- Distinguish capacity, declared count and populated slots. Follow the recipe-order list; do not import every allocated record.
- Recipe-order values are recipe slot numbers. Category recipe entries are **positions in that order list**, not slot numbers.
- Use zero-based indices: category 0 is Press&Go; category 1 is Favourites. These are not ordinary categories by default.
- Standard categories are flat. For STAR, the accepted depth rule is root category 2 -> groups -> products -> recipes. Drop the root for the two-level conneX/domain tree. Validate ranges, repeated references and cycles, and report fallback. See [ADR-0011](../../../menu-manager/docs/decisions/0011-eikon-star-category-tree.md).
- Preserve the full ordered recipe list even when some recipes belong to no category. A recipe may appear in several categories.
- eikon has no UUIDs. Import needs generated IDs and explicit mappings from slots/order positions to those IDs.
- Recipe records are 1,448 bytes in the supported layouts. Each holds up to six stages; stored temperature is tenths of Fahrenheit. Temperature zero means heater off, not zero degrees.
- Check Modbus CRC-16 where required: polynomial `0xA001`, initial value `0xFFFF`, stored big-endian. Header CRC handling is unresolved in the draft; do not reject files using an invented header rule.
- Up to four language slots need configured language IDs and matching decoders. Do not assume UTF-8 or import every slot as a language. The original D10 samples being ASCII does not validate multilingual decoding.
- Fixed-width text contains terminators and line breaks. Joining two 10-character name lines with a space can exceed conneX's 20-character limit.
- User icons are tiny, normally 43 x 43 pixels. Decode BGR565, produce a usable image and retain the low-resolution flag. A larger PNG wrapper does not improve image quality.

## 4. Conversion is not just renaming fields

| Area | eikon -> conneX concern | Working rule / unresolved point |
| --- | --- | --- |
| Recipe identity | No eikon UUID | Generate IDs; retain reference mapping during import |
| Recipe settings | eikon lacks conneX portion/state/weight | Project D12 records defaults `1`, `ambient`, `50` |
| Duration | eikon allows up to 1,800 s; conneX allows 600 s | Keep the value and report the limit problem; do not silently shorten |
| Microwave | eikon permits 1-4%; conneX does not | Report; do not silently round |
| Instructions | eikon text can exceed conneX's 30-character prompt | Preserve and report; do not silently truncate |
| Names | Joined lines can exceed 20 characters | Preserve and report |
| Heater off | Meaning of eikon zero is confirmed | Correct conneX JSON encoding is still Q-FMT-5 |
| STAR tree | Three levels vs two | Apply ADR-0011, validate and show the result |
| Images | Below expected conneX quality | Keep placeholder, flag, allow replacement; exact image spec still needed |
| Oven settings | Model-specific and potentially sensitive | Email requests opt-in per setting; draft instead omits eikon settings |
| Cooking result | Identical parameters need not cook identically in a new cavity | Separate review flag, cleared only on open/save; warn on export |

## 5. Current decisions and open questions

The current project docs supersede the earlier working assumptions in this note. D13 is recorded in [sources.md](../../../menu-manager/docs/sources.md#d13-merrychef-reply-on-conversion-eikon-editing-and-settings-2026-11-04); the detailed workflow is in [data-formats.md](../../../menu-manager/docs/data-formats.md#49-conversion-to-connex), and field-level rules remain a proposal in [eikon-to-connex-mapping.md](../../../menu-manager/docs/eikon-to-connex-mapping.md).

| Topic | Current rule | Still open |
| --- | --- | --- |
| Native eikon | Import, edit and export eikon cookbooks. The writer starts from the imported file. conneX-to-eikon conversion is out of scope. | Header checksum/write rules and oven acceptance (Q-FMT-7). |
| Conversion | At import, choose native eikon or **Convert to conneX**. Conversion runs before saving, creates only a conneX cookbook, and never changes the source file. | Confirm the Q-CONV-7 working assumption; format boundaries follow Q-CONV-8. |
| Field mapping | Classify data as Direct, Default, Dropped or Setting. Dropped data appears in the warning; Merrychef's culinary team must agree the defaults. | The mapping is a proposal, not approved. Model defaults and proposed values remain open (Q-CONV-4). |
| Review flag | Converted recipes need review until opened and saved in the editor. A pending flag warns on conneX export but does not block it. | No open policy question recorded; keep separate from validation errors. |
| Oven settings | On conversion and conneX export, list settings individually, include/exclude, default exclude. Excluded conneX settings come from that model's default settings file. | Merrychef must supply default files; setting encodings and mapping details still need confirmation (Q-CONV-4, Q-FMT-2). |
| Values and images | Keep out-of-range values and report them; do not silently alter them. Do not upscale eikon images; keep them as flagged placeholders. | Final conversion rules for long values/Favourites (Q-CONV-2), OFF encoding (Q-FMT-5), model pairing and image spec (Q-CONV-5). |

Other missing evidence includes a current conneX specification and representative files (Q-FMT-2), the per-model limits (Q-FMT-3), an approved conneX OFF example (Q-FMT-5), eikon writer guidance and oven tests (Q-FMT-7), and non-English eikon samples. Do not infer these from converter output.

## 6. How to use this material on the project

1. Use [data-formats.md](../../../menu-manager/docs/data-formats.md) and [open-questions.md](../../../menu-manager/docs/open-questions.md) as the current implementation baseline; consult the PDF and converter as evidence, not authority.
2. Start Standard-layout checks with the smaller E1S sample, then E2S, then STAR. Compare declared counts, ordered recipes, categories and rendered icons. The local E1S/E2S observations here are not full decoder validation.
3. Use the converter to investigate unclear bytes and mappings. Compare each result with the proposal in [eikon-to-connex-mapping.md](../../../menu-manager/docs/eikon-to-connex-mapping.md), and record what is confirmed versus still proposed.
4. Build synthetic tests for both supported layouts, sparse slots, missing references, CRC failures, multilingual text, heater off, long values and STAR fallback. Keep real files as optional local checks only.
5. Before conversion/export is accepted, obtain Merrychef agreement on the field mapping and defaults, target-model settings files, conneX/OFF/image guidance, and eikon writer acceptance. Validate generated packages against approved references, not just this converter.

## 7. Linked project documents

- [Data formats and domain model](../../../menu-manager/docs/data-formats.md): current draft model, mappings, validation, storage and M2 plan. Read sections 4.8 and 4.9 for eikon writing and conversion.
- [eikon-to-conneX field mapping](../../../menu-manager/docs/eikon-to-connex-mapping.md): D13 field-by-field proposal; not yet approved.
- [Source inventory and findings](../../../menu-manager/docs/sources.md): identifies D3/D4 (conneX), D7 (this PDF), D10 (four older samples), D11 (converter), D12 and D13 (customer answers). The E1S/E2S attachments here are not in its D10 set.
- [STAR category decision](../../../menu-manager/docs/decisions/0011-eikon-star-category-tree.md): accepted tree interpretation, checks and fallback.
- [Open questions](../../../menu-manager/docs/open-questions.md): current outstanding format, conversion and data decisions.

This note changes no project requirements or code. Header/layout findings above are new local observations; converter defects and deeper Fall-file findings are attributed to the existing project analysis.

## 8. Converter trial (2026-11-04)

Ran the supplied converter source on `e1SGMEUXXXXXX-001C.cbr`, using Python 3.13 with NumPy and OpenCV installed in a temporary environment outside the workspace. The source cookbook was read only.

- Binary parsing completed: 27 recipes, 6 declared categories and two language slots (`en_GB`, `en_US`).
- The generated intermediate JSON contained 27 recipes, 4 exported menus and 31 stages. The extractor wrote 28 icon images.
- Packaging stopped in `add_sound_files`: the converter expects an `Audio` directory with its tone files, which was not supplied. It left `custom.json`, `settings.json`, `manifest.json` and extracted icons, but created no `.zip` package.
- `settings.json` refers to `doorOpenTone.wav`, `endOfCookTone.wav`, `errorTone.wav` and `screenTouchTone.wav`. Do not treat the partial JSON or an archive with missing sound files as a complete conversion.
- Temporary artifacts are at `/tmp/eikon-convert-run.XfWg9g`. They contain cookbook data; keep them local and remove them when no longer needed.

This verifies that the converter can parse and map this E1S sample in the current environment. It does **not** validate CRCs, conneX schema compliance, package completeness, oven acceptance or correctness of the field mapping. For a full package test, obtain the expected audio assets and compare the result against the current data-format rules; do not substitute empty placeholder files.

## 9. Menu Connect raw reader assessment (2026-11-18)

The unstaged work in `menu-manager` is a **raw binary reader**, not an eikon importer. `readCbrFile`
accepts a `File`/`Blob`-compatible source and performs these steps:

1. Read the 198-byte big-endian header, including configuration name and 11 block offsets.
2. Derive physical block sizes from the sorted offsets, then identify Standard or STAR from
   category/group block sizes. E2 product id 4 and unknown layouts are refused.
3. Read the menu counts and declared recipe-order prefix.
4. Read only listed recipe slots. Names and instructions remain four slots of raw bytes.
5. Read the declared categories and their group entry arrays.
6. Read parameter entries into a map keyed by id.
7. Return user-icon and screen-saver pixel locations without reading their pixels.

The gallery demo can pick a `.cbr`, call the raw reader and render its byte fields as cp1252 text.
That display is a debug view, not domain mapping or an import preview.

### Real-file check

The current unstaged reader parsed all three local samples without source changes:

| Sample | Detected layout | Recipes read | Categories read | Icons | Parameters |
| --- | --- | ---: | ---: | ---: | ---: |
| E1S | Standard | 27 / 27 | 6 / 6 | 27 | 143 |
| E2S | Standard | 45 / 45 | 9 / 9 | 36 | 143 |
| Fall STAR | STAR | 64 / 64 | 40 / 40 | 40 | 143 |

The reader also selected the expected layouts and returned the expected screen-saver dimensions
from the image headers. The package tests, typecheck and full `pnpm verify` passed.

### What still stops this being an importer

- No Modbus CRC validation exists for recipes, categories, parameter entries or other required
  records. Header CRC remains unresolved as documented.
- No text decoder selects language ids/code pages, joins line breaks or reports invalid/empty text.
- No mapper creates domain UUIDs, maps order slots and order positions, converts temperatures and
  stages, or builds cookbook/category/references.
- No Standard/STAR semantic tree builder applies ADR-0011 or reports STAR fallback.
- No BGR565 image decoder, image dedupe, low-resolution flag or asset storage exists.
- Oven settings are raw parameter bytes only; no model pairing, mapping or include/exclude choices
  exist.
- No eikon domain mapper or semantic validation connects the raw reader to recipe/category issues
  or conversion reports.
- No original-source asset retention, native eikon editing/write round trip or conneX conversion
  exists.

The reader still returns parameter data keyed by id, so duplicate IDs overwrite earlier entries.
Parameter versions and record checksums are not returned. Preserve these fields if later validation
or source-preserving writes require them. Parameter values must also continue to exclude or mask
password fields.

The current tests are useful structural tests, but all fixtures have zero CRCs and omit real-file
corruption cases. Tests now cover invalid offsets, over-capacity counts and a truncated parameter
entry. Keep real cookbooks as optional local checks. Add committed synthetic cases for missing or
repeated recipe references, duplicate parameter ids and CRC failure when those checks are built.

## 10. Raw-reader scope clarification (2026-11-18)

The current slice reads cookbook data only. Domain mapping, semantic validation and assets are
later work; their absence in §9 is not a defect in this slice. The reader reads image headers and
returns offsets and dimensions, but does not read image pixels. Instrumented reads on all three
samples confirmed that boundary.

Raw-reader findings:

- The reader loads the entire parameters block and returns every value. The v0.6 specification
  identifies ids 23–26 as password fields. All three samples returned non-empty entries for ids
  24 and 25. The gallery renders all parameter bytes. Their contents were not inspected or
  recorded. This conflicts with [data-formats.md §4.7](../../../menu-manager/docs/data-formats.md#47-value-conversion-eikon--domain),
  which says passwords are never read.
- Duplicate parameter ids overwrite earlier entries. Parameter versions and record checksums are
  not returned. Keep the source file available for later CRC checks, or retain the necessary
  non-asset record bytes. Preserve duplicate/count evidence if later validation needs it.
- `readCbrFile` and `readMccbPackage` now return `Result` issues for expected file errors. CBR
  rejects invalid block offsets, truncated required blocks, oversized menu counts and over-capacity
  group counts. MCCB translates expected ZIP and JSON parse failures into issues.
- The gallery decodes every byte array as Windows-1252, including binary parameter values and
  text in other encodings. It is not a faithful raw-byte display.

Corrections to §9: text fields are already cut at the first zero byte; only language decoding and
line handling are deferred. The whole recipe block is read, though only listed slots are parsed.
A truncated parameter block or entry returns `eikon.file-invalid`. The real-file checks established
successful parsing and matching counts, not correctness of every field.

## 11. Writer first slice (2026-11-23)

`writeCbrCookbook` in `menu-manager/packages/formats/src/cbr` writes a cookbook back into a copy of
its original file (data-formats.md §4.8). The gallery demo has a **Write .cbr** button after a
`.cbr` import.

Sample facts used by the writer, checked on E1S, E2S and Fall STAR:

- Record CRCs (recipes, categories, menu count, recipe order, groups block) all match Modbus
  CRC-16 over the record without its checksum, stored big-endian.
- Unlisted recipe slots, unused category records and unused group entries are `0xFF`. Unused
  recipe-order entries are `0xFFFF`. Stage bytes after `StageCount` and text after the zero are 0.
- The menu-count padding byte is not zero (E1S `0x01`, Fall `0x0E`); the writer keeps it.
- Instruction lines run up to 18 characters, at most 3 lines. D7 gives 50 characters and up to 4
  line breaks, but no line width.

Round trip of an unchanged import, with real browser icon conversion: no issues; header,
parameters, app strings, screen saver and user icons are unchanged. Every recipe record is
byte-identical at its new slot. Differences come only from slots 0, 1, 2… and, for STAR,
sub-category reindexing.

Open points: instruction wrap width, icon for a record without an image (writer uses 0), header
checksum (Q-FMT-7), oven acceptance of written files.

### Converter cross-check (2026-11-23)

Ran the D11 converter's parser and JSON generation (`Writer` without audio/zip) on each original
sample and on its unchanged round-trip copy. The converter skips CRCs, so this checks parsing only.

- E1S, E2S: everything the converter extracts or generates matches (counts, parameters, recipes
  with stages, categories, entries, pre-heats, mode, screen saver, icon PNG hashes, `settings.json`,
  `manifest.json`, `custom.json` with ids replaced by names).
- Fall STAR: the same, except raw group entries. They are category indices and differ by the
  sub-category reindexing. Resolved by name, the tree is identical (6 groups, 31 products, 62
  entries). `custom.json` differs only because the converter reads group entries as recipes
  (ADR-0011).

### Converter cross-check (2026-11-23)

Ran the converter's `Extractor` (D11) on each sample and on our written copy, in a temporary
Python 3.14 env with NumPy and headless OpenCV. Compared everything it parses.

- E1S, E2S: recipes, stages, names, icon refs, categories, groups, parameters, languages, unit,
  preheat values, mode and the extracted icon PNGs are identical.
- Fall STAR: the same, except categories and groups, which differ by sub-category reindexing.
  Resolved by name with the ADR-0011 depth rule, the tree (6 groups, 31 products, their recipes
  and icons) is identical. The converter's own range check reports the same 9 recipes on both
  files (heater-off stages with temp 0 and fan 0 fail its 212–527 °F and 10–100 % fan checks).
- An edited E1S copy (renamed recipe, +5 s stage time) shows exactly that one recipe changed.
- The converter does not check any CRC, so this does not test checksums or oven acceptance.
- Language id 3 is `fr_FR` in our table but `en_US` in the converter (commented `LID_FRENCH`).
  E1S uses ids 0 and 3, and its slot 1 is empty. Which one is right needs Merrychef.
