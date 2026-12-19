#!/usr/bin/env bash
# Bridge to a prepared Colima profile with a shared checkout and QEMU user mode.
set -euo pipefail
root=$(cd "$(dirname "$0")/.." && pwd)
# Lima normalizes trailing spaces in individual mount names.
vm_dir=${RIMG_VM_DIR:-${root%/rattle-image}}
vm_dir="${vm_dir% }/rattle-image"
cd /
exec colima ssh -p "${RIMG_PROFILE:-rimg}" -- bash -c '
    set -eu
    cd "$1"
    shift
    if [[ -x "$HOME/q" ]]; then exec "$HOME/q" dist/rimg "$@"; fi
    exec qemu-x86_64-static dist/rimg "$@"
' rimg "$vm_dir" "$@"
