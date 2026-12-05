#!/usr/bin/env bash
# Build gem5 (X86, gem5.opt) at the pinned commit with the assignment's patch.
#
#   env/build_gem5.sh [TOOLS_DIR]         default TOOLS_DIR: <repo>/tools
#
# Needs gem5's build dependencies (scons, m4, zlib, protobuf, ...; see env/Containerfile, stage gem5).
# About 6 GB of disk; 30-60 min with JOBS=16.
set -euo pipefail

REPO=$(cd "$(dirname "$0")/.." && pwd)
TOOLS=${1:-$REPO/tools}
mkdir -p "$TOOLS"
TOOLS=$(cd "$TOOLS" && pwd)
# shellcheck source=versions.env
source "$REPO/env/versions.env"
JOBS=${JOBS:-$(n=$(( $(nproc) / 4 )); [ "$n" -lt 1 ] && n=1; [ "$n" -gt 16 ] && n=16; echo $n)}

if [ ! -x "$TOOLS/gem5/build/X86/gem5.opt" ]; then
    if [ ! -d "$TOOLS/gem5/.git" ]; then
        git init -q "$TOOLS/gem5"
        git -C "$TOOLS/gem5" remote add origin "$GEM5_REPO"
    fi
    git -C "$TOOLS/gem5" fetch -q --depth 1 origin "$GEM5_COMMIT"
    git -C "$TOOLS/gem5" checkout -q --force "$GEM5_COMMIT"
    git -C "$TOOLS/gem5" apply "$REPO/env/patches/gem5-l2-hit-latency.patch"
    (cd "$TOOLS/gem5" && scons build/X86/gem5.opt -j"$JOBS" --ignore-style)
fi
echo "gem5 ready: $TOOLS/gem5/build/X86/gem5.opt"
