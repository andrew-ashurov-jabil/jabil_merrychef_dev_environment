#!/usr/bin/env python3
# Usage: skip_factory.py  Marks oven Factory Setup done in the DBs under /build/application. Run with the UI stopped.
import sqlite3, sys
from pathlib import Path

DB = Path("/build/application")
STEPS = [
    "FactorySetSerialNumberScreen.qml", "SettingsConnectivityScreen.qml", "SettingsDateAndTimeScreen.qml",
    "DiagnosticViewScreen.qml", "ServiceSettingTemperatureCalibration.qml", "tests/SoakTest.qml",
    "SettingsUpdatesScreen.qml", "tests/CoolDownTest.qml", "tests/MicrowaveLeakageTest.qml", "tests/CDRHTest.qml",
]

if not (DB / "data_settings").exists():
    sys.exit("No oven DB yet: run dev.sh ui once, then stop it.")

settings = sqlite3.connect(DB / "data_settings")
settings.execute("update settings set isFactorySetupComplete = 1")
settings.commit()

factory = sqlite3.connect(DB / "data_factory_setup")
factory.executemany("delete from factory_setup_progression where key = ?", [(s,) for s in STEPS])
factory.executemany("insert into factory_setup_progression (key, passed) values (?, 1)", [(s,) for s in STEPS])
# To pick another model, see FactorySettings::Model (1 = conneX 12, 13 A).
factory.execute("update factorysettings set model = 1 where model = 0")
factory.commit()
print("Factory Setup marked done.")
