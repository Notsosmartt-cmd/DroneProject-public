#!/bin/bash
# One-time setup in WSL for exporting YOLO models to the Raspberry Pi AI Camera (Sony IMX500).
# Ultralytics' imx export needs Linux, Python 3.10-3.12 and Java 17. No sudo needed: Java is a portable Temurin JRE
# unpacked under ~/opt. The venv is ~/venvs/imx.
set -euo pipefail
V=$HOME/venvs/imx
if [ ! -x "$V/bin/python" ]; then
  python3 -m venv "$V"
fi
"$V/bin/pip" install -q --upgrade pip
"$V/bin/pip" install -q ultralytics
# The export's own extras (Ultralytics would install these on first export; installed here so the export is repeatable)
"$V/bin/pip" install -q "model-compression-toolkit>=2.4" "imx500-converter[pt]>=3.16" "edge-mdt-cl" onnx onnxruntime || \
  echo "note: some IMX extras failed to install here; the export will try again"
if ! ls -d "$HOME"/opt/jdk-17* >/dev/null 2>&1; then
  mkdir -p "$HOME/opt"
  url="https://api.adoptium.net/v3/binary/latest/17/ga/linux/x64/jre/hotspot/normal/eclipse"
  curl -fsSL -o /tmp/temurin17.tar.gz "$url"
  tar -xzf /tmp/temurin17.tar.gz -C "$HOME/opt"
  rm -f /tmp/temurin17.tar.gz
fi
J=$(ls -d "$HOME"/opt/jdk-17* | head -1)
"$J/bin/java" -version 2>&1 | head -1
"$V/bin/python" -c "import ultralytics, torch; print('ultralytics', ultralytics.__version__, 'torch', torch.__version__)"
"$V/bin/pip" list 2>/dev/null | grep -iE "model.compression|imx500|edge-mdt|sony|onnx" || true
