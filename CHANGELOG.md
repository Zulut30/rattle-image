# Changelog

## 0.2.0-dev · Unreleased

- Added side-by-side 2K comparisons of Lanczos-3 and two neural models, full PNG downloads and a Codex walkthrough.
- Added optional local RGB super-resolution with `--sr4x`, three separately prepared Real-ESRGAN v3 checkpoints and a Rattle implementation of SRVGGNetCompact.
- Added optional `--clarity 0..100` and `Image::clarity` for edge enhancement after enlargement.
- Added a public red panda comparison, six transparent crops and a downloadable nine-output recipe. The skills guide and installer cover both Codex workflows.
- Added Lanczos-3 for exact and long-edge resizing, focal cover crops, five geometric shapes and custom alpha or luminance masks.
- Added optional Codex skills for artwork resizing and shaped cuts. The local helper can also split grids or run several recipes on the same input.
- Process a directory with ordered CLI operations and optional format conversion. Existing outputs are protected and colliding names produce per-file errors.
- Added fixed edge removal, automatic trim, border-connected background cutout, adjustable detail and two 2×–4× scaling modes in Rattle.
- Added three reproducible folder recipes, 78 workflow checks and a conditional CLI source check. The v0.1.0 safety verdict and timings belong to that preview.

## 0.1.0 · Experimental Preview · 2026-12-19

- Introduced packed gray, RGB and RGBA images, ordered rimg pipelines, RAW, binary Netpbm, PNG subset and QOI.
- Added deterministic permutations, 90° turns, resampling, color transforms and artistic filters.
- Checked six scalar kernels and an AnTT coordinate model. The native Bazel executable passed its safety verdict and 332 CLI calls. Functional correctness of the packed image loop remains open.
- Added seeded image comparisons, native and emulated measurements, an interactive static gallery and a 16-second demonstration.

This prerelease contains source and a static gallery. See the [verification scope](docs/VERIFICATION.md) and [build guide](docs/BUILD.md) before using the preview.
