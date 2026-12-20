# rimg command reference

Run `rimg INPUT OUTPUT [operations...]` with regular files and UTF-8 paths. Use distinct files, including hard links and symlinks. Extensions are lowercase. Operations consume the preceding result in argument order. The CLI validates and encodes before opening the destination. Single-file mode replaces existing output and a failed write can leave a partial file.

```sh
rimg info assets/gallery/summit.png
rimg assets/gallery/summit.png small.png --resize 480x270 --grayscale --contrast 120
rimg assets/gallery/harbor.png tiles.png --pixelate 12 --effect gameboy
rimg small.png edges.pgm --blur 2 --sobel
rimg assets/gallery/summit.png shuffled.png --scramble
rimg shuffled.png restored.png --restore
rimg verify assets/gallery/summit.png restored.png
rimg restored.png packed.rgba
rimg packed.rgba back.png --raw 640x360x4
rimg --version
rimg --help
```

| Argument | Behavior |
|---|---|
| `--raw WxHxC` | Required immediately after input/output paths for .raw, .rgb and .rgba inputs. For info it follows the single path. For verify both raw inputs must share this layout. |
| `--resize WxH`, `--nearest WxH` | Exact bilinear or nearest size. |
| `--fit WxH`, `--thumbnail WxH` | Preserve aspect ratio inside a box. Only fit enlarges. |
| `--crop X,Y,W,H`, `--pad N` | Strict top-left crop or equal border on all sides. Padding is black, transparent for RGBA. |
| `--long-edge N` | Preserve the frame and aspect ratio with Lanczos-3. Round the short edge to the nearest pixel, minimum one. |
| `--lanczos WxH` | Exact dimensions with Lanczos-3. Can change aspect ratio. |
| `--cover WxH@X,Y` | Fill by cropping around focus coordinates in percent (0…100 each). Omit @X,Y for the center. |
| `--shape NAME` | Apply a geometric mask to the current canvas and convert to RGBA. |
| `--mask FILE` | Use the alpha of a matching RGBA image or the luminance of a gray/RGB image. |
| `--shave N`, `--shave L,T,R,B` | Remove equal or individual margins in pixels. At least one pixel must remain. |
| `--trim T` | Remove solid or transparent margins. Tolerance 0…255. A blank image keeps its original size. |
| `--cutout T` | Clear the border-connected background to transparency in RGBA. Tolerance 0…255. Save as PNG or QOI to retain alpha. |
| `--sr4x FILE` | Predict a 4× RGB image using [prepared Real-ESRGAN weights](#optional-neural-upscaling). |
| `--clarity P` | Enhance edge contrast at the current resolution. Accepts 0…100. Zero is an exact no-op. |
| `--detail P` | Radius-one unsharp mask at 0…200 percent. Zero preserves every byte. |
| `--upscale N` | Bicubic zoom by 2, 3 or 4, also written 2x, 3x or 4x. Handles alpha. |
| `--upscale-pixel N` | Repeat pixels exactly by the same factors for sprites and pixel art. |
| `--rotate 90\|180\|270`, `--flip h\|v` | Clockwise turns, left-right or top-bottom reflection. |
| `--channels 1\|3\|4` | Change storage. RGB drops alpha without blending. |
| `--grayscale`, `--invert`, `--sepia` | Change color while retaining alpha. Grayscale keeps RGB storage, use --channels 1 for packed gray. |
| `--brightness N`, `--threshold N` | Signed offset −255…255, cutoff 0…255. |
| `--contrast N`, `--saturation N`, `--opacity N` | Percentages 0…400, 0…400 and 0…100. |
| `--posterize N` | 2…256 levels. |
| `--pixelate N`, `--blur N`, `--shift N` | Block side 1…16384, box radius 1…256, RGB separation offset 0…16384. |
| `--sobel`, `--sharpen` | Edge map or five-point sharpening. |
| `--effect ascii\|dither\|gameboy\|duotone` | Bitmap glyphs, ordered dots, four greens or purple to orange. |
| `--scramble`, `--restore` | One permutation or its inverse. Use identical dimensions, channels and lossless storage. |
| `--timings` | Print ns followed by read, decode, operations, encode and write times. |

Exit 0 means success. Exit 1 means unequal pixels of matching layout. Exit 2 covers incompatible layouts, input, arguments and I/O errors. An OS failure or runtime abort can terminate the process separately. Verification counts pixels differing in any channel, including RGB under zero alpha. It does not compare metadata.

## Artwork and masks

Use `--long-edge 2048` for a whole image, including a portrait. Lanczos-3 estimates samples from the input. It preserves the framing and cannot recover lost details. For an RGB image at exactly 3×, pixel centers align with the original every third sample. A fractional ratio will generally change some values if scaled back.

Apply `--clarity` after enlargement to emphasize existing contours. Start at 40 for grainy sources or try 75 for a crisper illustration. Inspect small highlights and textures at actual size. Higher settings can emphasize compression artifacts. Omit the filter when you need exact sample retention at 3×.

```sh
rimg art.png large.png --long-edge 2048
rimg art.png sharp.png --long-edge 2048 --clarity 75
rimg art.png round.png --cover 1024x1024@50,35 --shape circle
rimg art.png oval.png --cover 820x1024 --shape ellipse
rimg art.png card.png --cover 1080x1350 --shape rounded:68
rimg art.png badge.png --cover 1200x1040 --shape hexagon
rimg art.png gem.png --cover 768x768 --shape diamond
rimg art.png custom.png --cover 1024x1024 --mask silhouette.png
```

Focus is measured on the current image from the top left. The crop slides inside the source near its edges. Apply `--crop X,Y,W,H` first to isolate a smaller detail. Circle uses the short diameter, ellipse fills the frame and a rounded rectangle takes a pixel radius at most half the short side. Geometric masks use 8 × 8 subpixel coverage along boundaries. A custom mask must match the current dimensions. White or opaque keeps the source and black or transparent clears it. RGBA masks always use alpha, even if the alpha is entirely opaque. Use `--channels 1` on a separate template copy for luminance. Masks multiply existing opacity. Choose PNG or QOI for transparency.

### Optional neural upscaling

Use this experimental mode for artwork where you accept predicted detail. It can change lettering, teeth, faces, brushwork and grain. Keep a separate Lanczos-3 version for comparison. For pixel art, exact sampling or transparency, use the existing resize modes.

1. Prepare one of the [Real-ESRGAN v3 checkpoints](https://github.com/xinntao/Real-ESRGAN/blob/master/inference_realesrgan.py) with Python 3.10 or later. This downloads model data only. The helper checks a pinned SHA-256, reads string tokens and copies the tensor bytes into a local file. It never executes the archive's pickle. To work offline, append the path to the matching upstream `.pth` file.
2. Run `--sr4x` before the final resize or cut. The CLI works offline. All convolution, activation, pixel shuffle and resizing code runs in Rattle. No GPU or PyTorch installation is required.

```sh
python3 scripts/prepare-sr.py --model general
rimg art.png enhanced.png --sr4x .cache/sr-general.bin --long-edge 2048
rimg batch input exports --format png --sr4x .cache/sr-general.bin --long-edge 2048
```

| Model | Prepared file | Suggested use |
|---|---|---|
| `general` | `.cache/sr-general.bin` | Strong noise removal and distinct contours |
| `weak` | `.cache/sr-weak.bin` | Weaker noise removal for grain and brushwork |
| `anime` | `.cache/sr-anime.bin` | Smaller network for animation and flat colors |

Use trusted weights prepared by the script. The CLI checks the file layout and parameter range. The preparation step checks provenance against pinned file hashes. No checkpoints are bundled. The script accepts a single model per invocation.

The input must be RGB with at most 1,048,576 pixels and 4096 pixels per side. The 4× intermediate must fit the normal image limits even when you request a smaller final size. A 720 × 558 source becomes 2880 × 2232, then 2048 × 1587 with the command above. Allow several hundred MiB of memory and additional CPU time, especially under emulation.

### Multiple crops from a single file

The optional helper accepts external input paths, stages temporary files and calls the built Rattle CLI for all pixel work. It supports the same inputs as folder jobs. Use an unused output location. It stops on errors and preserves earlier results.

```sh
python3 scripts/art.py art.png
python3 scripts/art.py art.png whole.png --long-edge 2048
python3 scripts/art.py sheet.png tiles --grid 3x2
python3 scripts/art.py art.png exports --plan recipes.json
```

Grid dimensions are columns then rows. Shared integer boundaries retain edge pixels. A plan maps simple PNG filenames to argument lists. Each job starts from the original input. Mask paths are relative to the plan file.

```json
{
  "circle.png": ["--cover","1024x1024@50,35","--shape","circle"],
  "detail.png": ["--crop","40,20,96,96","--upscale-pixel","3"]
}
```

## Batch processing

The folder command and cleanup filters require 0.2.0-dev. Place the optional format directly after the two directories. The remaining operations use the same order as a single-file command.

```sh
# Remove a flat backdrop, crop to the subject, add breathing room and enlarge.
rimg batch input products --format png --cutout 12 --trim 0 --pad 6 --upscale 3 --detail 40

# Remove 8 pixels left and right, 12 top and bottom. Fit without enlargement.
rimg batch scans clean --shave 8,12,8,12 --thumbnail 1200x1200

# Extract a rectangular detail at (40, 20) and enlarge it with crisp pixels.
rimg batch sprites enlarged --format png --crop 40,20,48,48 --upscale-pixel 4

# Extract a monochrome outline. Blur suppresses some noise first.
rimg batch drawings contours --format pgm --blur 1 --sobel --threshold 120
```

- Use distinct input and output directories. The output directory is created as needed. The CLI collects immediate regular files with UTF-8 names and lowercase .png, .qoi, .ppm or .pgm extensions. It skips subdirectories, symlinks, raw files and other extensions. Use trusted directories that stay unchanged while the job runs.
- Filenames stay the same unless `--format png|qoi|pgm|ppm` replaces the last extension. Batch mode refuses to overwrite files or follow output file symlinks. If two inputs map to one exact name, both fail. Successful outputs remain available after a partial failure. Choose a new destination for a repeat run.
- Each file is decoded, transformed and encoded before moving on. A bad file prints an error and the next file runs. The summary counts processed, skipped and failed entries. Exit 2 covers failed files, empty input and directory errors. Raw dimensions and timings are single-file options.
- For a flat background, start with `--cutout 0` for an exact color or try 8–16 for slight variation. The reference is the corner with the most matching corners. Ties use reading order. Each RGBA channel must be within tolerance. Transparent pixels ignore hidden color. Only four-connected matches reachable from the border are cleared. The filter keeps isolated interior highlights and can erase touching foreground colors. It does no semantic segmentation or hair matting.
- `--trim` finds the smallest rectangle containing visible foreground pixels. Use it before padding. For complex backgrounds or subjects that fill the corners, use `--shave` for fixed margins or `--crop` for a known region. A uniform input stays unchanged with trim alone and becomes transparent with cutout.
- Bicubic interpolation estimates new samples from neighboring pixels. It cannot recover missing detail. Try a modest `--detail 30` after scaling. The pixel limit applies to each intermediate image. A 1920×1080 frame fits at 2×, while 3× would exceed 16,777,216 pixels.

## Media tools

[Set up the vision models and Codex skill](MEDIA.md) before automatic analysis. These examples assume a matching local CLI. The web encoder and layer commands work without weights.

```sh
rimg analyze art.png .cache/vision all --mask-out mask.png --subject detail
rimg art.png subject.png --clean-mask mask.png --pad 30 --outline 4,255,220,147,255 --glow 17,255,113,35,245
rimg scene.png composite.png --at 20,30 subject.png --frame frame.png
rimg mask.png changed.png --paint '0,0,0,255:0,0;20,0;0,20'
rimg art.png smaller.png --optimize
rimg frame.png compact.png --optimize-alpha
rimg web art.png smaller.jpg auto
```

`--subject auto` selects `detail` for mask export if installed and `whole` otherwise. `--subject detail` requires the 1024 px network. It produces a refined grayscale mask. Apply it once with `--clean-mask` to reduce background spill on partial edges. `--refine-mask GRAY.png` takes a raw grayscale probability map with matching dimensions and returns a refined matte. `--flatten 12,13,16` composites an RGBA cutout over a solid RGB color. `rimg analyze art.png .cache/vision text` returns text boxes without reading their content.

`--paint` takes RGBA and a closed polygon in pixel coordinates. `--canvas W,H,X,Y` places the input on transparent padding. `--overlay` and `--at` use source-over alpha. `--replace-at` replaces every sample inside the supplied rectangle. `--frame` requires matching dimensions. Outline and glow apply behind the alpha channel.

`--optimize-alpha` is a standalone PNG operation. It compares normal lossless recompression with clearing RGB at zero alpha and prints `cleared N` for a single file. Only a smaller result is selected. Profiles and other ancillary chunks stay in place. Use ordinary `--optimize` when all samples must be exact.

`rimg web` returns `jpeg Q` for auto-selected quality or `jpeg` for fixed quality (50–100) on successful creation and `keep-png` with no output when a plain opaque input would grow, contains transparency or has ancillary chunks. Existing JPEG outputs are protected. The [folder helper](MEDIA.md#smaller-web-copies) also compares against optimized PNGs and saves the smaller candidate.

## Codec policy

- RAW is tightly packed row-major gray, RGB or straight RGBA. Output .raw keeps channels. Output .rgb and .rgba convert.
- P5 and P6 accept one binary raster, maxval 255 and header comments between numbers. Output .pgm uses luma and .ppm RGB. Both discard alpha.
- PNG supports 8-bit grayscale, RGB and straight RGBA. Non-interlaced, standard zlib stream, contiguous IDAT, all five row filters, CRC and exact length checks. The default encoder uses Sub and level 4. With only `--optimize`, PNG recompression preserves ancillary chunks. Other transforms drop metadata. No PLTE, tRNS, APNG, grayscale-alpha or color management. This is a subset reader, not a conformance checker.
- JPEG output supports baseline 8-bit YCbCr 4:4:4 via `rimg web`. The CLI cannot read JPEG input.
- QOI reads all six chunk types. The writer emits run, index and literal forms only, with the sRGB flag. It rejects gray input until converted. Channel and color space headers are interpreted as layout and advisory color information respectively.
- Maximum file input is 80 MiB, each side 1…16384 and at most 16,777,216 pixels. Peak memory can exceed the 64 MiB limit on a single packed raster. Use trusted fixtures.
