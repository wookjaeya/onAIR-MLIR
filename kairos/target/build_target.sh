#!/bin/bash
# Kairos K1: fetch and build the pinned analysis target (nasa/cFS bundle, native_std config).
# The target lives OUTSIDE the repository (default: ~/kairos-bench/cFS); only the pin
# (target_pin.json) and the recipe are tracked.  Re-running on an existing checkout verifies
# the pin and refuses to continue on any mismatch (no silent drift of the analysed code).
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
BENCH="${KAIROS_BENCH:-$HOME/kairos-bench}"
PIN="$HERE/target_pin.json"
WANT=$(python3 -c "import json,sys;print(json.load(open('$PIN'))['bundle']['commit'])")
mkdir -p "$BENCH"
if [ ! -d "$BENCH/cFS/.git" ]; then
  git clone --quiet https://github.com/nasa/cFS.git "$BENCH/cFS"
fi
cd "$BENCH/cFS"
git fetch --quiet origin || true
git checkout --quiet "$WANT"
git submodule update --init --recursive --quiet
python3 "$HERE/verify_pin.py" "$PIN" "$BENCH/cFS"
make native_std.prep    > "$BENCH/prep.log" 2>&1
make native_std.install -j"$(nproc)" > "$BENCH/install.log" 2>&1
python3 "$HERE/verify_pin.py" "$PIN" "$BENCH/cFS" --built
echo "target ready: $BENCH/cFS (build-native_std)"
