---
name: rattle-upscale
description: Enlarge original artwork, photos or pixel sprites with the local Rattle Image CLI. Use for faithful 2K or 4K resizing, preserving composition and checking a round trip. Includes requests like “апскейл без перерисовки” or “увеличь арт до 2К”. Also supports separate Real-ESRGAN versions for stronger visual enhancement. For shaped crops or sheet slicing use rattle-art-cuts.
---

# Artwork resizing and optional super-resolution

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
3. For a request to improve visible detail, keep the faithful output and produce a separate enhanced copy. Try `--long-edge 2048 --clarity 75` for local contrast. When the user requests neural enhancement or accepts inferred details, follow the neural workflow below. Skip neural processing for exact or no-AI requests.
4. Verify the actual output with `python3 "$art" "$out"`. Inspect key areas at native resolution. To check source-sample retention for a plain Lanczos-3 3× RGB image, set the long edge to exactly three times its original length. Run `--nearest ORIGINAL_WIDTHxORIGINAL_HEIGHT` on a separate copy of that output and compare decoded pixels with the input. Report the result only after testing. This comparison says nothing about the new intermediate samples. Fully transparent hidden RGB may change. A fractional zoom generally cannot round-trip exactly.
5. Deliver the usable PNG and state any cropping, color or detail changes. Interpolation adds samples and cannot recover missing information. The encoder omits metadata and color profiles. Keep the source intact.

## Neural workflow

Use the main-branch CLI with `--sr4x`. Check for RGB input (three channels), at most 1,048,576 pixels and at most 4096 pixels per side. The 4× intermediate must fit the normal image limits. Keep transparent sources intact. Explain any input limitation before suggesting alternative processing.

Set `enhanced` to an unused PNG path. Use `general` for cleaner outlines, `weak` to preserve more texture or `anime` for flat illustration. The preparation command verifies cached weights and downloads the named model only if missing. The input image stays local. For offline use with no cached weights, see the local `docs/SKILLS.md` guide.

```sh
model=general
python3 "$root/scripts/prepare-sr.py" --model "$model"
python3 "$art" "$input" "$enhanced" --sr4x "$root/.cache/sr-$model.bin" --long-edge 2048
python3 "$art" "$enhanced"
```

Adapt the last resize to the requested dimensions. Omit it for native 4×. Always compare at the same scale. Apply identical `--crop X,Y,W,H` commands to the Lanczos and neural results, using separate destinations. For the gallery panda at 2048 × 1365, the eye and compass boxes are `512,310,512,448` and `400,752,512,448`. Pick relevant regions for other inputs. Show the matched PNGs and disclose any changed or inferred details.
