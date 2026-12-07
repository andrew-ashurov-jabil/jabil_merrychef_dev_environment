# Related repos

Other repos in Azure project "Merrychef eikon" that read or write the files menu-manager handles.
Clones live in `meta/repos/`. Never copy code, samples or secrets into menu-manager.

- Update a clone: `git -C meta/repos/<name> pull` (SSH, same key as menu-manager).
- Local changes only on `local/*` branches. Never push them; `.git/hooks/pre-push` refuses `local/*`. Rebase onto `origin/master` now and then.
- `merrychef-ui-software` branch `local/desktop-run`: patches to run the oven UI in Docker. Setup in `meta/oven-ui/`.

## merrychef-ui-software (conneX oven UI)

Azure: `Merrychef UI Software`. Qt/C++ + QML, active (commits Nov 2026). The conneX oven's own `.mccb` / `.mcsf` reader and writer. No `.cbr` code.

Entry points:

- `application/src/domain/ImportJob.cpp`: unzip, find manifest, import menu, recipes, categories, settings. Warning names (`BarcodeValidationFailed`, `MultipleRecipesForBarcode`, ...) at top.
- `application/src/domain/ExportJob.cpp`: what the oven writes on export (manifest, `compatibility.version`).
- `application/src/domain/Recipe.cpp` `makeRecipe` / `serialize`: recipe JSON ↔ oven. `Category.cpp`, `Menu.cpp` same for categories and menu.
- `application/inc/utils/UtilsConstants.h`: every JSON key name (`st_recipe*`, `st_category*`, `st_menuPressAndGo`).
- `application/inc/utils/JsonImportUtils.h`: date parsing, image paths.
- `application/src/settings/`: settings keys and defaults (`SettingsManager.cpp`, `FactorySettings*`).
- `application/src/system/USBManager.cpp`, `UpdateManager.cpp`: file types on USB, export file names.
- `tests/TestFiles/cookbook/`: `.mccb` / `.mcsf` samples, incl. broken ones, barcode cases, nulls, passwords.

Branches (checked 2026-11-30, 275 remote branches):

- `master`: mainline, newest merged code. Clone is on it.
- `Merrychef-5.0.x`, `Merrychef-LKN-5.0.0-*`, `Appertronix-0.0.x`: release lines cut 2026-02-25, hotfixes only. What shipped ovens run.
- `Merrychef-5.1.0_preview#3` (2026-11-13, 97 commits not in master): format changes. `null` allowed in optional fields, product state / quantity in cookbook, new settings keys. Check it before trusting master for format questions.
- `Benjamin/<ticket>`: feature branches. `develop`: dead since 2022.
- Diff a branch: `git diff origin/master...'origin/<branch>' -- application/src/domain application/inc/utils`.

Local tests:

- CI (`azure-pipelines.yml`) builds on Ubuntu 22.04, Qt 6.5.3 via `aqtinstall`, then runs `./tests/tests`.
- `tests/domain/TestImportExport.cpp` runs the real `ImportJob` / `ExportJob` on `.mccb` files: round trip, broken files, warnings, barcodes, passwords. Needs `unzip` on PATH.
- To check a menu-manager export against the oven importer, add a data row there pointing at the file and run the suite in a Linux container. Keep the harness in `meta/tmp/<ticket>/`.

Facts found:

- Recipe `name` and step `prompt.message` are read as translation objects, not plain strings.
- Dates parse as ISO only (`Qt::ISODate`). Anything else raises `InvalidValueException`. Export omits unset dates.
- Missing `settings.weight` / `portion` / `state`: oven keeps the old value, else defaults 50 / 1 / ambient.
- Barcode: 4–36 chars, unique per oven. Missing, invalid or duplicate barcode: oven generates a new one.
- Fahrenheit set points convert to °C on import. Temperature 0 shows as "OFF" (`Utils::temperatureToString`).

## eikon-qts-starbucks (eikon firmware, STAR)

Azure: `eikon-qts-starbucks`. Elreha C/C++ (Qt simulator build), versions 005.x (Starbucks). The eikon oven's `.cbr` reader and writer.

Entry points:

- `Source/App/BTI_Structs.h`: `RECIPE`, `RECIPESTAGE`, `CATEGORY`, `MENU_COUNT`, value ranges in comments, `MAX_*` limits, `SUBGROUPS` (STAR) vs flat layout, `LANGUAGES` enum (language ids).
- `Source/App/appCbrFile.h`: block address macros, `CBRHEADERINFO`, parameter block header, `CBR_PARA_*` parameter ids.
- `Source/App/appCbrFile.c`: builds the parameter block.
- `Source/App/AppUsb.cpp`, `AppUpdate.cpp`: USB import, header and CRC checks (`UPDATE_CRC_HEADER_ERROR`).
- `Source/App/BTI_MerryChefEdit.cpp`, `BTI_MerryChefReorg.cpp`: on-oven recipe edit and reorder rules.
- `Source/Release/*.cbr`: factory cookbooks per model and version (e1s–e6, lite, uno, STAR). Real files, local tests only.
- Only branch `master` (v005.000.009, 2026-04-23).
- Oven runs this firmware on a Renesas H8S/2378 board (HEW project, E10A debugger files). `BTI.pro` builds a PC simulator `QTS` from the same menu/edit code: Qt 4.8 / 5.1 MinGW on Windows.
- Local tests now: `Release/*.cbr` as inputs for menu-manager read → write → byte compare, and the structs for checks.
- Later (todo): spike running the simulator in Docker like `meta/oven-ui/`, about half a day:
  1. Qt 5.15 image (Ubuntu 20.04 apt), 32-bit build if structs need it.
  2. Branch `local/desktop-run`: fix 26 files with backslash includes (`"app\BTI_structs.h"`) and wrong-case names (`<QFile.h>`), get `QTS` to compile.
  3. Pad a `Release/*.cbr` to 4 MB as `PM4MB.bin`, add `BTS.ini` (config), check the cookbook shows.
  - Simulator reads and writes cookbook via `PM4MB.bin` (`vHalPersReadBuf` / `vHalPersWriteBuf` in `QT_Main.cpp`). Hardware is stubbed there too; no IO emulator needed.
  - USB import/export likely not simulated (`AppUsb.cpp`, `AppUpdate.cpp`, `appCbrFile.c` not in `BTI.pro`): swap `PM4MB.bin` in, diff it after edits.
  - Open: `.cbr` → `PM4MB.bin` mapping, byte order (file big-endian, PC little-endian). Stop if step 2 turns into a port.

## eikon-qts-firmware (eikon firmware, general market)

Azure: `Eikon QTS Firmware`. Same code base, versions 004.x (general market, Standard layout). Same entry points under `Source/App/`. Last commit 2025-06-06. Branch `Starbucks` (005.000.008) is older than eikon-qts-starbucks; `Hasan/generate-hws` is a build-script fix only.

## Open points these repos may answer

From `menu-manager/docs/data-formats.md` §8. Unverified leads; confirm before using.

| ID        | Where to look                                                                                |
| --------- | -------------------------------------------------------------------------------------------- |
| Q-FMT-10  | ui-software `JsonImportUtils.h`: ISO dates only                                              |
| Q-DATA-10 | ui-software `ImportJob::importRecipe`: oven generates missing barcodes                       |
| Q-FMT-5   | ui-software `Recipe.cpp` set point import, `Utils::temperatureToString` (0 = OFF)             |
| Q-FMT-6   | ui-software `CookbookItemsModel.cpp`, `CookbookCategoriesScreen.qml`                          |
| Q-SET-1   | ui-software `ImportJob::importSetting`, `application/src/settings/`, `tests/TestFiles` settings |
| Q-FMT-7   | firmware `AppUsb.cpp`, `AppUpdate.cpp`: header checksum and write rules                      |
| Q-FMT-4   | firmware `LANGUAGES` enum, `BTI_Strings.cpp`, `BTI_Fonts.cpp`: language ids and code pages   |
| Q-FMT-8   | firmware `RECIPESTAGE` comments, `BTI_MerryChefEdit.cpp`: eikon edit limits                  |

## Not cloned

- `Merrychef UI Test` (147 MB): UI test automation for the conneX oven. `databasegen/default/cookbook` holds a default cookbook as SQL.
- `language-tool`: Qt `.ts` ↔ xlsx converter for oven UI translations.
- `kccm-*`, `IoTAgent`, `iot-agent-sources`, `siot-sdk`: Kitchen Connect cloud and IoT. Firmware/menu update over cloud only.
- Test rigs, SRB/IO firmware, screen grabber, system update: hardware.
