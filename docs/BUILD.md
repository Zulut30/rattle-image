# Build and reproduce

## Native Linux x86-64-v3

Use a clean checkout in a path without spaces. The pinned preview needs AVX2, network access, GCC, GNU coreutils, Bash 4.4+, Rustup and Bazelisk as bazel. Use 32 GiB RAM for source bootstrap and allow several hours on a 12-core machine. Allow extra disk for the Bazel proof outputs. Start in the root of rattle-image. The language checkout is a sibling directory. Use a fresh sibling for this recipe.

```sh
git clone https://github.com/anthropics/rattle.git ../rattle
git -C ../rattle checkout --detach 3237c1496bb7566637d2bacf51c67d8c984d4e56
(cd ../rattle/antt && rustup target add x86_64-unknown-linux-musl && cargo build --locked --release -p antt)
(cd ../rattle/rattle && ./bootstrap.sh)
./scripts/dev.sh
./dist/rimg --version
./scripts/dev.sh example
./dist/example
```

The documented direct compiler path compiles upstream source crates, this library and the CLI at -O3. Like the upstream development build it uses `--unproved`. It cannot confer a safety verdict. Only use trusted files. This source recipe fetches no third-party compiler, object or proof archive. The upstream [source guide](https://github.com/anthropics/rattle/blob/main/rattle/README.md) explains the trust assumptions.

## Tests and checks

Use Python 3.12+ with Pillow for independent decoding. The local Linux run used Ubuntu's Pillow 10.2.0. The hosted Linux run used Pillow 12.2.0. The release art uses Pillow 12.2.0. To install the latter in an isolated environment, run the following.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install Pillow==12.2.0
RIMG=dist/rimg python tests/check.py
RIMG=dist/rimg python tests/vectors.py
RIMG=dist/rimg python tests/workflows.py
RIMG=dist/rimg python tests/art.py
RIMG=dist/rimg python tests/gallery.py
RIMG=dist/rimg python tests/media.py
python tests/skills.py
scripts/check-model.sh
python scripts/check-kernels.py --negative
bazel build //checks:libraries //checks:cli
```

The last two commands need Bazel 9.3.1. The kernel script requests the kernel development target to construct the checked logic and core contracts and then invokes the compiler's theorem and typing phases separately. AnTT checks the standalone project without cache. The libraries target requests the original Bazel theorem and typing actions for kernels, raster and codecs. The cli target also checks the CLI sources as a library. Both targets use dependency contracts. The project sets checked=off in .bazelrc to rebuild logic and proofs locally instead of accepting upstream prechecked outputs.

To reproduce the full dependency and executable checks, run the following commands. This path can take significantly longer. A missing verdict blocks a verified release.

```sh
bazel build //kernels //:raster //codecs //cli:rimg //examples:example
bazel-bin/examples/example
RIMG=bazel-bin/cli/rimg python tests/check.py
RIMG=bazel-bin/cli/rimg python tests/vectors.py
RIMG=bazel-bin/cli/rimg python tests/workflows.py
RIMG=bazel-bin/cli/rimg python tests/art.py
RIMG=bazel-bin/cli/rimg python tests/gallery.py
RIMG=bazel-bin/cli/rimg python tests/media.py
```

## Local Apple Silicon lab

The development host used a separate Colima profile with Ubuntu 24.04, six virtual CPUs, 8 GiB of RAM, a 16 GiB disk setting, and QEMU user mode 10.0.13 for the x86-64 executables. The Bazel launcher itself ran on arm64. Rosetta faulted on compiler startup. The profile does not change the default Docker context. Emulation is outside the upstream verification assumptions. Prefer native Linux for a release.

On the prepared machine, start the existing profile if stopped with `colima start rimg --activate=false`. From this checkout use `scripts/colima-run.sh info assets/gallery/summit.png`. The bridge uses the VM's Rosetta for `--sr4x` when available and QEMU otherwise. All paths are relative to the project. Set RIMG_VM_DIR to the VM's checkout parent when the mount differs. The profile, compiler, host environment and ELF are local build products outside the source distribution. To reproduce elsewhere use the native build or mount a prepared native Linux build into a dedicated Colima profile with qemu-x86_64-static installed. The [research log](RESEARCH.md) records how the local compiler was compared.

## Optional Codex skills

The [skill guide](SKILLS.md) covers installation, prompts, a grid example and removal. Once the local executable is ready, run

```sh
python3 scripts/install-skills.py
python3 scripts/art.py assets/gallery/art/panda.png
```

The helper uses dist/rimg by default. Set RIMG to override the executable command. On the prepared Apple Silicon setup it calls scripts/colima-run.sh, starting the existing profile if necessary and stopping it only when the helper started it. No VM or compiler is installed by the skills. See [artwork recipes](CLI.md).

## Art and Pages

```sh
python scripts/scenes.py
RIMG=dist/rimg python scripts/gallery.py
RIMG=dist/rimg python scripts/batch-gallery.py
python scripts/media.py
cd demo
npm ci --ignore-scripts
npm run build
python3 serve.py
```

The first command draws original pixel art from a fixed seed. The second runs the CLI for every plate and records the real comparisons. The third draws an original camera fixture and runs the three folder recipes through rimg. The fourth uses Pillow for composition and type and FFmpeg with libx264 for a silent 16-second film. It needs the generated .cache/frames folder. The original build used FFmpeg 9.0.2 with Arial Bold and Andale Mono on macOS. DejaVu Sans Bold and DejaVu Sans Mono are Linux fallbacks. Font and encoder versions affect presentation bytes. The browser uses pregenerated PNGs. The site can build directly from the tracked assets, without any native toolchain. Node 24.16.0 and TypeScript 5.9.3 were used. Serve demo/dist at localhost port 8787 or open its index.html. Set GITHUB_REPOSITORY to the real owner/name at build time for the project link. Otherwise the header links to the original project. Local builds do not deploy. The main branch deploys via GitHub Pages.

### Reproduce the art comparisons

The gallery uses a separate AI-generated red panda illustration reduced with Rattle to a 600 × 400 RGB input. All outputs come from that checked-in input. To reproduce the three upscales and six transparent cutouts in a fresh directory, run

```sh
python3 scripts/art.py assets/gallery/art/panda.png output/gallery --plan assets/gallery/art/plan.json
```

The README compares a 150 × 75 source region expanded with nearest neighbors to the corresponding 512 × 256 crop from the Lanczos-3 result. To reproduce the crops, use

```sh
python3 scripts/art.py assets/gallery/art/panda.png output/before.png --crop 150,100,150,75 --nearest 512x256
python3 scripts/art.py output/gallery/panda-2k.png output/after.png --crop 512,341,512,256
```

The [neural comparison](https://zulut30.github.io/rattle-image/#upscale) starts from that same image. Both models run at 4× before the 2K resize. From the root on native Linux, run

```sh
python3 scripts/prepare-sr.py --model general
python3 scripts/prepare-sr.py --model weak
python3 scripts/art.py assets/gallery/art/panda.png output/panda-general.png --sr4x .cache/sr-general.bin --long-edge 2048
python3 scripts/art.py assets/gallery/art/panda.png output/panda-weak.png --sr4x .cache/sr-weak.bin --long-edge 2048
RIMG=dist/rimg python3 tests/gallery.py --neural
```

The check regenerates both neural images and verifies the two 512 × 448 regions from all three 2K PNGs. The eye crop starts at (512, 310) and the compass at (400, 752). Without `--neural`, it verifies the crops from the checked-in full images without fetching weights.

## Optional vision reference check

The media regression suite exercises layers, lossless PNG, text protection, review IDs, budget reservations and simulated provider responses without model downloads. Follow [model preparation](MEDIA.md#install) for the numerical test. Retain the six original ONNX files in a private folder with the documented names.

```sh
.cache/weights-tools/bin/python -m pip install Pillow
RIMG=dist/rimg .cache/weights-tools/bin/python tests/vision.py --source /path/to/weights
```

The check compares Rattle output tensors with ONNX Runtime on seeded noise and rejects a corrupted copy of each packed model. It also checks the foreground, whiskers and two areas of surrounding scenery on both the original and 2K panda. The numeric comparison measures implementation agreement. Recognition quality requires visual checks on real images.

## Continuous integration

The hosted checks workflow validates documentation and builds a static review artifact with locked npm dependencies. Only the npm download cache is reused. The native workflow is a separate manual main-branch gate on a disposable self-hosted runner labelled rattle. See the [launch checklist](../marketing/launch-checklist.md) for provisioning. It rebuilds from source and checks the compiler digest before project compilation. The release job uses no prechecked proof caches or downloaded Rattle binaries. It requires the complete Bazel gate.

The separate [Linux experiment](https://github.com/Zulut30/rattle-image/actions/workflows/linux.yml) runs only on manual dispatch. The operator supplies the reviewed compiler digest from [the research notes](RESEARCH.md). The job requires two hash-pinned archives, byte-for-byte agreement and the expected compiler digest. It does not publish binaries or replace the source release gate.

## Local evidence

The 0.2.0-dev development CLI was tested with Ubuntu Python 3.12.3, Pillow 10.2.0 and QEMU 10.0.13. The main harness ran 283 CLI calls. An additional 49 calls covered fixed color, effect, geometry and alpha vectors, all five PNG predictors, one-byte IDAT fragments and independent coordinate enumeration including the permutation's exact order. An additional 78 calls covered batch filesystems, cleanup and integer scaling against an independent reference. The artwork suite added 53 direct calls, including a synthetic neural network, plus launcher integration for grid slicing, masks and plans. The preview build used Apple Silicon Node 24.16.0 with the npm lockfile. The exact benchmark binary digest is in benchmarks/results.json. The script scripts/package.py dist/rimg bundles a local development archive and checksum. Review the notices before redistribution.

For v0.1.0, a clean unpack of the source ZIP rebuilt the identical development ELF with the same compiler, sources and Linux environment. The [hosted native experiment](https://github.com/Zulut30/rattle-image/actions/runs/50530592454) completed the full Bazel dependency and executable checks and passed all 332 calls again on the checked build. Its pinned compiler is separate from the pending source bootstrap. The local 8 GiB VM ran short of memory during a cold upstream core theorem check and that run was stopped. The native source bootstrap has not been run here.

From a reviewed Git checkout, `python3 scripts/bundle.py` creates source and static site ZIPs and SHA256SUMS under the versioned directory inside dist. The script packages committed files from HEAD, rebuilds the site from the extracted archive in an isolated directory with locked npm dependencies and checks local links. SHA256SUMS covers only the two public ZIPs. Neither archive contains the language toolchain or a Rattle executable.
