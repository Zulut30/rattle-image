<p align="center"><img src="assets/logo.svg" width="76" alt="Pixel R"></p>
<h1 align="center">Rattle Image</h1>
<p align="center">An image processing library and CLI written in <a href="https://github.com/anthropics/rattle"><strong>Rattle</strong></a>, Anthropic’s research-preview programming language.</p>
<p align="center">
  <a href="https://zulut30.github.io/rattle-image/"><b>Try the interactive gallery</b></a> ·
  <a href="https://github.com/Zulut30/rattle-image/releases/tag/v0.1.0">v0.1.0 source</a> ·
  <a href="docs/SKILLS.md">Install Codex skills</a> ·
  <a href="docs/CLI.md">CLI reference</a> ·
  <a href="docs/VERIFICATION.md">AnTT proofs</a> ·
  <a href="docs/BUILD.md">Build from source</a>
</p>
<p align="center">
  <a href="https://github.com/anthropics/rattle"><img alt="Written in Rattle" src="https://img.shields.io/badge/Written_in-Rattle-ff7955"></a>
  <a href="https://github.com/Zulut30/rattle-image/actions/workflows/checks.yml"><img alt="Documentation and demo" src="https://github.com/Zulut30/rattle-image/actions/workflows/checks.yml/badge.svg"></a>
  <a href="https://github.com/Zulut30/rattle-image/actions/runs/50530592454"><img alt="Linux x86-64 experiment" src="https://github.com/Zulut30/rattle-image/actions/workflows/linux.yml/badge.svg"></a>
  <a href="LICENSE"><img alt="MIT" src="https://img.shields.io/badge/license-MIT-ff7955"></a>
  <a href="docs/BUILD.md"><img alt="Linux x86-64" src="https://img.shields.io/badge/Linux-x86--64_v3-34353d"></a>
  <a href="docs/VERIFICATION.md"><img alt="AnTT scope" src="https://img.shields.io/badge/AnTT-model_%2B_kernels-65549b"></a>
</p>

## Neural upscaling before and after

[Compare the full image and two close-ups](https://zulut30.github.io/rattle-image/#upscale) · [Install the Codex skill](#install-and-use-the-codex-skills) · [Rattle inference code](src/super_resolution.rt)

The same [600 × 400 source](assets/gallery/art/panda.png) goes through two pipelines. Both produce **2048 × 1365** PNGs. The left column uses Lanczos-3. On the right, Rattle runs Real-ESRGAN at 4× and resizes the result to 2K. Each pair shows exactly the same 512 × 448 region.

| Before · Lanczos-3 | After · Real-ESRGAN |
|---|---|
| [![Eye reflections and whiskers after Lanczos enlargement](assets/gallery/art/sr/2k-eyes.png)](assets/gallery/art/panda-2k.png) | [![Matching crop with the general model](assets/gallery/art/sr/general-eyes.png)](assets/gallery/art/sr/panda-general.png) |
| [![Compass and fabric after Lanczos enlargement](assets/gallery/art/sr/2k-compass.png)](assets/gallery/art/panda-2k.png) | [![Matching compass crop with the general model](assets/gallery/art/sr/general-compass.png)](assets/gallery/art/sr/panda-general.png) |

[Download Clean · general](assets/gallery/art/sr/panda-general.png) · [Download Texture · weak](assets/gallery/art/sr/panda-weak.png) · [Reproduce the results](docs/BUILD.md#reproduce-the-art-comparisons)

Look at the whiskers and the markings on the compass. Neural upscaling predicts small details and can change them. Choose **general** for clearer edges or **weak** to retain more painted texture. Stick to Lanczos-3 for a faithful enlargement. The [optional weights](docs/CLI.md#optional-neural-upscaling) are downloaded separately. Inference runs locally on the CPU.

## Pixel recovery in Rattle

![Original scene, filters, six permutations and pixel-perfect recovery](assets/demo.gif)

**2,073,600 pixels. Six passes forward. Six back.** The CLI compared the restored RGB pixels with the input and reported zero differences. [Full HD film](assets/demo.mp4) · [Still](assets/showcase.png) · [Verification scope](docs/VERIFICATION.md)

```sh
rimg assets/gallery/summit.png a.png --scramble
rimg a.png b.png --restore
rimg verify assets/gallery/summit.png b.png
# Pixel Difference: 0
```

## Why Rattle Image?

Want to see what a real Rattle program looks like? Start with the [26-line pixel permutation](src/scramble.rt), follow the [Rattle contracts](kernels/src/lib.rt) and read the [AnTT proof](model/src/Lib.antt). Then compare a whole image with [the CLI](cli/src/main.rt). You can also combine resize, color adjustments and filters in one command.

The [pixel operations](src), [PNG and QOI codecs](codecs/src) and [command-line tool](cli/src) are written in Rattle (`.rt`). Python runs reference tests and project tooling. TypeScript powers the gallery.

The development version is **0.2.0-dev**. The [native Bazel build](https://github.com/Zulut30/rattle-image/actions/runs/50530592454/job/155915990564) passed Rattle’s executable safety check for **v0.1.0**. The quick development build skips proofs. Use trusted files.

## Conventional resizing

Select Lanczos-3 in the [gallery](https://zulut30.github.io/rattle-image/#upscale) to compare it with the original. These are matching crops from the same image. The left side shows the original pixels enlarged with nearest neighbors for inspection. The right side shows the 2K output at native pixel size.

| Source pixels · 600 × 400 input | Lanczos-3 · 2048 × 1365 output |
|---|---|
| [![Source detail](assets/gallery/art/before.png)](assets/gallery/art/panda.png) | [![Lanczos-3 detail](assets/gallery/art/after.png)](assets/gallery/art/panda-2k.png) |

```sh
rimg assets/gallery/art/panda.png panda-2k.png --long-edge 2048
rimg assets/gallery/art/panda.png panda-detail.png --detail 22 --long-edge 2048
```

[Original PNG](assets/gallery/art/panda.png) · [2K PNG](assets/gallery/art/panda-2k.png) · [2K with mild sharpening](assets/gallery/art/panda-detail.png) · [3× PNG](assets/gallery/art/panda-3x.png)

For stronger edges, run `rimg input.png sharp.png --long-edge 2048 --clarity 75`. Try 40 on grainy images. The [optional filter](docs/CLI.md#artwork-and-masks) changes brightness along existing edges.

## Transparent art cuts

[Explore six source regions](https://zulut30.github.io/rattle-image/#cuts) and download the shaped PNGs. The demo uses an AI-generated illustration as the source. Rattle performs all resizing, cropping and masking.

| Circle | Rounded card | Hexagon |
|---|---|---|
| ![Avatar](assets/gallery/art/avatar.png) | ![Portrait](assets/gallery/art/card.png) | ![Hexagon](assets/gallery/art/hexagon.png) |
| **Oval** | **Diamond** | **Banner** |
| ![Oval](assets/gallery/art/oval.png) | ![Compass](assets/gallery/art/compass.png) | ![Mountains](assets/gallery/art/banner.png) |

```sh
rimg assets/gallery/art/panda.png avatar.png --crop 4,0,400,400 --long-edge 640 --shape circle
python3 scripts/art.py assets/gallery/art/panda.png output/gallery --plan assets/gallery/art/plan.json
```

The [reusable plan](assets/gallery/art/plan.json) renders all nine outputs. The [artwork guide](docs/CLI.md#artwork-and-masks) also covers custom masks and grid slicing.

## Install and use the Codex skills

Clone the main branch and [build the CLI](docs/BUILD.md) on Linux x86-64-v3. Rebuild older development binaries for `--sr4x`. The v0.1.0 archive predates these tools. From the repository root with Python 3.12+ and a working `dist/rimg`, run

```sh
python3 scripts/install-skills.py
python3 scripts/prepare-sr.py --model general
python3 scripts/art.py assets/gallery/art/panda.png
```

Expect `600x400 channels=3 bytes=720000`. The installer links both skills under `~/.agents/skills`. Skip model preparation if you only need conventional resizing or crops. Keep the checkout in place, open it in Codex and use one prompt at a time.

```text
$rattle-upscale Use Real-ESRGAN general on assets/gallery/art/panda.png. Save a 2K PNG and a separate Lanczos-3 copy. Show matching crops of the eyes and compass.
```

```text
$rattle-art-cuts Cut a 640 px circle and a rounded 4:5 card from assets/gallery/art/panda.png. Keep both ears visible.
```

[Neural setup and examples](docs/SKILLS.md#neural-upscaling-in-codex) · [Troubleshooting and removal](docs/SKILLS.md#troubleshooting-and-removal) · [Upscale skill](skills/rattle-upscale/SKILL.md) · [Art cuts skill](skills/rattle-art-cuts/SKILL.md)

## Process a folder with Rattle

Build the development CLI using the [quick start](#quick-start). These recipes need 0.2.0-dev. Try the included camera or replace the input folder with your own PNG, QOI, PPM and PGM files.

```sh
rimg batch assets/gallery/batch/input output/catalog --format png --cutout 12 --trim 0 --pad 6 --upscale 3 --detail 40
rimg batch assets/gallery/batch/input output/sprite --format png --cutout 0 --trim 0 --pad 6 --upscale-pixel 4
rimg batch assets/gallery/batch/input output/edges --format png --shave 16,8,16,8 --sobel --threshold 120
```

| Input | Cutout and bicubic ×3 | Pixel art ×4 | Outlines |
|---|---|---|---|
| ![Cream background](assets/gallery/batch/input/camera.png) | ![Smooth cutout](assets/gallery/batch/catalog.png) | ![Crisp pixel cutout](assets/gallery/batch/sprite.png) | ![Camera outline](assets/gallery/batch/edges.png) |

The cutout follows a flat background inward from the border. The reflection inside the lens survives even though it matches the background. Batch mode processes one file at a time, leaves existing outputs intact and reports any failures. [Options, examples and limits](docs/CLI.md#batch-processing)

## Features

![Gallery of nine images generated by rimg](assets/filter-gallery.png)

- Packed Gray8, RGB8 and straight RGBA8 with bounded dimensions and checked pixel coordinates.
- Center-aligned nearest or alpha-weighted bilinear resize, crop, fit, thumbnail, padding, flips and quarter turns.
- Nine color adjustments, blur, sharpen, block averaging, Sobel, RGB shift, duotone, bitmap ASCII, four greens and ordered dithering.
- Lossless pixel permutation, inverse and an exact differing-pixel count.

## Quick start

Explore the [hosted gallery](https://zulut30.github.io/rattle-image/) without installing the compiler. To run the CLI on Linux x86-64-v3, follow the [toolchain instructions](docs/BUILD.md) and then run

```sh
./scripts/dev.sh
export PATH="$PWD/dist:$PATH"
rimg assets/gallery/harbor.png print.png --thumbnail 480x320 --effect dither
rimg info print.png
```

For the static demo alone, run `cd demo && npm ci --ignore-scripts && npm run build && python3 serve.py` and open [localhost](http://127.0.0.1:8787). The slider compares PNGs previously rendered by Rattle. No browser-side pixel filter runs.

## Installation

See [build from source](docs/BUILD.md) for the exact revision, bootstrap, Apple Silicon notes and reproduction steps. The first compiler build is expensive. The quick path calls the compiler's development mode with proofs omitted. The full Bazel gate is separate. The [experimental prerelease](https://github.com/Zulut30/rattle-image/releases/tag/v0.1.0) contains source, the offline gallery and their SHA-256 checksums.

## Usage

```sh
rimg assets/gallery/summit.png green.png --pixelate 8 --effect gameboy
rimg assets/gallery/harbor.png soft.png --blur 5 --contrast 120
rimg soft.png vertical.qoi --rotate 90
```

```rattle
#![dialect(Rust)]
use raster::{Image, Tone};

fn preview(input: &Image) -> Result<Image, raster::Error> {
    let mut output = input.fit(800, 600, false)?;
    output.tone(Tone::Grayscale)?;
    output.tone(Tone::Contrast(120))?;
    Ok(output)
}
```

The .rt files use Rattle's own compiler, including its checked-operator dialect. [Runnable example](examples/src/main.rt) · [API, formulas and rounding](docs/API.md)

## Visual filter gallery

Try a before and after slider for [Sobel edges](https://zulut30.github.io/rattle-image/?scene=summit&filter=sobel), [ASCII art](https://zulut30.github.io/rattle-image/?scene=harbor&filter=ascii) or [ordered dithering](https://zulut30.github.io/rattle-image/?scene=summit&filter=dither). Each PNG comes from the same command you can copy in the demo.

| Summit | Harbor |
|---|---|
| ![RGB shift](assets/gallery/summit-shift.png) | ![Harbor duotone](assets/gallery/harbor-duotone.png) |
| `--shift 9` | `--effect duotone` |
| ![ASCII sunset](assets/gallery/summit-ascii.png) | ![Harbor edges](assets/gallery/harbor-sobel.png) |
| `--effect ascii` | `--sobel` |

[All renderings](assets/gallery) · [Commands and measured comparisons](assets/gallery/index.json) · [Regenerate](docs/BUILD.md#art-and-pages)

## Formal verification

AnTT checked a pointwise proof that the two maps cancel for arbitrary in-bounds coordinates and pixel labels. Rattle checked six total scalar kernels against core contracts. Bazel checked the three libraries against dependency contracts. The v0.1.0 native Bazel run also checked the dependency graph and the linked CLI verdict. The exact pixel results of the raster loop, decoders and CLI rely on tests. The compiler came from two matching hash-pinned builds, with an independent source bootstrap still pending. [Function-level evidence and limits](docs/VERIFICATION.md)

The 0.2.0-dev development build passed 463 direct CLI invocations including 78 [workflow tests](tests/workflows.py) and 53 [artwork checks](tests/art.py). The library and CLI source checks passed against dependency contracts. A full native verdict for this version is pending. [Run the tests and library checks](docs/BUILD.md#tests-and-checks)

## Benchmarks

The [72 v0.1.0 samples](benchmarks/results.json) cover eight operations at three sizes. On native Linux x86-64, a single thread processed 1080p RGB in a median of **3.640 ms** for invert and **31.941 ms** for radius-three box blur. Timings exclude file I/O. See the [GitHub Actions run](https://github.com/Zulut30/rattle-image/actions/runs/50530592454) for the development build. [Reproduction and methodology](benchmarks/README.md)

## Supported formats

| Format | Read and write |
|---|---|
| RAW | Gray, RGB, RGBA. Supply dimensions and channels on input |
| PGM / PPM | Binary P5 / P6, maxval 255 |
| PNG | Non-interlaced 8-bit gray, RGB and RGBA subset |
| QOI | RGB and RGBA. Compact run, index and literal encoder |

## CLI documentation

Use `rimg --help` or see the [operation list, exit codes, alpha rules and file restrictions](docs/CLI.md).

## Architecture

[Scalar contracts](kernels) → [packed raster](src) → [memory codecs](codecs) → [file CLI](cli). Codecs use Rattle's zlib example. The raster package has no file or codec dependency. [Research notes and pins](docs/RESEARCH.md)

## Roadmap

The next milestones are a packed-buffer proof, streaming codecs and native measurements. See [ROADMAP](ROADMAP.md).

## Contributing

If the examples helped you, star [Rattle Image](https://github.com/Zulut30/rattle-image) to find it again. A small input that breaks a transform is especially helpful. See the [security policy](SECURITY.md) for private reporting.

Start with the [contribution guide](CONTRIBUTING.md) and [security notes](SECURITY.md). [Changelog](CHANGELOG.md)

## License

[MIT](LICENSE) for this project's original code and artwork. Upstream components retain their own licenses. [Third-party notices](NOTICE.md)

## Acknowledgements

Thanks to the Rattle and AnTT authors for the language, proof machinery and zlib example. [rattle-png](https://github.com/image-rt/rattle-png) and [qoi-rattle](https://github.com/zhao0112/qoi-rattle) informed the codec survey. Sharp, Pillow, Rust Image, libvips and ImageMagick inspired the interface and test strategy.
