#!/bin/bash
# Usage: run.sh build | run.sh ui
set -e
case "$1" in
  build)
    cd /build
    qmake /src/Merrychef.pro CONFIG+=debug
    make -j"$(nproc)"
    ;;
  ui)
    mkdir -p /media/service /run/dbus && dbus-daemon --system --fork || true
    Xvfb :0 -screen 0 1920x1080x24 &
    export DISPLAY=:0
    sleep 1
    openbox &
    x11vnc -display :0 -forever -shared -nopw -quiet &
    websockify --web /usr/share/novnc 6080 localhost:5900 &
    (cd /build/emulator && ./emulator -c tcp -a 127.0.0.1 -p 55555 -r 8080 &)
    sleep 2
    # To skip oven boot errors: power switch on (E76), air filter in, user partition marker present (E108).
    python3 /usr/local/bin/io.py input 7=1 8=1 >/dev/null
    touch /build/application/original_version
    # To skip the first-use copy to eMMC (no eMMC here), mark the oven as already powered up.
    mkdir -p /build/application/welbilt && touch /build/application/welbilt/.powered_up
    # To act like an oven reboot after shutdown or restart, start the app again when it exits.
    cd /build/application
    while true; do ./application || true; sleep 2; done
    ;;
  *) echo "usage: run.sh build|ui" >&2; exit 2 ;;
esac
