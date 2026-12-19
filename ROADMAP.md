# Roadmap

## 0.1 release gate

- Complete the full native dependency and executable verdict, repeat tests on x86-64-v3, audit license bundles and review a clean source rebuild.
- Validate a second machine and a fresh Pages artifact. Publish only after maintainer review.

## 0.2 priorities

1. Relate the packed buffer to the coordinate model. Prove the loop invariant for permutation, then lift mirror and invert from scalars to raster equality.
2. Add bounded streaming and property-based codec tests, a PNG metadata policy and explicit input quotas. Explore indexed PNG and grayscale with alpha.
3. Compare bicubic (4 taps per axis) and Lanczos-3 (6 taps at unit scale). Both have negative lobes, so signed accumulators, edge policy, scale-dependent support and alpha handling need test vectors before adoption.
4. Benchmark native scalar kernels before testing Rattle Simd lanes for invert and independent row bands for transforms. The upstream vector examples and threaded counter show both primitives exist. Measure synchronization, memory peaks and tails. Keep a single-threaded deterministic reference path.
5. Publish native medians with matched Pillow, Sharp and Rust Image operations, photographic and noise fixtures, and separate I/O stages.

## Later experiments

Gaussian blur, emboss, vignette, film grain, halftone, chromatic aberration, quantization and glitch effects. Evaluate JPEG, WebP, AVIF and GIF in separate codec crates after resource limits and a license review.
