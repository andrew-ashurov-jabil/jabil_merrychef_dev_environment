#!/bin/bash
# Usage: docker/dev.sh image | build | ui | shell | skip-factory | skip-preheat [°C, default 274 = 525 °F]
# UI in browser: http://localhost:6080/vnc.html  Fake USB stick: ../usb
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
SRC="$HERE/../../repos/merrychef-ui-software"
TTY=(); [ -t 0 ] && TTY=(-it)
RUN=(docker run --rm "${TTY[@]}" --name oven-ui --platform linux/amd64
     -v "$HERE/run.sh":/usr/local/bin/run.sh -v "$HERE/io.py":/usr/local/bin/io.py
     -v "$HERE/skip_factory.py":/usr/local/bin/skip_factory.py
     -v "$SRC":/src -v oven-ui-build:/build -v "$HERE/../usb":/media/usbstorage/sda1
     -e DESKTOP_RUN=1 -p 6080:6080 oven-ui-dev)
case "$1" in
  image) docker build --platform linux/amd64 -t oven-ui-dev "$HERE" ;;
  build) "${RUN[@]}" run.sh build ;;
  ui)    "${RUN[@]}" run.sh ui ;;
  shell) "${RUN[@]}" bash ;;
  # The app keeps its DBs in memory and writes them back, so stop it before editing.
  skip-factory) docker rm -f oven-ui >/dev/null 2>&1 || true; "${RUN[@]}" python3 /usr/local/bin/skip_factory.py ;;
  # Cavity temperature registers 0 and 1 count 0.01 °C; register 4 = preheat ready.
  skip-preheat) T=$(( ${2:-274} * 100 )); docker exec oven-ui python3 /usr/local/bin/io.py input 0=$T 1=$T 4=1 | tail -1 ;;
  *) echo "usage: dev.sh image|build|ui|shell|skip-factory|skip-preheat [°C]" >&2; exit 2 ;;
esac
