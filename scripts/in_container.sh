#!/usr/bin/env bash
# Run a command inside the tool image with this repository mounted at /work.
#   scripts/in_container.sh [IMAGE] COMMAND...        e.g. scripts/in_container.sh amcas-a1 make all
set -euo pipefail
REPO=$(cd "$(dirname "$0")/.." && pwd)
IMAGE=${1:-amcas-a1}
shift || true
ENGINE=${ENGINE:-$(command -v podman || command -v docker)}
user=()
# Docker runs as root inside the container; keep result files owned by you. (Rootless podman already maps root to you.)
case "$(basename "$ENGINE")" in docker) user=(--user "$(id -u):$(id -g)") ;; esac
exec "$ENGINE" run --rm "${user[@]}" -v "$REPO:/work:Z" -w /work "$IMAGE" "${@:-make all}"
