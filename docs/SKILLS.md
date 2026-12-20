# Install and use the Rattle Image Codex skills

Use `$rattle-upscale` for a larger copy of the whole image. Use `$rattle-art-cuts` to frame a subject, apply a mask or cut a sheet into tiles. Use `$rattle-media` for multilingual text, subject masks, covers and lossless PNG optimization. All three skills call the local Rattle CLI. You can [compare the outputs](https://zulut30.github.io/rattle-image/#upscale) without installing anything.

## 1. Prepare the image processor

Use the **main branch** for the 0.2.0-dev features. The v0.1.0 source archive predates these skills.

```sh
git clone https://github.com/Zulut30/rattle-image.git
cd rattle-image
```

The supported build target is Linux x86-64-v3 with AVX2. Follow [Build from source](BUILD.md) to prepare the pinned Rattle compiler and build `dist/rimg`. Allow time for the initial compiler bootstrap. The skills use Python 3.12+ and its standard library to stage files. All image processing runs in Rattle. Use trusted images with the experimental development build.

If you already have a working 0.2.0-dev build, set `RIMG` to its command in the environment used by Codex. The default is `dist/rimg`. Apple Silicon needs a prepared Linux environment. The [build guide](BUILD.md) describes the specific Colima setup used in development. The installer only creates links and never installs the compiler or a VM.

## 2. Link the skills and test the runtime

Run from the repository root.

```sh
python3 scripts/install-skills.py
python3 scripts/art.py assets/gallery/art/panda.png
```

Expect `600x400 channels=3 bytes=720000`. This checks that the local executable can read the demo PNG. The installer creates three links under `~/.agents/skills` and keeps existing unrelated files intact. Keep the checkout in place. Updating it updates the linked instructions.

Open the checkout in Codex and type `$` to choose a skill, or paste one of the prompts below. If the skills do not appear, restart Codex. See the [Codex skill discovery guide](https://learn.chatgpt.com/docs/build-skills) for supported scopes and symlinks.

## 3. Enlarge an illustration

```text
$rattle-upscale Enlarge assets/gallery/art/panda.png to a 2048 px long edge.
Keep the whole frame, leave sharpening off and save it as output/panda.png.
```

The result is 2048 × 1365. The equivalent local command is

```sh
python3 scripts/art.py assets/gallery/art/panda.png output/panda.png --long-edge 2048
```

Ask for a second version with mild sharpening if needed. The gallery applies `--detail 22` before resizing that version. Lanczos-3 interpolates source samples. It cannot reconstruct missing details. For sprites with exact color blocks, request a 2×, 3× or 4× pixel-art enlargement.

### Neural upscaling in Codex

Follow steps 1 and 2 above. Use a current build from main. Older 0.2.0-dev binaries may predate `--sr4x`. If you already have the pinned compiler, update the checkout and rebuild with `./scripts/dev.sh` on Linux. Check any `RIMG` override as well.

**Prepare one model** from the repository root. Start with `general` for the Clean example.

```sh
python3 scripts/prepare-sr.py --model general
```

This downloads the upstream checkpoint and verifies the file hashes. Later runs reuse the checked file at `.cache/sr-general.bin`. The image stays local. For offline installation, supply a matching [upstream checkpoint](https://github.com/xinntao/Real-ESRGAN/releases/tag/v0.2.5.0) as the last argument, for example `python3 scripts/prepare-sr.py --model general /path/to/realesr-general-x4v3.pth`.

**Paste this into Codex** in the project directory.

```text
$rattle-upscale Upscale assets/gallery/art/panda.png with Real-ESRGAN general
to a 2048 px long edge. Keep the whole frame. Save a separate Lanczos-3 copy
and show matching 512 × 448 crops at (512, 310) and (400, 752).
```

Expect two 2048 × 1365 images. [Compare them with the gallery](https://zulut30.github.io/rattle-image/#upscale). The first region contains the eyes and the second contains the compass. Neural inference may alter small features. For the Texture example, replace `general` with `weak` in both the preparation command and prompt.

**Use your own image** by changing the input path and asking for a new filename.

```text
$rattle-upscale Use Real-ESRGAN weak on my art.png. Save a 2K PNG in output/
and compare a matching detail with the Lanczos version. Leave art.png intact.
```

The optional model accepts RGB images up to 1,048,576 pixels with neither side above 4096 pixels. A 4× intermediate must fit the normal image limits. For transparent sources, exact pixel preservation or text, request conventional resizing instead. [Model choices and limits](CLI.md#optional-neural-upscaling).

To reproduce the first neural PNG directly without Codex, run

```sh
python3 scripts/art.py assets/gallery/art/panda.png output/panda-general.png --sr4x .cache/sr-general.bin --long-edge 2048
```

## 4. Make transparent crops

```text
$rattle-art-cuts Use assets/gallery/art/panda.png. Export a circular avatar
640 px wide and a 4:5 portrait card with 42 px rounded corners. Keep both ears
visible. Save transparent PNGs in output/profile and give me a reusable plan.
```

For exact placement, provide the region as left, top, width and height in source pixels. A crop followed by a resize and a mask produces the example avatar.

```sh
python3 scripts/art.py assets/gallery/art/panda.png output/avatar.png --crop 4,0,400,400 --long-edge 640 --shape circle
```

Supported shapes include circle, ellipse, hexagon, diamond and rounded rectangle. For another outline, supply a mask that matches the final canvas size. RGBA templates use alpha. Gray and RGB templates use luminance. See the [CLI guide](CLI.md) for limits and supported formats.

## 5. Repeat a plan or slice a grid

```text
$rattle-art-cuts Divide sheet.png into 4 columns and 3 rows. Keep every edge
pixel and save the twelve tiles as individual PNGs in output/tiles.
```

```sh
python3 scripts/art.py sheet.png output/tiles --grid 4x3
python3 scripts/art.py assets/gallery/art/panda.png output/gallery --plan assets/gallery/art/plan.json
```

The [gallery plan](https://github.com/Zulut30/rattle-image/blob/main/assets/gallery/art/plan.json) creates three enlargements and six crops. Each job starts from the same original. For a different composition, adjust the rectangles or use the focal point option of `--cover`. Use `rimg batch` for one recipe applied to a folder of images.

## 6. Process a media folder

```text
$rattle-media Optimize my PNG folder and report how many bytes each file saved.
```

For automatic covers, masks and OCR, complete the [one-time model setup](MEDIA.md#install). Then ask for a set in chat.

```text
$rattle-media Export all seven cover sizes and a 512 × 512 tile. Keep all labels.
Show me small text for review and keep the job local.
```

[Review a cover, correct an OCR line or set up capped outpainting](MEDIA.md).

## Troubleshooting and removal

- **Unknown operation** — rebuild the CLI from main. A version number alone cannot confirm support for `--sr4x`.
- **Missing model** — prepare the named model in the same checkout as the skill. If the cached file fails verification, move it aside and run preparation again.
- **Command missing** — check `dist/rimg` or set `RIMG` before starting Codex. A skill link alone cannot run image operations.
- **Skill missing** — check the links in `~/.agents/skills`. If an older installation already links these names in `~/.codex/skills`, keep a single installation. A standalone copy of a skill folder lacks the repository helper.
- **Output exists** — choose a fresh filename or output folder. The helper protects existing files and stops on the first error.
- **Unsupported input** — use non-interlaced 8-bit gray, RGB or RGBA PNG, binary PGM or PPM, or supported QOI. The pixel limit is 16,777,216 and the side limit is 16,384. Image transforms drop metadata. Pure PNG recompression preserves it.

To remove only the links installed by this checkout, run

```sh
python3 scripts/install-skills.py --remove
```

For a different skill directory, pass the same `--directory PATH` during installation and removal. The checkout and exported images remain in place.
