# Changelog

## 0.1.0 · Experimental Preview · 2026-12-19

- Introduced packed gray, RGB and RGBA images, ordered rimg pipelines, RAW, binary Netpbm, PNG subset and QOI.
- Added deterministic permutations, 90° turns, resampling, color transforms and artistic filters.
- Checked six scalar kernels and an AnTT coordinate model. The native Bazel executable passed its safety verdict and 332 CLI calls. Functional correctness of the packed image loop remains open.
- Added seeded image comparisons, native and emulated measurements, an interactive static gallery and a 16-second demonstration.

This prerelease contains source and a static gallery. See the [verification scope](docs/VERIFICATION.md) and [build guide](docs/BUILD.md) before using the preview.
