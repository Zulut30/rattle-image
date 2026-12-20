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

## Batch workflows • raster operations
Implemented fixed margins, corner-based trim, border-connected cutout, local detail adjustment and two integer scaling modes in Rattle. The bicubic pass keeps four rows and accumulates signed premultiplied color. The development compiler accepted the library. Pixel reference tests and library checks follow separately.

## Batch workflows • CLI
Added rimg batch and single-file flags in 0.2.0-dev. A two-image smoke test produced enlarged PNGs and a second run refused both existing files. Filenames are planned before processing. Equal output names fail together and each output is opened exclusively. Simplified the flood-fill neighbor checks after the first compiler pass.

## Batch workflows • local verification
All 283 integration calls, 49 vectors and 78 new workflow cases passed on the 0.2.0-dev development build under QEMU with Pillow 10.2.0. Compared the bicubic results against a direct rational 2D reference. Checked hidden RGB, four-connected fills, blank inputs, invalid margins, size limits, UTF-8 paths, name collisions, symlinks and partial failures. Bazel rechecked //checks:libraries after the final flood-fill change. The new CLI has no linked safety verdict yet. Added the workflow cases to both Linux test paths.

## Batch workflows • examples, gallery and evidence
The Rattle API example passed after exercising all six new methods. A separate Bazel target checks the CLI sources as a library. Its contracts, theorem and MIR typing actions completed against dependency contracts. Rechecked the standalone model without cache and confirmed rejection of the false inversion control. Added camera fixtures rendered by three real CLI folder commands, a recipe selector, command copying, download links and CLI/API documentation. Browser checks covered 320, 390 and 1280 pixel widths. The macOS bridge reproduced the catalog output byte for byte. Versioned the archive destinations to keep the existing v0.1.0 files intact.

## Batch workflows • final checks
Repeated the API example, all 410 development CLI calls and both conditional Bazel checks after adding help text and an existing-output fast path. A 100-file copy of the catalog recipe produced 100 byte-identical matches. A mixed 103-file folder spanning PNG, PGM, PPM and QOI finished with zero failures. A separate 1920×1080 frame scaled to 3840×2160. Checked clipboard contents and actual downloads for each gallery recipe. Both original release ZIPs still match their v0.1.0 checksums.

## Faithful artwork resizing
Added a Lanczos-3 resampler in Rattle, including width- or height-limited scaling and a focal crop for target aspect ratios. The signed separable filters widen for reductions and normalize each axis to preserve constant colors. On a local RGB test, 720 × 558 became 2048 × 1587. At exactly 3× the centered nearest samples reproduced every original pixel. Test artwork stays outside the repository.

## Shaped art exports
Added circle, ellipse, rounded rectangle, diamond and flat-top hexagon masks. Coverage uses an 8 × 8 grid on boundary pixels. The custom mask operation accepts matching grayscale, RGB or RGBA images. Transparency is multiplied by the existing alpha. Masked outputs are protected from an accidental conversion to opaque formats.

## Artwork skills and regression tests
Created and validated the rattle-upscale and rattle-art-cuts skills. The helper stages user files, dispatches CLI jobs and supports uneven grids. Reusing a temporary filename on the shared VM mount caused a write failure during a multi-output run. Distinct temporary result names fixed it. A fresh nine-file plan and cold-start reproduction succeeded. Tested the trigger paths through the installed skill links. All 444 direct CLI calls and the launcher integration passed locally, including reference convolution, exact centered 3× sampling, focal crops, five masks and uneven tiles. The conditional library and CLI checks completed against dependency contracts. Full native executable verification remains pending for 0.2.0-dev.

## Public art gallery · render inputs
Prepared a separate red panda illustration with image generation. Rattle downsampled it to the 600 × 400 RGB input shipped in the gallery. Ran scripts/art.py with the committed plan for all three upscales and six shaped exports. The 1800 × 1200 result returned Pixel Difference: 0 after centered nearest sampling back to 600 × 400. The two README details show the matching eye region using nearest-neighbor enlargement of the input and a crop of the 2K output. The private artwork and its exports are excluded.

## Public art gallery · site and skills
Added a before/after slider with three output choices and linked detail views. Six PNG cuts show their source rectangles and copyable commands. The new skills page covers setup, runtime requirements, prompts, custom templates, plans, grids and removal. Switched new installations to the user-level .agents/skills folder. The skill instructions also resolve existing .codex/skills links. The installer passed repeated setup, collision and removal checks under an isolated HOME.

## Public art gallery · checks
Reproduced the gallery plan and both README detail views with Rattle and compared every decoded pixel. Verified all six alpha ranges and the 3× round trip. Tested the documented install and removal in an isolated home, including the real CLI info command. The Pages build checked seven HTML pages. Browser checks covered three scales, three viewpoints, six shapes, the original filters, prompt copying and PNG downloads. Viewport widths ranged from 320 to 1260 px. The 0.1.0 tag and archives are unchanged.

## Local clarity experiment
Compared multiscale sharpening, a smoothed guide and directional sharpening on the same enlarged patches. The directional variant estimates contrast across an edge while suppressing variation along it. Added an optional --clarity stage after resizing. Lanczos-3 and the older --detail operation keep their existing behavior.

## Local clarity checks
All 458 direct CLI calls passed on the development build under QEMU. The 48 artwork checks include 14 new calls. On the synthetic grayscale ramp, the 10–90% transition measured 4.71 pixels before filtering, 4.11 at strength 40 and 3.78 at 75. These numbers describe one test edge. The gallery outputs still match. The library and CLI source checks passed against dependency contracts. A full executable verdict for this revision is pending. The local viewer compares matched Lanczos-3 outputs at the same scale. No private artwork is in the tracked files.

## Local neural super-resolution
Implemented 4× SRVGGNetCompact inference in Rattle for RGB images. The optional helper checks pinned upstream files and extracts weight tensors without running pickle. Weights and personal images are excluded from the repository. Compared the general, weak-denoising and animation checkpoints on matched patches. The skill keeps conventional resizing as the faithful option.

## Super-resolution validation
The development CLI passed 463 direct calls under QEMU including a synthetic convolution and shuffle test. The nine gallery exports and two README crops still match. Three optional model checks on a seeded 9 × 7 RGB array matched the float64 reference in all 3,024 output channel samples per model. The two Bazel source-check targets passed against dependency contracts. No linked safety verdict or image quality theorem is claimed. Verified 48 combinations in the offline comparison viewer and matched the helper's 2048-pixel export byte for byte to the two-step CLI result.

## Neural comparison gallery
Rendered the gallery's 600 × 400 RGB source through the general and weak Real-ESRGAN checkpoints and reduced the 4× results to 2048 × 1365. Added matching eye and compass crops, full PNG downloads, a side-by-side view and a slider. The skill guide covers installation, named models, offline setup and comparison prompts. Re-ran tests/gallery.py --neural on the prepared Linux VM and matched both full renders and all six crops.

## Neural gallery validation
Checked 84 layout, output, region and viewport combinations at widths of 320, 390, 820 and 1250 pixels. Inspected both slider endpoints. Verified the four copy actions, the guide anchor, skill links in a temporary home, clean model preparation, cached hashes and a byte-identical general model export. The published files exclude private inputs, checkpoints and executables.
