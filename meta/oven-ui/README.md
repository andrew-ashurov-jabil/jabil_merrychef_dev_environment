# Oven UI in Docker

Status (2026-11-30): oven UI runs; import, export and editing work. Phase 1 tests built, not run yet.

## Use

Files in `docker/`. Clone branch `local/desktop-run` in `meta/repos/merrychef-ui-software` holds the patches (one local commit).

- `docker/dev.sh image`: build the image (Ubuntu 22.04 amd64, Qt 6.5.3 + qt5compat + qtshadertools).
- `docker/dev.sh build`: build UI, emulator, tests into Docker volume `oven-ui-build` (incremental).
- `docker/dev.sh ui`: start. Open http://localhost:6080/vnc.html. Two windows: oven UI ("Application Window") and the IO board emulator (register table).
- `docker/dev.sh shell`: bash in the container.
- `docker/dev.sh skip-factory`: mark Factory Setup done (stops the UI).
- `docker/dev.sh skip-preheat [°C]`: fake preheat done on the running UI (default 274 °C = 525 °F).
- USB stick: `usb/` here = `/media/usbstorage/sda1/` in the container, always "inserted".
- IO registers from a shell: `docker exec oven-ui python3 /usr/local/bin/io.py input 6=1` (or edit in the emulator window).
- Oven DB and settings live in the `oven-ui-build` volume and survive restarts. Reset: `docker volume rm oven-ui-build`, then build again.
- Rebase patches: `git -C meta/repos/merrychef-ui-software rebase origin/master` on `local/desktop-run`, then `dev.sh build`.

Boot fixes in `docker/run.sh`: input registers 7 (air filter) and 8 (power switch) set to 1, `original_version` and `welbilt/.powered_up` marker files created (skip E108 and the first-use copy to eMMC). The app restarts when it exits (oven shutdown = reboot).

Skip Factory Setup: `docker/dev.sh skip-factory` (stops the UI, needs one earlier `dev.sh ui` run so the DBs exist), then `dev.sh ui`. It sets model 1 (conneX 12, 13 A) when none is set. By hand, with the UI stopped: set `settings.isFactorySetupComplete = 1` in `/build/application/data_settings` and mark steps passed in `data_factory_setup.factory_setup_progression`. The app works on copies in container `/tmp`, so edit only while it is stopped. `data` is a legacy file, not used.

## Oven steps

Click and hold in noVNC = press and hold on the touch screen. Drag the emulator window aside when it covers the oven screen.

### Boot

1. `docker/dev.sh ui`, wait ~40 s, open http://localhost:6080/vnc.html, Connect.
2. Oven-off screen: tap the power button.
3. Fresh volume only: Factory Setup shows. `docker/dev.sh skip-factory`, then `dev.sh ui` again.
4. Preheat screen waits for heat: `docker/dev.sh skip-preheat` (another target: `skip-preheat 230`, in °C).
5. Home screen in Full Serve mode: Recipe Creation, Press & Go, Clean, Preheat, Settings.

Locked oven or Quick Serve mode (no gear, no Press & Go): press and hold the clock (top right) 5 s, enter password, Settings → Modes: Locked off, Full Serve on.

### Import and export

- Import: put `.mccb` anywhere in `usb/` (searched recursively; `.zip` in `usb/welbilt/menu/`). Settings → Updates → Update to Oven, pick the file, wait for "Oven menu updated".
- Export: Settings → Updates → Download to USB. Writes `package-<date>.mccb` and `.zip` to `usb/`.
- Settings → About shows the last imported menu name and file.

### Create

- Recipe: Home → Recipe Creation. Set stages, then Save (disk icon): name, image, barcode, categories, save.
- Category or recipe inside the cookbook: Press & Go → last tile "Add Category or Recipe" (in a category: "Add Recipe").

### Edit

1. Home → Press & Go, open the category.
2. Press and hold the recipe or category tile until the menu shows: pencil = edit, copy, Delete. Hold and move = drag to reorder (not in Favourites).
3. Recipe editor: tap temperature, time (m:s), fan % or microwave % on a stage for the keypad. `+` adds a stage (max 6). Note icon = stage instruction text and picture.
4. Save (disk icon), then name, image, barcode, categories, save again.

Cook timers do not count down: the emulator does not drive stage registers 5 and 19 (its Auto Cook output is commented out in `emulator/AutomationPage.cpp`). Not needed for import, export or edit.

## Phase 1: import tests

Goal: run menu-manager `.mccb` exports through the real oven importer locally and read its warnings.

Plan:

1. Linux container: Ubuntu 22.04, Qt 6.5.3 via `aqtinstall` (modules qtserialbus, qtserialport, qtmultimedia), apt packages from `azure-pipelines.yml`, plus `unzip`.
2. Build `meta/repos/merrychef-ui-software` (`qmake ../Merrychef.pro && make`), run `./tests/tests` once to confirm a green baseline.
3. Add a data row to `tests/domain/TestImportExport.cpp` (`testWarningFiles` / `testMenuImportExport`) pointing at a menu-manager export. Run the domain suite only (`-t` with the id from `tests/main.cpp`).
4. Repeat on branch `Merrychef-5.1.0_preview#3` (format changes not in master).

## Phase 2: run the oven UI by hand

Goal: click through the real oven UI in a container (browse, edit recipes, import, export). No OCR.

Plan:

1. Same container plus Xvfb + x11vnc + noVNC. Open the UI in a browser.
2. Build `emulator/` too (Qt widgets, Modbus TCP server). It stands in for the IO board.
3. Local patches, on `local/desktop-run` only, never pushed (done):
   - `application/src/main.cpp`: `g_kModbusConnectionType` → `eTCP` so the UI talks to the emulator; `DESKTOP_RUN` skips the `/media/service` partition wait.
   - `USBManager.cpp`: with `DESKTOP_RUN`, `/media/usbstorage/sda1/` counts as an inserted stick. Needed for USB import and for export, which writes to USB only.
4. Import without USB: copy zip to `/media/service/welbilt/updates/menu/`, set `menuUpdateAvailable` in the remote update status file, send the D-Bus signal (see `UpdateManager.cpp` ~L740 and UI Test repo `START_MENU_UPDATES_COMMAND`). Needs a system D-Bus in the container.
5. Host is arm64. Qt 6.5.3 (CI version) has no Linux arm64 build in aqt: use an amd64 image (slow) or try a newer Qt for arm64.

Risks: hard-coded device paths (`/opt`, `/media/service`, `/dev/ttymxc0`), libudev, multimedia, screen size for the oven panel.
Fallback: real UI board over SSH, as the UI Test repo does (`root@10.10.10.2`, emulator on PC). Ask lead.

Rules: test files and results stay here (not in any repo). Commits to merrychef-ui-software only on `local/*`, never pushed. Never mention in menu-manager.

Context: `meta/docs/related-repos.md`.
