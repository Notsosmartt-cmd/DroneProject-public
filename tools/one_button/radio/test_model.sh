#!/usr/bin/env bash
# Run the take-off model on the Pocket's own firmware code (EdgeTX 1fdb58ba, checked out in ~/edgetx). In WSL:
#   TAKEOFF_EARLY=1 bash tools/one_button/radio/test_model.sh .../takeoff_model_early.yml       the second file, Follow during the climb
#   bash tools/one_button/radio/test_model.sh [another model file, to see that the cases catch a wrong one]
set -eu
R=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd); S=$HOME/edgetx; B=$S/build-pocket
[ "$(git -C "$S" rev-parse --short=8 HEAD)" = 1fdb58ba ] || { echo "~/edgetx is not at 1fdb58ba"; exit 1; }
sed 's/\r$//' "$R/takeoff_test.cpp" | cmp -s - "$S/radio/src/tests/takeoff_model.cpp" || sed 's/\r$//' "$R/takeoff_test.cpp" > "$S/radio/src/tests/takeoff_model.cpp"
# only the radio's part is built: the Companion program's folder is left out (its own packages are not here)
sed -i 's|^  add_subdirectory(${COMPANION_SRC_DIRECTORY})|  #&|' "$S/cmake/NativeTargets.cmake"
# the firmware's picture tools want lz4, pillow and jinja2: in an environment of their own
[ -x "$S/venv/bin/python3" ] || { python3 -m venv "$S/venv" && "$S/venv/bin/pip" -q install lz4 pillow jinja2; }
[ -f "$B/build.ninja" ] || cmake -S "$S" -B "$B" -G Ninja -DPYTHON_EXECUTABLE="$S/venv/bin/python3" -DPCB=X7 -DPCBREV=POCKET -DDEFAULT_MODE=2 -DEdgeTX_SUPERBUILD=OFF -DNATIVE_BUILD=ON -DCMAKE_POLICY_VERSION_MINIMUM=3.5 > "$B.cmake.log" 2>&1 || { tail -30 "$B.cmake.log"; exit 1; }
nice ninja -C "$B" -j4 gtests-radio > "$B.build.log" 2>&1 || { grep -m12 -A4 "error" "$B.build.log"; tail -5 "$B.build.log"; exit 1; }
export ASAN_OPTIONS=detect_leaks=0 QT_QPA_PLATFORM=offscreen TAKEOFF_MODEL=${1:-$R/takeoff_model.yml}
[ -n "${1:-}" ] || export TAKEOFF_CSV=$R/good_press.csv TAKEOFF_FLIGHT_CSV=$R/flight.csv TAKEOFF_LAND_CSV=$R/land.csv
"$(find "$B" -name gtests-radio -type f | head -1)" --gtest_filter='TakeoffModel.*' 2>&1 | grep -avE "^(TRACE|\[ RUN)|not found|WIZARD" | tail -120
