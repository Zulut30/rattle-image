# Verification scope

A theorem has a boundary. This repository distinguishes four kinds of evidence.

1. AnTT checked the [mathematical model](../model/src/Lib.antt) from source with no cache, no additional axioms and no holes. Its 18 declarations include definitions. The image is a function from two natural numbers to a pixel label. Equality is pointwise on the stated domain.
2. The Rattle compiler checked the [total functions](../kernels/src/lib.rt) with its AnTT engine via the **theorem** and **typing** steps. These checks cover the kernel crate in isolation, relative to the upstream logic and core contracts. The [proof module](../kernels/proofs/Lib.antt) selects the standard automatic tactic. They do not establish a linked executable verdict.
3. Bazel also checked the theorem and MIR typing actions for all three project libraries against dependency contracts. These checks cover stated obligations. Runtime bounds checks can still abort. Most high-level methods have no functional specification, so their pixel results below are classified by tests.
4. For **v0.1.0**, the [native Linux job](https://github.com/Zulut30/rattle-image/actions/runs/50530592454/job/155915990564) completed the upstream dependency proofs and the executable verdict for `//cli:rimg`. The scope is Rattle's safety theorem under its stated assumptions. The program can still abort, and file or filter semantics require their own specifications. A development build made with `--unproved` has no such verdict.

## 0.2.0-dev

The development executable passed 463 direct CLI calls under QEMU, including 78 [workflow checks](../tests/workflows.py) and 53 [artwork checks](../tests/art.py). The updated API example passed. The library checks and the CLI sources compiled as a library passed their own theorem and MIR typing actions against dependency contracts. The independent AnTT model and the kernel negative control also passed. The full dependency and executable verdict for this revision is pending. No functional theorem covers segmentation or interpolation.

[Media tests](../tests/media.py) cover alpha compositing, a thin connected strand, edge clutter, mask reuse, exact PNG exports and optional removal of invisible RGB. [Vision checks](../tests/vision.py) compare six pinned networks against reference tensors and test two resolutions of a single illustration. These checks do not establish cutout accuracy across arbitrary images. JPEG quality is a heuristic. See the [media guide](MEDIA.md) for what the compression measurements include.

The optional neural check uses NumPy for a separate float64 reference on a seeded 9 × 7 RGB array. After [preparing the model](CLI.md#optional-neural-upscaling), run `RIMG=dist/rimg python3 tests/sr.py general` with NumPy 2.4.4. You can append `weak anime` if both are prepared. The test allows a one-level rounding difference. It checks numerical agreement on this fixture. It does not evaluate perceptual quality or prove the recovery of missing detail.

## v0.1.0 reproduction record

[Run 50530592454](https://github.com/Zulut30/rattle-image/actions/runs/50530592454) checked revision [fa2f512](https://github.com/Zulut30/rattle-image/commit/fa2f512) on Ubuntu 24.04 x86-64 with Bazel 9.3.1. The Rattle, AnTT, build targets and test sources match the v0.1.0 snapshot. The job compared two pinned compiler builds byte for byte and checked archive and executable hashes. This does not establish compiler provenance. It rebuilt the required proofs with prechecked results disabled. The AVX-512-specific zlib paths fell back to their Rattle bodies. The [model job](https://github.com/Zulut30/rattle-image/actions/runs/50530592454/job/155915990830) built AnTT from the locked source workspace.

The API example and both harnesses ran against the development build and again against the checked Bazel executables. Each CLI run passed 283 integration calls and 49 vector calls. Benchmarks use the development executable. The separate source-bootstrap release workflow has no result for this preview.

## Evidence by function

| Function | Property | Status | Proof File | Verification Command |
|---|---|---|---|---|
| kernels::layout | Successful byte size equals w·h·c ≤ 64 MiB. Valid layouts succeed. Checked arithmetic | Machine-checked | [contracts](../kernels/src/lib.rt) | python3 scripts/check-kernels.py |
| kernels::offset | Valid coordinates yield the row-major offset. Each successful offset plus stride fits w·h·c | Machine-checked | [contracts](../kernels/src/lib.rt) | python3 scripts/check-kernels.py |
| kernels::invert | Total u8 complement | Machine-checked | [contracts](../kernels/src/lib.rt) | python3 scripts/check-kernels.py |
| kernels::reflect | In-range reflected coordinate, zero on invalid index | Machine-checked | [contracts](../kernels/src/lib.rt) | python3 scripts/check-kernels.py |
| kernels::advance | Exact cyclic addition and bound for valid coordinates, offsets and n ≤ 16384 | Machine-checked | [contracts](../kernels/src/lib.rt) | python3 scripts/check-kernels.py |
| kernels::retreat | Exact cyclic subtraction and bound under the same conditions | Machine-checked | [contracts](../kernels/src/lib.rt) | python3 scripts/check-kernels.py |
| invert_twice | Channel complement preserves range and is involutive, model | Machine-checked | [model](../model/src/Lib.antt) | scripts/check-model.sh |
| flip_twice | Mirror is bounded and involutive, model | Machine-checked | [model](../model/src/Lib.antt) | scripts/check-model.sh |
| four_turns | Alternating dimensions give pointwise identity after four rotations, model | Machine-checked | [model](../model/src/Lib.antt) | scripts/check-model.sh |
| storage | Product bound under area and stride limits, model | Machine-checked | [model](../model/src/Lib.antt) | scripts/check-model.sh |
| index_end | Last addressed byte fits the layout under coordinate bounds, model | Machine-checked | [model](../model/src/Lib.antt) | scripts/check-model.sh |
| shift | Both cyclic shifts preserve bounds and cancel in either order, model | Machine-checked | [model](../model/src/Lib.antt) | scripts/check-model.sh |
| round_trip | restore(scramble(f)) agrees with f at every valid coordinate, model | Machine-checked | [model](../model/src/Lib.antt) | scripts/check-model.sh |
| other_direction | scramble(restore(f)) agrees with f at every valid coordinate, model | Machine-checked | [model](../model/src/Lib.antt) | scripts/check-model.sh |
| kernels crate | Theorem and MIR typing relative to core contracts | Machine-checked | [rule](../checks/library.bzl) | bazel build //checks:libraries |
| raster crate | Theorem and MIR typing relative to dependency contracts | Machine-checked | [rule](../checks/library.bzl) | bazel build //checks:libraries |
| codecs crate | Theorem and MIR typing relative to dependency contracts | Machine-checked | [rule](../checks/library.bzl) | bazel build //checks:libraries |
| Image::permute | Rendered buffer restoration, model and scalar shifts checked separately | Partial | [loop](../src/scramble.rt) | python3 tests/check.py |
| raster::size | Layout limits and invalid channel counts | Tested | [tests](../tests/check.py) | python3 tests/check.py |
| raster::luma | Rounded RGB conversion | Tested | [vectors](../tests/vectors.py) | python3 tests/vectors.py |
| Image::new | Oversized allocation rejected | Tested | [example](../examples/src/main.rt) | ./scripts/dev.sh example && ./dist/example |
| Image::solid | Initialize a 3×2 RGB fixture | Tested | [example](../examples/src/main.rt) | ./scripts/dev.sh example && ./dist/example |
| Image::from_bytes | Reject a short buffer | Tested | [example](../examples/src/main.rt) | ./scripts/dev.sh example && ./dist/example |
| Image::width | Decoded width reported via info | Tested | [tests](../tests/check.py) | python3 tests/check.py |
| Image::height | Decoded height reported via info | Tested | [tests](../tests/check.py) | python3 tests/check.py |
| Image::channels | Gray layout reported via info | Tested | [tests](../tests/check.py) | python3 tests/check.py |
| Image::bytes | Borrowed bytes used by encoders | Tested | [tests](../tests/check.py) | python3 tests/check.py |
| Image::into_bytes | Owned bytes preserved by RAW output | Tested | [tests](../tests/check.py) | python3 tests/check.py |
| Image::get | Valid value and horizontal boundary | Tested | [example](../examples/src/main.rt) | ./scripts/dev.sh example && ./dist/example |
| Image::set | Valid write and vertical boundary | Tested | [example](../examples/src/main.rt) | ./scripts/dev.sh example && ./dist/example |
| Image::clone | Copy retained across channel changes | Tested | [example](../examples/src/main.rt) | ./scripts/dev.sh example && ./dist/example |
| Image::convert | RGB → RGBA → RGB and default opacity | Tested | [example](../examples/src/main.rt) | ./scripts/dev.sh example && ./dist/example |
| Image::difference | Zero and one differing pixel | Tested | [tests](../tests/check.py) | python3 tests/check.py |
| Image::flip | Horizontal and vertical against Pillow | Tested | [tests](../tests/check.py) | python3 tests/check.py |
| Image::rotate | Three orientations and four-turn recovery | Tested | [tests](../tests/check.py) | python3 tests/check.py |
| Image::tone | Fixed byte vectors and order of operations | Tested | [vectors](../tests/vectors.py) | python3 tests/vectors.py |
| Image::resize | Nearest against Pillow and bilinear alpha vector | Tested | [tests](../tests/check.py) | python3 tests/check.py |
| Image::fit | Exact pixels when enlarging inside a square | Tested | [vectors](../tests/vectors.py) | python3 tests/vectors.py |
| Image::crop | Nonzero origin and exact rows | Tested | [vectors](../tests/vectors.py) | python3 tests/vectors.py |
| Image::shave, Image::trim | Bounds, tolerance, hidden RGB and blank images | Tested | [workflows](../tests/workflows.py) | python3 tests/workflows.py |
| Image::cutout | Border connectivity and enclosed colors | Tested | [workflows](../tests/workflows.py) | python3 tests/workflows.py |
| Image::detail | Alpha, zero strength and gray reference | Tested | [workflows](../tests/workflows.py) | python3 tests/workflows.py |
| Image::upscale | Exact rational 2D convolution, gray, RGB and RGBA | Tested | [workflows](../tests/workflows.py) | python3 tests/workflows.py |
| Image::upscale_pixel | Nearest against Pillow and size limits | Tested | [workflows](../tests/workflows.py) | python3 tests/workflows.py |
| Image::lanczos, Image::long_edge | Direct floating-point convolution within one level, alpha, aspect ratio and 3× RGB sampling | Tested | [art tests](../tests/art.py) | python3 tests/art.py |
| Image::sr4x | Synthetic network, PReLU, horizontal sampling and replication, shuffle phases, malformed inputs and limits | Tested | [art tests](../tests/art.py) and [optional float64 comparison](../tests/sr.py) | python3 tests/art.py |
| Image::clarity | Step width, bounded ramp, unchanged flat regions, alpha and RGB differences, hidden colors and operation order | Tested | [art tests](../tests/art.py) | python3 tests/art.py |
| Image::cover | Centered and edge-aligned focal windows in both orientations | Tested | [art tests](../tests/art.py) | python3 tests/art.py |
| Image::shape, Image::mask | Brute-force subpixel coverage, custom masks and existing opacity | Tested | [art tests](../tests/art.py) | python3 tests/art.py |
| Image::pad | One-pixel border and placement | Tested | [vectors](../tests/vectors.py) | python3 tests/vectors.py |
| Image::blur | Clipped windows and alpha | Tested | [tests](../tests/check.py) | python3 tests/check.py |
| Image::pixelate | Partial blocks and alpha weighting | Tested | [vectors](../tests/vectors.py) | python3 tests/vectors.py |
| Image::rgb_shift | Channel offsets at both boundaries | Tested | [vectors](../tests/vectors.py) | python3 tests/vectors.py |
| Image::edges | Sobel and sharpening at replicated borders | Tested | [vectors](../tests/vectors.py) | python3 tests/vectors.py |
| Image::ascii | One complete dash glyph and spacing | Tested | [vectors](../tests/vectors.py) | python3 tests/vectors.py |
| codecs::raw | Random RGBA round trips up to 4K | Tested | [tests](../tests/check.py) | python3 tests/check.py |
| codecs::pnm | Comments and whitespace-valued first pixel | Tested | [tests](../tests/check.py) | python3 tests/check.py |
| codecs::encode_pnm | P5 and P6 round trips | Tested | [tests](../tests/check.py) | python3 tests/check.py |
| codecs::png::decode | Cross-decoding and malformed inputs | Tested | [tests](../tests/check.py) | python3 tests/check.py |
| codecs::png::encode | Independent decoding with Pillow | Tested | [tests](../tests/check.py) | python3 tests/check.py |
| codecs::qoi::decode | Round trip and invalid runs | Tested | [tests](../tests/check.py) | python3 tests/check.py |
| codecs::qoi::encode | Independent decoding with Pillow | Tested | [tests](../tests/check.py) | python3 tests/check.py |
| rimg batch | File selection, collisions, symlinks and failures | Tested | [workflows](../tests/workflows.py) | python3 tests/workflows.py |
| CLI sources as a library | Theorem and MIR typing under dependency contracts | Machine-checked | [rule](../checks/library.bzl) | bazel build //checks:cli |
| rimg (v0.1.0 native Bazel build) | Executable safety under Rattle assumptions | Machine-checked | [verdict log](https://github.com/Zulut30/rattle-image/actions/runs/50530592454/job/155915990564) | bazel build //cli:rimg |
| rimg | End-to-end functional file semantics | Pending | [CLI](../cli/src/main.rt) | Requires a new specification |

## Reproduce

Use the [build instructions](BUILD.md). The libraries target selects the upstream ProofInfo.theorem output for each local library. Its three .typing artifacts depend on the transitive layout and contract inputs. Only the full gate requires every upstream theorem and the executable verdict. Do not treat a .dev trial, an object build or a successful CLI invocation as a proof.

Before running the example command, build the compiler as described in the build guide. The kernel script builds the upstream logic and dependency contracts via the Bazel development target. It runs the non-trial theorem and typing steps with fresh outputs. The logic paths are taken from the pinned Bazel actions. RATTLE_BAZEL_BIN may name an existing Bazel bin directory with the corresponding artifacts. RATTLE_ROOT points at the upstream language folder. The direct run here used that path override on Linux under QEMU and independently built core contracts. The complete kernel dependency check is `bazel build //kernels`. The CLI command runs the upstream executable verdict. Functional file semantics still require a new specification.

Use `python3 scripts/check-kernels.py --negative` to replace the complement body with the identity in a temporary copy and require rejection. For tests on a development executable, set `RIMG=dist/rimg`.

The model has no allocation, byte storage, syscall, resource or timing semantics. The executable additionally depends on lowering, the runtime and platform assumptions in the [upstream threat model](https://github.com/anthropics/rattle/blob/main/rattle/docs/THREAT_MODEL.md). The language preview has known gaps. Neither the compiler binary nor emulation is certified here. The next proof obligation is to relate each prefix of the written destination to the corresponding coordinate function.
