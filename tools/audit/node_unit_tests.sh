#!/usr/bin/env bash
# Audit check (2026-12-08): build the node's unit tests from the current source into a scratch folder and run them.
#
#   bash tools/audit/node_unit_tests.sh        (in WSL)
#
# Builds only the node_tests target (no MAVSDK, OpenCV or NCNN needed) in /tmp/audit_node_build, so the working
# builds in ~/build are left alone. Prints the last test lines and the totals; exit status is the tests' own.
set -u
REPO=$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)
B=/tmp/audit_node_build
rm -rf "$B"
if ! cmake -S "$REPO/node" -B "$B" -DCMAKE_PREFIX_PATH="$HOME/opt/mavsdk/usr" >/tmp/audit_cmake.log 2>&1; then
  tail -20 /tmp/audit_cmake.log
  exit 1
fi
cmake --build "$B" --target node_tests -j8 2>&1 | grep -E "warning|error|Built target" | head -40
"$B/node_tests" >/tmp/audit_node_tests.log 2>&1
status=$?
tail -25 /tmp/audit_node_tests.log
echo "exit=$status"
exit $status
