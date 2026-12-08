#!/bin/bash
# Installs what the C++ node needs on the Pi 4 (Pi OS Lite 64-bit, Debian 12):
#   OpenCV and libcamera development files, MAVSDK (same version as on the PC), and the NCNN C++ library.
# Also removes ModemManager (it probes serial ports) and sets the Wi-Fi country to US.
# Run on the Pi: bash install_node_deps.sh  (needs sudo and internet; on the bench, through tools/pi_proxy.py)
set -euo pipefail

MAVSDK_VER=4.3.0
MAVSDK_DEB=libmavsdk-dev_${MAVSDK_VER}_debian12_arm64.deb
MAVSDK_SHA=a2eda982896dc4f878f0a6978d8209cbdc811fd2e05c00b53dbe23b61a7dbea2   # GitHub release digest
NCNN_TAG=20261020          # same release as the ncnn Python package used for the benchmark
SRC=$HOME/src

echo "== $(date -Is) apt packages"
sudo apt-get update
sudo DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends \
  git ninja-build pkg-config libopencv-dev libcamera-dev

echo "== $(date -Is) ModemManager"
sudo apt-get purge -y modemmanager
sudo apt-get autoremove -y

echo "== $(date -Is) Wi-Fi country US"
sudo raspi-config nonint do_wifi_country US
grep -o 'cfg80211.ieee80211_regdom=[A-Z]*' /boot/firmware/cmdline.txt || true

echo "== $(date -Is) MAVSDK $MAVSDK_VER"
mkdir -p "$SRC"
cd "$SRC"
if [ ! -f "$MAVSDK_DEB" ]; then
  curl -fL --retry 3 -o "$MAVSDK_DEB" \
    "https://github.com/mavlink/MAVSDK/releases/download/v${MAVSDK_VER}/${MAVSDK_DEB}"
fi
echo "$MAVSDK_SHA  $MAVSDK_DEB" | sha256sum -c -
sudo apt-get install -y "./$MAVSDK_DEB"
sudo ldconfig

echo "== $(date -Is) NCNN $NCNN_TAG (C++ library, CPU only)"
cd "$SRC"
if [ ! -d ncnn ]; then
  git clone --depth 1 --branch "$NCNN_TAG" https://github.com/Tencent/ncnn.git
fi
cd ncnn
git submodule update --init --depth 1 || true
cmake -S . -B build -G Ninja -DCMAKE_BUILD_TYPE=Release -DCMAKE_INSTALL_PREFIX=/usr/local \
  -DNCNN_VULKAN=OFF -DNCNN_BUILD_EXAMPLES=OFF -DNCNN_BUILD_TOOLS=OFF -DNCNN_BUILD_TESTS=OFF \
  -DNCNN_BUILD_BENCHMARK=ON -DNCNN_SHARED_LIB=ON
cmake --build build -j4
sudo cmake --install build
sudo ldconfig

echo "== $(date -Is) done"
