# To match the oven UI CI (plus qt5compat, qtshadertools for QML effects), build for linux/amd64 (Ubuntu 22.04, Qt 6.5.3).
FROM --platform=linux/amd64 ubuntu:22.04

ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends \
      build-essential pkg-config python3 python3-pip ca-certificates \
      libgl1-mesa-dev libudev-dev libpulse-dev protobuf-compiler libprotobuf-dev \
      libdbus-1-3 dbus dbus-x11 unzip zip \
      libxkbcommon-x11-0 libxcb-cursor0 libxcb-icccm4 libxcb-image0 libxcb-keysyms1 \
      libxcb-randr0 libxcb-render-util0 libxcb-shape0 libxcb-xinerama0 libxcb-xkb1 \
      libegl1 libfontconfig1 libglib2.0-0 fonts-dejavu-core \
      xvfb x11vnc novnc websockify \
    && rm -rf /var/lib/apt/lists/*

RUN pip3 install --no-cache-dir aqtinstall==3.1.21 \
    && python3 -m aqt install-qt linux desktop 6.5.3 gcc_64 --outputdir /opt/Qt \
         -m qtserialbus qtserialport qtmultimedia qt5compat qtshadertools

ENV PATH=/opt/Qt/6.5.3/gcc_64/bin:$PATH \
    LD_LIBRARY_PATH=/opt/Qt/6.5.3/gcc_64/lib

# To move the UI and emulator windows apart, run a small window manager.
# To work around archive.ubuntu.com outages, use the kernel.org mirror.
RUN sed -i 's|http://[a-z.]*ubuntu.com/ubuntu|https://mirrors.edge.kernel.org/ubuntu|' /etc/apt/sources.list \
    && apt-get update && apt-get install -y --no-install-recommends openbox && rm -rf /var/lib/apt/lists/*

COPY run.sh /usr/local/bin/run.sh
WORKDIR /build
EXPOSE 6080
