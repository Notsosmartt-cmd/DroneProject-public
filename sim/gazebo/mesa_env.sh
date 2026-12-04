# Sourced by run_sim.sh and reopen_window.sh: which Mesa the Gazebo processes use when they draw on a graphics card.
#
# Ubuntu 24.04's Mesa 25.2.8 leaks memory in its d3d12 driver (Mesa issue 16690, fixed in 26.2.7), so in order:
#   1. a local Mesa build in ~/opt/mesa-* with the d3d12 driver (build_mesa.sh), newest first;
#   2. the one-byte patched copy of Ubuntu's library in ~/mesa-cmdsig-fix (patch_mesa_cmdsig.sh);
#   3. Ubuntu's Mesa (leaks).
# Sets MESA_LABEL and MESA_GPU_ENV (a list of VAR=value words for `env`). Software drawing (llvmpipe) always uses
# Ubuntu's Mesa: the local build has only the d3d12 driver.
MESA_GPU_ENV=()
MESA_LABEL="Ubuntu's Mesa (leaks on a card)"
for _m in $(ls -d "$HOME"/opt/mesa-* 2>/dev/null | sort -V -r); do
  if [ -f "$_m/lib/dri/d3d12_dri.so" ] && [ -f "$_m/lib/libGLX_mesa.so.0" ]; then
    MESA_GPU_ENV=("LD_LIBRARY_PATH=$_m/lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
                  "LIBGL_DRIVERS_PATH=$_m/lib/dri"
                  "__GLX_VENDOR_LIBRARY_NAME=mesa"
                  "__EGL_VENDOR_LIBRARY_FILENAMES=$_m/share/glvnd/egl_vendor.d/50_mesa.json")
    MESA_LABEL="Mesa $(basename "$_m" | sed 's/^mesa-//') from $_m"
    break
  fi
done
if [ ${#MESA_GPU_ENV[@]} -eq 0 ] && ls "$HOME"/mesa-cmdsig-fix/libgallium-*.so > /dev/null 2>&1; then
  MESA_GPU_ENV=("LD_LIBRARY_PATH=$HOME/mesa-cmdsig-fix${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}")
  MESA_LABEL="Ubuntu's Mesa with the command-signature patch ($HOME/mesa-cmdsig-fix)"
fi
unset _m
