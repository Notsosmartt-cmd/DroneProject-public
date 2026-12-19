#!/bin/bash
# The fast simulator with one version of the node (wiki problem S36):  build.sh NODE_DIR OUT [JOBS]
# NODE_DIR: the repo's node/ folder as it is now, or that of any commit (git archive COMMIT node | tar x -C somewhere)
set -e
node=$(realpath "$1"); out=$(realpath -m "$2"); jobs=${3:-4}; here=$(dirname "$(realpath "$0")")
mkdir -p "$out/o"
flags="-O2 -std=c++17 -I$here/stand_in -I$here -I$node/src $(pkg-config --cflags opencv4) -DHAVE_VISION -DHAVE_NCNN -DHAVE_GZ"
grep -q use_server "$node/src/vision/detector.hpp" && flags="$flags -DHAS_SERVER"
grep -q "class ShoulderFinder" "$node/src/vision/detector.hpp" || flags="$flags -DNO_SHOULDERS"
# what CMake builds into shirt_node, less the three files the stand-ins replace
src=$(find "$node/src" -name '*.cpp' | grep -vE '/(px4_link|detector|gz_frame_source|frame_sender|vision_replay|crop_check)\.cpp$' | xargs grep -L '^int main' ; echo "$node/src/main.cpp")
job() { g++ $flags -include "$here/prelude.hpp" -c "$1" -o "$2/o/$(basename "$1").o"; }
export -f job; export flags here
printf '%s\n' $src "$here/stand_ins.cpp" | xargs -P "$jobs" -I{} bash -c 'job {} '"$out"
g++ -O2 -std=c++17 -I"$here" $(pkg-config --cflags opencv4) -c "$here/clock.cpp" -o "$out/o/clock.cpp.o"
g++ -O3 -std=c++17 -I"$here" $(pkg-config --cflags opencv4) -c "$here/world.cpp" -o "$out/o/world.cpp.o"
g++ -o "$out/fast_node" $(for f in $src stand_ins.cpp clock.cpp world.cpp; do echo "$out/o/$(basename "$f").o"; done) -lopencv_core -lopencv_imgproc -lopencv_video -lopencv_videoio -lopencv_imgcodecs -lpthread
echo "built $out/fast_node"
