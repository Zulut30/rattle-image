# Rattle Media for Codex

Use `$rattle-media` to prepare a folder of covers, extract captions, cut out a subject or shrink PNG files. The skill shows previews and takes corrections in the same Codex thread. Originals stay in place. Use a private output folder outside the input directory.

[Interactive examples](https://zulut30.github.io/rattle-image/#media) · [Skill instructions](../skills/rattle-media/SKILL.md)

## Install

Use a checkout containing [the skill](../skills/rattle-media/SKILL.md) and [build the matching CLI](BUILD.md). The v0.1.0 preview predates these commands. From the repository root with Python 3.12+ and a working `dist/rimg` or `RIMG` setting, run

```sh
python3 scripts/install-skills.py
python3 scripts/art.py assets/gallery/art/panda.png
python3 scripts/studio.py optimize assets/gallery/art output/optimized
```

The installer links all three skills into `~/.agents/skills`. If you already use `~/.codex/skills`, add `--directory "$HOME/.codex/skills"` and keep a single installation. Reload Codex if the new entry is missing. Keep the checkout in place. [Removal and troubleshooting](SKILLS.md#troubleshooting-and-removal).

For OCR, automatic cutouts, inspection and covers, prepare the six pinned networks once. Downloading weights contacts the upstream hosts. No user images are read during setup.

```sh
python3 -m venv .cache/weights-tools
.cache/weights-tools/bin/python -m pip install -r scripts/requirements-vision.txt
.cache/weights-tools/bin/python scripts/prepare-vision.py
python3 scripts/studio.py inspect assets/gallery/art/panda.png output/inspection
```

To use pre-downloaded originals, append `--source /path/to/weights` to the preparation command. The directory must contain `face.onnx`, `cut.onnx`, `ch.onnx`, `latin5.onnx`, `cyrillic5.onnx` and `detail.onnx`. See [model sources and digests](../scripts/prepare-vision.py) and [notices](../NOTICE.md). A mismatched digest stops preparation. The converter fixes tensor shapes, packs weights and writes about 201 MB under `.cache/vision`. For a smaller installation use `--light` (25 MB, skips the detailed cutout network). For an existing installation, run `.cache/weights-tools/bin/python scripts/prepare-vision.py --model detail` to add just the 176 MB model. The same option works for a cutout-only installation. Only use these trusted files. Python handles setup, job orchestration, reports and the optional external API. Local inference, masking, layout, compositing and codecs run in [Rattle](../src/vision.rt).

Inputs are regular files up to 80 MiB. Use non-interlaced, 8-bit grayscale, RGB or RGBA PNG, binary PGM or PPM, or QOI. Maximum size is 16,384 px per side and 16,777,216 pixels overall. Folder jobs inspect the top level and skip unsupported extensions. Use a separate input per reviewed correction. A failed file or preset does not cancel the remaining jobs.

## Ask Codex

```text
$rattle-media Cut out each character in inbox with --subject detail --proof.
Keep fur, hair and clothing. Show the unedited results on dark and light backgrounds.
```

```text
$rattle-media Optimize a copy of inbox for the web. Use --web --protect-text.
Keep captions lossless and report the size before and after each conversion.
```

```text
$rattle-media Read all captions from inbox and export CSV with source coordinates.
Show the uncertain words and compare the numbers against the originals.
```

```text
$rattle-media Make all seven covers plus a 512 × 512 tile from art.png.
Keep every inscription. Show anything hard to read here. Keep processing local.
```

```text
$rattle-media Move the focus to 38%, 34% for Shorts only. Keep the rest.
Show a new preview and check the title against the frame.
```

## Read text and locate subjects

```sh
python3 scripts/studio.py inspect art.png output/scan
python3 scripts/studio.py ocr inbox output/text
python3 scripts/studio.py ocr art.png output/one --format all
python3 scripts/studio.py ocr line.png output/line --line --script cyrillic
python3 scripts/studio.py ocr art.png output/revised --correct '2=Łowca' --correct '3=Маг 20 HP' --format all
```

One input prints its text. A folder produces UTF-8 CSV. Use `--format txt|csv|json|all` for additional files. CSV quotes potential spreadsheet formulas with an apostrophe. TXT and JSON preserve literal text. Corrections use one-based line numbers from the same single image, mode and script setting. JSON retains the machine reading as `original_text` and marks the edit. Confidence describes the model output. Corrections change the transcript only.

Inspection returns face, salient foreground and text boxes in source pixels as [left, top, right, bottom], with the last two coordinates excluded. The preferred focus is the highest area-weighted face, then a foreground region, then the center. Foreground regions describe saliency and carry no object class or identity.

Automatic OCR tries Latin and Cyrillic readers for Russian, English and other languages using those scripts. Choose `--script latin` or `--script cyrillic` for ambiguous lines. The detector sees a 640 px canvas. The recognizers have 40 time steps per region. They read the first 128 regions, keeping extra boxes for review. Crop dense screenshots or long lines into smaller pieces. Tiny, slanted, decorative or mixed-script labels can be missed or read incorrectly even at high confidence. Compare against the original before publication.

## Cutouts and layers

```sh
python3 scripts/studio.py cut assets/gallery/art/panda.png output/detail --subject detail --proof
python3 scripts/studio.py cut art.png output/cut --trim --pad 32 \
  --outline 4,255,190,20,255 --glow 16,255,115,25,220
python3 scripts/studio.py cut art.png output/manual --mask matte.png
python3 scripts/art.py background.png output/composite.png --at 80,36 subject.png --frame frame.png
```

The default `--subject auto` selects `detail` when `detail.rim` is installed. It falls back to `whole` on a light installation. Choose `--subject detail` explicitly to require the larger network. Its 1024 × 1024 IS-Net pass is followed by local color-guided [edge refinement](../src/vision/edges.rt) at the source dimensions. Rattle removes small detached fragments, suppresses uncertain regions along the frame, preserves thin connected strands and reduces color spill on partial edges. On cluttered borders it also checks whether nearby colors recur on the confidently detected subject. This can recover parts of clothing or limbs, but similar colors can leave background fringes. The model runs locally on CPU and can take over a minute per image under emulation. `--subject whole` combines two 320 px saliency passes. `--subject salient` uses only the first pass.

`--proof` adds two solid-background previews to `cut.png` and `mask.png`. Check both for fine strands and halos. The task report lists the actual paths, selected model and `reused_mask`. Repeat a job in the same private output directory to reuse the automatic mask for padding, frames, outline or glow. Reuse depends on the source bytes, model setting, refinement version and mask checksum. A manual `--mask` bypasses reuse. Effects never change the cached mask.

[Inspect the unedited masks](https://zulut30.github.io/rattle-image/?media=compare#media). On this illustration, the first pass selects the head and clasp. The wider view includes the torso and scarf and picks up some rocks. The [detail result](https://zulut30.github.io/rattle-image/?media=edit#media) removes these rocks automatically. Low contrast, transparent objects, separate accessories, very thin hairs and subjects cut by the frame can still be difficult. No model can recover areas hidden behind other objects.

For optional manual edits to a two-pass mask, use at least three vertices separated by semicolons. The example below removes one patch in the lower right.

```sh
python3 scripts/studio.py cut assets/gallery/art/panda.png output/subject --subject whole
python3 scripts/studio.py cut assets/gallery/art/panda.png output/reviewed \
  --mask output/subject/panda.png/mask.png \
  --drop-poly '311,353;333,353;361,344;414,355;444,363;596,367;600,400;325,400;318,378'
```

For one source with an automatic or grayscale mask, repeat `--keep-poly` to fill missing areas or `--drop-poly` to clear them. Fills run first. Keep edits in the original coordinate system, before trimming or padding. The [gallery script](../scripts/render-media.sh) uses polygons only for the decorative frame.

The automatic cutout includes a grayscale mask at the original size. Inspect hair, clothing and fine details. Saliency can select only part of a character. A manual mask must match the source dimensions. RGBA uses its alpha channel and grayscale or RGB uses luminance. Manual masks work offline without weights. Add padding before effects to leave room. Each effect takes a radius of 1–256 pixels followed by red, green, blue and opacity in 0–255.

Layers use source-over alpha. `--overlay FILE` starts at the top left. `--at X,Y FILE` places the full layer at the specified offset. `--replace-at X,Y FILE` copies all channels including transparent pixels. A frame must match the final dimensions. Use RGBA PNG with transparent openings.

## Covers and review

| Preset | Output pixels |
| --- | --- |
| article | 1200 × 630 |
| youtube | 1280 × 720 |
| telegram | 1280 × 720 |
| square | 1080 × 1080 |
| portrait | 1080 × 1350 |
| shorts | 1080 × 1920 |
| thumb | 400 × 225 |

These sizes are editable project defaults. An omitted size selection runs all seven. A custom size alone runs only that size. Save a profile to a new path and reuse it across folders.

```sh
python3 scripts/studio.py covers art.png output/set --preset all --size tile=512x512 \
  --save-profile covers.json --focus 40,30 --focus-for shorts=62,28
python3 scripts/studio.py covers inbox output/batch --profile covers.json --frame-for shorts=frame.png
python3 scripts/studio.py covers art.png output/set --preset shorts --focus-for shorts=36,32
```

Focus coordinates are percentages from the top left. The complete input is kept if any text was detected. Otherwise a crop centered near the focus fills the target. Use `--keep-all` to preserve an entire illustration and preview the extra canvas. For one reviewed source, `--safe X,Y,W,H` permits a tighter crop around the given rectangle. Add `--protect X,Y,W,H` for each missed inscription. Rectangles use original pixels. A detected or manually protected label crossing a crop or touching an opaque part of a frame blocks export. Use `--false-text N` only after visually confirming detection N is artwork. `--no-text` rejects remaining text detections.

The default preview width is 360 px and the minimum label box height is 12 px at display size. Tune with `--view-width` and `--min-text`. Low recognition confidence, unreadable labels or a missing extension go to `review`. Review happens before any paid submission. Use the printed report to find the current preview, detail crops, reason and ID. Show them in Codex. After explicit acceptance of a readability warning, repeat the same command with `--approve ID`. Approval cannot bypass a clipped or obscured label. Changing the source, layout or frame changes the ID.

Only `ready` files are completed exports. Check them against the source before posting. Reruns can reuse matching exports, keep changed files under distinct names and print the latest report path. Exit code 2 reports failed tasks. A completed run can still contain pending reviews.

## Local canvas extension

```sh
python3 scripts/studio.py covers art.png output/wide --size backdrop=800x400 --keep-all --focus 50,50 --blur-fill
```

[Compare the empty margins and the filled canvas](https://zulut30.github.io/rattle-image/?media=expand#media). This offline option fills the margins with a darkened, blurred duplicate and restores the fitted image exactly. It does not generate new scene details. It is mutually exclusive with `--extend`.

## Paid outpainting

The default is local only. For automatic extension, use [FLUX Outpainting](https://docs.bfl.ai/flux_tools/flux_outpainting) in high mode **only** after approving the transfer of the resized reference to Black Forest Labs and choosing a spending limit. Check [current pricing](https://bfl.ai/pricing) and the account limits first. Set `BFL_API_KEY` privately in the process environment. Keep the project ledger private and outside version control.

```sh
python3 scripts/studio.py covers art.png output/set --preset shorts --keep-all \
  --extend --project "$MEDIA_LEDGER" --project-cents "$PROJECT_CAP" \
  --run-cents "$RUN_CAP" --rate-cents-per-mp "$MAX_RATE"
```

All amounts are positive integer US cents. Supply a conservative rate per megapixel including applicable fees. The helper requires at least 10 cents per MP. It reserves the rate times the target area rounded up to whole decimal megapixels. The ledger limits these estimates across runs using the same directory. It cannot see unrelated account traffic or a provider tariff change. Set a provider-side spending limit as well. The project cap is fixed on first use. A missing key, insufficient funds or unsupported canvas leaves a preview for review.

An acknowledged submission resumes polling by task ID. A lost submission response retains its reservation and blocks resubmission. Reconcile uncertain jobs with the provider before any further action. Reuse the same ledger to avoid paying twice. Cached results are checked by digest. Rattle restores and verifies the resized source rectangle before applying the frame. Check for seams and invented details in the new margins. The repository tests simulate transport and do not spend credits.

## Lossless PNG optimization

```sh
python3 scripts/studio.py optimize inbox output/smaller
```

This mode only accepts PNGs. Rattle tries multiple PNG filtering and compression settings, checks decoded pixel equality and keeps the original when it is smaller or tied. Pure PNG recompression preserves metadata, including profiles and text chunks. Other transforms create a new image and drop metadata. Do not rely on optimization to remove private metadata. The report lists input bytes, output bytes and actual savings per file. Already optimized files may save zero bytes.

### Transparent layers

```sh
python3 scripts/studio.py optimize frames output/frames --clear-hidden
```

This optional PNG mode tries clearing RGB where alpha is exactly zero. The encoder keeps this version only if it beats both the input and ordinary PNG optimization. It preserves alpha, every partially visible pixel and metadata. The report lists `cleared_pixels` and marks changed files as `lossless: false`. Use it for finished web graphics. Avoid it for editable layers or game textures that depend on transparent colors during filtering. A frame from the previous gallery shrank from 270,311 to 4,963 bytes because 102,570 fully transparent pixels contained unused RGB data. A PNG with clean transparent areas may gain nothing.

## Smaller web copies

```sh
python3 scripts/studio.py optimize inbox output/web --web
python3 scripts/studio.py optimize inbox output/labels --web --protect-text
python3 scripts/studio.py optimize inbox output/fixed --web --quality 92
```

This opt-in mode compares the best lossless PNG with a lossy baseline JPEG for plain opaque inputs. The [Rattle encoder](../codecs/src/jpeg.rt) preserves full chroma resolution. By default the encoder estimates quantization error in up to 4096 distributed blocks. It checks the average and worst sampled block to select quality 80, 84, 88 or 92. It also compares shared and separate Huffman tables at the same quality. Override this with `--quality` from 50 through 100. Even quality 100 can change samples. Files with transparency, metadata or no size benefit keep the PNG result. The report lists each codec, quality and byte count. Inspect thin colored text at the intended size. For small labels, icons, source archives or an exact pixel match, omit `--web`.

`--protect-text` adds a local detection pass with the `ch` model (`scripts/prepare-vision.py --model ch`). A single detected region keeps the entire image lossless, even when recognition would be uncertain. The report includes `protected_labels`. Detection can miss lettering. Use plain PNG optimization for critical text.

[Compare web quality](https://zulut30.github.io/rattle-image/?media=detail#media) · [Web measurements](https://github.com/Zulut30/rattle-image/blob/main/assets/gallery/media/compression.json) · [Lossless measurements](https://github.com/Zulut30/rattle-image/blob/main/assets/gallery/media/lossless.json)

The published figures use the 12 PNGs directly under `assets/gallery/art` and eight under `assets/gallery/art/sr`. Run each folder once per mode into separate output directories and sum the reported bytes. PSNR in the sample report uses the mean squared error of all decoded 8-bit RGB samples and a peak of 255. This number alone does not establish text readability.
