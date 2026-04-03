#!/usr/bin/env bash
# Back-compat wrapper — same as ./scripts/docker_up.sh
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
exec "${SCRIPT_DIR}/docker_up.sh" "$@"
