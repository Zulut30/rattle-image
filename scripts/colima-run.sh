#!/usr/bin/env bash
# Bridge to a prepared Colima profile with a shared checkout.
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
    # Prefer the faster translator for the convolution-heavy SR operation.
    for option in "$@"; do
        if [[ ( "$option" == --sr4x || "$option" == analyze || "$option" == net-test || "$option" == --optimize || "$option" == web ) && -x /mnt/lima-rosetta/rosetta ]]; then
            exec /mnt/lima-rosetta/rosetta dist/rimg "$@"
        fi
    done
    if [[ -x "$HOME/q" ]]; then exec "$HOME/q" dist/rimg "$@"; fi
    exec qemu-x86_64-static dist/rimg "$@"
' rimg "$vm_dir" "$@"
