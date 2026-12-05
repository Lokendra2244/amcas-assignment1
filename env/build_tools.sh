#!/usr/bin/env bash
# Build ngspice, CACTI, NVSim, Ramulator 2.1 and the GAPBS kernels at the pinned versions.
#
#   env/build_tools.sh [TOOLS_DIR]        default TOOLS_DIR: <repo>/tools
#
# Needs: a C/C++ compiler with C++20 (GCC >= 11), make, cmake >= 3.14, git, curl, bison, flex,
# Python >= 3.10 with pyyaml (Ramulator's code generator). Every step is skipped if its output exists.
# JOBS=<n> sets the build parallelism (default: a quarter of the cores, at most 16).
set -euo pipefail

REPO=$(cd "$(dirname "$0")/.." && pwd)
TOOLS=${1:-$REPO/tools}
mkdir -p "$TOOLS"
TOOLS=$(cd "$TOOLS" && pwd)
# shellcheck source=versions.env
source "$REPO/env/versions.env"
PYTHON=${PYTHON:-python3}
JOBS=${JOBS:-$(n=$(( $(nproc) / 4 )); [ "$n" -lt 1 ] && n=1; [ "$n" -gt 16 ] && n=16; echo $n)}

checkout() {  # checkout <repo-url> <commit> <dir>
    local url=$1 commit=$2 dir=$3
    if [ ! -d "$dir/.git" ]; then
        git init -q "$dir"
        git -C "$dir" remote add origin "$url"
    fi
    git -C "$dir" fetch -q --depth 1 origin "$commit"
    git -C "$dir" checkout -q --force "$commit"
}

# ---- ngspice -----------------------------------------------------------------------------------
if [ ! -x "$TOOLS/ngspice/bin/ngspice" ]; then
    echo "== ngspice $NGSPICE_VERSION"
    src=$TOOLS/src/ngspice-$NGSPICE_VERSION
    mkdir -p "$TOOLS/src"
    curl -fsSL -o "$TOOLS/src/ngspice.tar.gz" "$NGSPICE_URL"
    echo "$NGSPICE_SHA256  $TOOLS/src/ngspice.tar.gz" | sha256sum -c -
    tar -xzf "$TOOLS/src/ngspice.tar.gz" -C "$TOOLS/src"
    (cd "$src" && ./configure -q --prefix="$TOOLS/ngspice" --with-x=no --with-readline=no --disable-debug \
        && make -s -j"$JOBS" && make -s install)
fi

# ---- CACTI 7 -----------------------------------------------------------------------------------
if [ ! -x "$TOOLS/cacti/cacti" ]; then
    echo "== CACTI $CACTI_COMMIT"
    checkout "$CACTI_REPO" "$CACTI_COMMIT" "$TOOLS/cacti"
    make -s -C "$TOOLS/cacti" -j"$JOBS"
fi

# ---- NVSim -------------------------------------------------------------------------------------
if [ ! -x "$TOOLS/NVSim/nvsim" ]; then
    echo "== NVSim $NVSIM_COMMIT"
    checkout "$NVSIM_REPO" "$NVSIM_COMMIT" "$TOOLS/NVSim"
    git -C "$TOOLS/NVSim" apply "$REPO/env/patches/nvsim-makefile.patch"
    make -s -C "$TOOLS/NVSim" -j"$JOBS"
fi

# ---- Ramulator 2.1 (+ FCFS scheduler) ----------------------------------------------------------
if ! ls "$TOOLS"/ramulator2/python/ramulator/_ramulator*.so >/dev/null 2>&1; then
    echo "== Ramulator $RAMULATOR_COMMIT"
    checkout "$RAMULATOR_REPO" "$RAMULATOR_COMMIT" "$TOOLS/ramulator2"
    git -C "$TOOLS/ramulator2" apply "$REPO/env/patches/ramulator2-fcfs-scheduler.patch"
    cmake -S "$TOOLS/ramulator2" -B "$TOOLS/ramulator2/build" -DCMAKE_BUILD_TYPE=Release \
        -DPython_EXECUTABLE="$(command -v "$PYTHON")"
    cmake --build "$TOOLS/ramulator2/build" --parallel "$JOBS"
fi

# ---- GAPBS bfs / sssp (serial, static: what gem5 SE mode runs) --------------------------------
if [ ! -x "$TOOLS/gapbs/sssp" ]; then
    echo "== GAPBS $GAPBS_COMMIT"
    checkout "$GAPBS_REPO" "$GAPBS_COMMIT" "$TOOLS/gapbs"
    make -s -C "$TOOLS/gapbs" SERIAL=1 CXX_FLAGS="-std=c++11 -O3 -Wall -static" bfs sssp
fi

cat <<EOF
Tools ready in $TOOLS
  ngspice    $TOOLS/ngspice/bin/ngspice
  cacti      $TOOLS/cacti/cacti
  nvsim      $TOOLS/NVSim/nvsim
  ramulator  PYTHONPATH=$TOOLS/ramulator2/python
  gapbs      $TOOLS/gapbs/{bfs,sssp}
EOF
