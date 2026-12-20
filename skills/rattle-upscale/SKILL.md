---
name: rattle-upscale
description: Enlarge original artwork, photos or pixel sprites with the local Rattle Image CLI. Use for faithful 2K or 4K resizing, preserving composition and checking a round trip. Includes requests like “апскейл без перерисовки” or “увеличь арт до 2К”. For shaped crops or sheet slicing use rattle-art-cuts.
---

# Faithful artwork resizing

Resolve this skill's real directory through its install symlink. The project root is two directories above it. Set the helper path once in the shell, or substitute the skill's supplied path when the installation differs.

```sh
skill="$HOME/.agents/skills/rattle-upscale"
if [ ! -f "$skill/SKILL.md" ]; then skill="${CODEX_HOME:-$HOME/.codex}/skills/rattle-upscale"; fi
root="$(cd -P "$skill" && cd ../.. && pwd -P)"
art="$root/scripts/art.py"
python3 "$art" "$input"
```

The helper reports dimensions and channels with only an input argument. It stages regular PNG, PGM, PPM or QOI files in a temporary project folder. It uses the existing Linux binary or the prepared macOS Colima profile. If needed, see `docs/BUILD.md` at the root. Set RIMG to a working command if one is already available elsewhere. Use an independent destination ending in .png. Existing outputs are protected.

1. Inspect the source and the requested framing. For a whole image, preserve aspect ratio. If the user says only “2K”, use 2048 on the long edge and state the resulting dimensions. Respect an explicit resolution or a different convention in their context. Check the 16,777,216 pixel total and 16,384 pixel per-side limits. Report an already large source before shrinking when enlargement was requested.
2. For illustrations or photos use Lanczos-3 with `python3 "$art" "$input" "$out" --long-edge 2048`. For pixel art with a requested integer zoom use `--upscale-pixel 3` (2, 3 or 4). Use `--lanczos WxH` only for exact dimensions where stretching is intended or the aspect ratio already matches. Preserve faces, lettering, colors and the entire frame. Keep sharpening off in the faithful result. If desired, render a separate version with `--detail 20 --long-edge 2048` and inspect fine lines for halos.
3. Verify the actual output with `python3 "$art" "$out"`. Inspect key areas at native resolution. To check source-sample retention for a 3× RGB image, set the long edge to exactly three times its original length. Run `--nearest ORIGINAL_WIDTHxORIGINAL_HEIGHT` on a separate copy of that output and compare decoded pixels with the input. Report the result only after testing. This comparison says nothing about the new intermediate samples. Fully transparent hidden RGB may change. A fractional zoom generally cannot round-trip exactly.
4. Deliver the usable PNG and state any cropping, color or detail changes. Interpolation adds samples and cannot recover missing information. The encoder omits metadata and color profiles. Keep the source intact.
