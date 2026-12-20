---
name: rattle-art-cuts
description: Cut existing art into round avatars, shaped PNGs, banners, cards, custom masks or a grid of tiles using Rattle Image. Use for “нарежь арт”, “вырежи по форме”, multiple crops from one illustration or splitting a sprite sheet. Geometric cropping does not identify a character silhouette on a complex background.
---

# Artwork cuts and transparent frames

Resolve this skill's real path through its install symlink. The project root is two directories above it. Substitute the supplied skill path for another installation.

```sh
skill="$HOME/.agents/skills/rattle-art-cuts"
if [ ! -f "$skill/SKILL.md" ]; then skill="${CODEX_HOME:-$HOME/.codex}/skills/rattle-art-cuts"; fi
root="$(cd -P "$skill" && cd ../.. && pwd -P)"
art="$root/scripts/art.py"
python3 "$art" "$input"
```

The helper stages local PNG, PPM, PGM or QOI files for the Rattle CLI. It accepts an absolute input path, including a temporary attachment. A prepared macOS Colima profile or Linux rimg build is needed. See `docs/BUILD.md` in the root. A working RIMG command can override the runtime.

Inspect the art before choosing coordinates. Respect the requested size, number of outputs, shape and subject. Use a fresh destination. Keep the original unmodified. Apply geometry before the final mask so edges remain antialiased. Output PNG preserves alpha.

- **Exact region.** Use `--crop X,Y,W,H` in current image pixels measured from the upper left. For a detailed headshot, select a smaller square including the hair and some breathing room, then use `--long-edge 1024 --shape circle`.
- **Full-bleed frame.** Use `--cover 1080x1350@47,34` to fill without stretching. The optional percentages locate the subject in the source, relative to the most recent crop. The crop window centers there when possible and stops at the edges. Check the top of the head, text and hands. Cover removes part of the source when aspect ratios differ.
- **Shapes.** Choose `circle` for an inscribed disk, `ellipse` for a full oval, `rounded:48` for a 48 px corner radius, `diamond` or `hexagon` for a flat-top hexagon. Use a square canvas for a circular avatar. Shape coverage multiplies existing opacity.
- **Custom silhouette.** Use `--mask template.png` with the exact final canvas dimensions. RGBA uses alpha. Gray and RGB use luminance, with white visible and black transparent. An opaque RGBA stencil needs conversion to gray with `--channels 1` before use. For complex subject extraction, use an actual subject mask. A flat background can use `--cutout 10 --trim 0` before framing.
- **Grid.** Run `python3 "$art" "$input" "$folder" --grid 3x2` for three columns and two rows. Shared integer boundaries include all remaining pixels. For sheets with gutters or uneven cells, specify individual rectangles in a plan.

For one output, pass the operation arguments after the PNG destination. For several variants, write a JSON object with unique simple PNG filenames and arrays of argument strings. Each job starts with the original. Template paths are relative to the plan file. Adapt these example sizes and focal points to the actual artwork.

```json
{
  "avatar.png": ["--cover", "1024x1024@48,34", "--shape", "circle"],
  "card.png": ["--cover", "1080x1350@48,40", "--shape", "rounded:68"],
  "banner.png": ["--cover", "1920x1080@50,35"]
}
```

```sh
python3 "$art" "$input" "$folder" --plan "$plan"
```

The helper stops on errors and protects existing files. Check output dimensions and transparency, then visually review the framing. Return individual links or a ZIP with the PNGs and reusable plan. For the same operations on a folder of inputs, use `rimg batch` from `docs/CLI.md`.
