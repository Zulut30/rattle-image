# Release log · 0.1.0

## 1 · Research
Inspected the compiler, standard library, AnTT, the zlib example, external Bazel module and both suggested codecs. Recorded revisions and tradeoffs in [RESEARCH](docs/RESEARCH.md). Prepared an isolated Colima VM on Apple Silicon. No remote or publication configured.

## 2 · Compiler smoke test
Compiled smoke/src/main.rt from source together with the seven upstream standard crates using the Rattle development build command. QEMU 10.0.13 on Linux executed the x86-64 ELF and printed "Rattle Image: 218". Rosetta failed at compiler startup. This test has no proof verdict.

## 3 · Packed core and first codecs
Built and ran the Rattle API example. It exercises dimensions, ownership, pixel access, copying, conversion and buffer rejection. Added RAW and binary P5/P6 I/O. Codec integration tests follow in stage 8.

## 4 · Geometry and color
The Rattle development build accepts the geometry and tone modules. Added center-sampled resize, premultiplied interpolation, aspect fitting, crop, pad, rotations, in-place reflections and tone adjustments. The core example still passes.

## 5 · Proof work
Added total Rattle kernels and an AnTT project for bounded indices, channel inversion, reflection, rotations and the two inverse coordinate maps. Started a clean Bazel check and source build of AnTT. No verdict assumed while they run.

## 6 · PNG and command line
A PNG round trip passed in Rattle. The CLI converted a 2×1 PPM with invert and rotate to a 1×2 RGB PNG. The encoder uses Sub and zip level 4. The decoder supports the five PNG predictors and validates CRCs and zlib output.

## 7 · Permutation and effects
Rattle now builds the two shear maps, sliding-window blur, block averaging, Sobel, cross sharpening, channel shift, duotone, ordered dithering, raster ASCII and a four-green palette.

## 8 · Integration checks
The extended suite including QOI passed 283 CLI invocations with Pillow 10.2.0 on Linux. Exact RGBA round trips include 3840×2160. Also ran 24 three-sample benchmarks with isolated stage timings. These include emulation and concurrent build load.

## 9 · Release artwork and documentation
Rendered both scenes and all gallery plates with the final development binary. The full HD run compared six forward passes and six inverse passes and reported zero differing pixels. FFprobe confirmed 384 video frames at 24 fps and 16 seconds for both MP4 and GIF. Added README, MIT license, CLI reference, API arithmetic and build instructions. Rechecked the 18 model declarations with the release AnTT checker. The isolated six-function kernel theorem and typing checks passed and a deliberately incorrect inversion was rejected.

## 10 · Benchmarks, site and release kit
Rebuilt the development executable after connecting the proven shifts and layout helper. Repeated all 283 calls, 72 benchmark observations and both galleries. The SHA-256 recorded in the JSON matches the packaged executable. Built the TypeScript site and tested scene selection, filter selection, keyboard slider control, clipboard, 4K table and 390px mobile layout in Chrome. Checked local documentation and workflow syntax with actionlint 1.7.7. Prepared drafts and a local development archive. No GitHub publication, deployment or campaign.

## Additional checks
Ran 37 independent golden CLI vectors after the 283-call suite. Sampled the exact permutation order with distinct pixel labels, tested a PNG assembled with all five predictors and one-byte IDATs, and checked fixed-point tone, bilinear and transparent-input cases. The final CLI passed 320 calls in total. Added both harnesses to the native gate.

## Release rehearsal
- The development CLI rebuilt byte-for-byte from an extracted source ZIP with the same Linux toolchain. A separate round trip on the rebuilt CLI returned zero differences.
- The API example and the 283-call suite passed again. Added 12 golden visual cases for a total of 49 vector checks and 332 CLI calls. All passed. These include Sobel, sharpening, pixel blocks, RGB shift, sepia, duotone, dither, ASCII, padding, crop, fit and thumbnail.
- Bazel analyzed the five core targets and compiled the raster and codec objects. The development targets for raster, codecs and CLI built successfully. The cold upstream core theorem run was interrupted under memory pressure in the 8 GiB VM. The complete link verdict is pending.
- A manual codec typing attempt supplied an incomplete set of dependency contracts and failed. Replaced that approach with the pinned Bazel rules and their transitive inputs. The new `bazel build //checks:libraries` target completed the upstream theorem and typing actions for kernels, raster and codecs. These are conditional library checks. No change to proof requirements or release gate.

## Public source preview
Published the source and GitHub Pages gallery. Enabled private reporting. Ran both CLI harnesses on a native Linux x86-64 runner and collected 72 new observations. The development ELF digest matches the local QEMU experiment. Preserved the original samples in benchmarks/emulated.json. Added filter links, share controls, a sitemap and automated checks of canonical URLs, structured data and local links.

## Native executable verdict

[Linux run 50530592454](https://github.com/Zulut30/rattle-image/actions/runs/50530592454) completed in 16 minutes. AnTT was built from source. The 18 model declarations passed without holes. The negative kernel control was rejected as expected. Bazel checked the dependency graph and the linked CLI verdict. The API example and all 332 CLI calls passed on each build path. This supersedes the earlier local VM limitation for the executable check. The compiler came from two matching hash-pinned unofficial builds. The independent toolchain bootstrap and binary release audit are outstanding. Version 0.1.0 ships source and a static site only.

## Rattle language attribution
Added a language badge and direct links to the Rattle implementation. The gallery, five documentation pages and social previews identify the language explicitly. Regenerated the film and showcase captions using the same Rattle output frames. The v0.1.0 tag and published ZIPs remain unchanged.
