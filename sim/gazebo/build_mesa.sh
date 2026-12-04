#!/usr/bin/env bash
# Build Mesa 26.2.8 (d3d12 driver only) into ~/opt/mesa-26.2.8 for the drone simulation, without sudo.
#
# Why: Ubuntu 24.04's Mesa 25.2.8 leaks memory in its d3d12 driver (command-signature cache bug, Mesa issue
# 16690, fixed upstream in 26.2.7). Gazebo draws through that driver under WSL. run_sim.sh and reopen_window.sh
# use this build when it exists; Ubuntu's own Mesa stays installed and is used by everything else.
#
# Inputs, all checked or official:
#   - Mesa source: archive.mesa3d.org/mesa-26.2.8.tar.xz, checked against the SHA256 in Mesa's own
#     docs/relnotes/26.2.8.rst (main branch);
#   - build tools and X11 headers: Ubuntu 24.04's archive via `apt-get download` (no root), unpacked into
#     ~/mesa-build/sysroot;
#   - meson >= 1.4 and mako: PyPI, installed with pip --target into ~/mesa-build/py;
#   - DirectX-Headers: fetched by Mesa's own meson wrap (GitHub release, checksum in the wrap file).
#
#   bash sim/gazebo/build_mesa.sh
set -euo pipefail

VER=26.2.8
SHA256=58878dbad3a4bf7ec29639f5db8e2905631a52169729282a2f2614adf3cecbcf
B=$HOME/mesa-build
PREFIX=$HOME/opt/mesa-$VER
SYSROOT=$B/sysroot
mkdir -p "$B/dl" "$B/debs" "$SYSROOT" "$B/src"

# 1. source
cd "$B/dl"
[ -f mesa-$VER.tar.xz ] || curl -sSfL -o mesa-$VER.tar.xz https://archive.mesa3d.org/mesa-$VER.tar.xz
echo "$SHA256  mesa-$VER.tar.xz" | sha256sum -c -
[ -d "$B/src/mesa-$VER" ] || tar -xJf mesa-$VER.tar.xz -C "$B/src"

# 2. tools and headers from Ubuntu's archive, unpacked locally
cd "$B/debs"
PKGS="bison flex m4 libxcb-glx0-dev libxcb-dri3-dev libxcb-present-dev libxcb-sync-dev libxcb-randr0-dev
      libxcb-xfixes0-dev libxshmfence-dev libxxf86vm-dev libxcb-shape0-dev libxcb-render0-dev
      libxcb-glx0 libxcb-dri3-0 libxcb-present0 libxcb-sync1 libxcb-randr0 libxcb-xfixes0 libxshmfence1 libxxf86vm1
      libxcb-shape0 libxcb-render0"
for p in $PKGS; do ls ${p}_*.deb > /dev/null 2>&1 || apt-get download "$p" > /dev/null; done
for d in *.deb; do dpkg-deb -x "$d" "$SYSROOT"; done
# the unpacked xcb headers include their neighbours ("xcb.h") by relative path: link the system's in beside them
for h in /usr/include/xcb/*.h; do [ -e "$SYSROOT/usr/include/xcb/$(basename "$h")" ] || ln -s "$h" "$SYSROOT/usr/include/xcb/"; done
# point the unpacked pkg-config files at the local copy
for pc in "$SYSROOT"/usr/lib/x86_64-linux-gnu/pkgconfig/*.pc "$SYSROOT"/usr/share/pkgconfig/*.pc; do
  [ -f "$pc" ] && sed -i "s#^prefix=/usr#prefix=$SYSROOT/usr#" "$pc"
done
export PATH="$SYSROOT/usr/bin:$PATH"
export BISON_PKGDATADIR="$SYSROOT/usr/share/bison"
export M4="$SYSROOT/usr/bin/m4"
export PKG_CONFIG_PATH="$SYSROOT/usr/lib/x86_64-linux-gnu/pkgconfig:$SYSROOT/usr/share/pkgconfig:${PKG_CONFIG_PATH:-}"
export CPATH="$SYSROOT/usr/include:${CPATH:-}"   # some targets include xcb/dri3.h without listing the dependency
export LIBRARY_PATH="$SYSROOT/usr/lib/x86_64-linux-gnu:${LIBRARY_PATH:-}"
export LD_LIBRARY_PATH="$SYSROOT/usr/lib/x86_64-linux-gnu:${LD_LIBRARY_PATH:-}"

# 3. meson and mako
[ -d "$B/py/mesonbuild" ] || pip3 install --quiet --target "$B/py" 'meson>=1.4' mako
export PYTHONPATH="$B/py:${PYTHONPATH:-}"
MESON="python3 -m mesonbuild.mesonmain"

# 4. configure and build: only the d3d12 driver, X11 (GLX through glvnd) and EGL/GBM, no LLVM, no Vulkan
cd "$B/src/mesa-$VER"
if [ ! -f build/build.ninja ]; then
  $MESON setup build --prefix "$PREFIX" --libdir lib --buildtype release \
    -Dgallium-drivers=d3d12 -Dvulkan-drivers= -Dllvm=disabled -Dplatforms=x11 \
    -Dglx=dri -Dglvnd=enabled -Degl=enabled -Dgbm=enabled -Dgles1=disabled -Dgles2=enabled \
    -Dgallium-va=disabled -Dgallium-rusticl=false -Dvalgrind=disabled \
    -Dlibunwind=disabled -Dlmsensors=disabled -Dzstd=enabled -Dshared-glapi=enabled -Dbuild-tests=false
fi
ninja -C build
ninja -C build install > /dev/null


echo "Mesa $VER installed in $PREFIX"
ls "$PREFIX/lib" | grep -E "libGLX_mesa|libEGL_mesa|libgallium|libgbm" || true
