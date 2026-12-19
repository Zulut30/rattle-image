#!/usr/bin/env bash
# Development executables have no proof verdict. Keep this path separate from CI release builds.
set -euo pipefail
cd "$(dirname "$0")/.."
root=${RATTLE_ROOT:-../rattle/rattle}
d=$root/library
z=$root/examples/zlib
crates=(
 "core=$d/core/src/lib.rt" "os=$d/os/src/lib.rt,core" "access=$d/access/src/lib.rt,core,os"
 "heap=$d/heap/src/lib.rt,core,access,os" "global=$d/global/src/lib.rt,core"
 "alloc=$d/alloc/src/lib.rt,core,global" "std=$d/std/src/lib.rt,core,access,alloc,global,heap,os"
 "kernels=kernels/src/lib.rt,core" "raster=src/lib.rt,core,std,kernels"
)
target=${1:-rimg}
if [[ "$target" != example && "$target" != rimg ]]; then
 echo "usage: scripts/dev.sh [rimg|example]" >&2
 exit 2
fi
if [[ "$target" == example ]]; then
 crates+=("example=examples/src/main.rt,core,std,raster")
else
 crates+=(
 "format=$z/format/src/lib.rt,core,std" "lemmas=$z/lemmas/src/lib.rt,core,std,format"
 "bytes=$z/bytes/src/lib.rt,core,std,format,lemmas" "common=$z/common/src/lib.rt,core,std,bytes,format,lemmas"
 "blocks=$z/blocks/src/lib.rt,core,std,bytes,common,format,lemmas"
 "deflate=$z/deflate/src/lib.rt,core,std,blocks,bytes,common,lemmas"
 "inflate=$z/inflate/src/lib.rt,core,std,bytes,common,format,lemmas"
 "codec=$z/variants/faster/src/lib.rt,core,std,common,deflate,inflate"
 "checksum=$root/third_party/adler2/checksum/src/lib.rt,core,std,format,lemmas"
 "zip=$z/zip/src/lib.rt,core,std,codec,bytes,common,format,lemmas,checksum"
 "codecs=codecs/src/lib.rt,core,std,raster,zip" "rimg=cli/src/main.rt,core,std,raster,codecs"
 )
fi
mkdir -p dist
"$root/build/rattle" build --unproved -O3 --crate-name "$target" --output "dist/$target" \
 --library-crates core,os,access,heap,global,alloc,std "${crates[@]}"
