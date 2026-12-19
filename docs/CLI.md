# rimg command reference

Run `rimg INPUT OUTPUT [operations...]` with regular files and UTF-8 paths. Use distinct files, including hard links and symlinks. Extensions are lowercase. Operations consume the preceding result in argument order. The CLI validates and encodes before opening the destination. It replaces existing output and a failed write can leave a partial file.

```sh
rimg info assets/gallery/summit.png
rimg assets/gallery/summit.png small.png --resize 480x270 --grayscale --contrast 120
rimg assets/gallery/harbor.png tiles.png --pixelate 12 --effect gameboy
rimg small.png edges.pgm --blur 2 --sobel
rimg assets/gallery/summit.png shuffled.png --scramble
rimg shuffled.png restored.png --restore
rimg verify assets/gallery/summit.png restored.png
rimg restored.png packed.rgba
rimg packed.rgba back.png --raw 640x360x4
rimg --version
rimg --help
```

| Argument | Behavior |
|---|---|
| `--raw WxHxC` | Required immediately after input/output paths for .raw, .rgb and .rgba inputs. For info it follows the single path. For verify both raw inputs must share this layout. |
| `--resize WxH`, `--nearest WxH` | Exact bilinear or nearest size. |
| `--fit WxH`, `--thumbnail WxH` | Preserve aspect ratio inside a box. Only fit enlarges. |
| `--crop X,Y,W,H`, `--pad N` | Strict top-left crop or equal border on all sides. Padding is black, transparent for RGBA. |
| `--rotate 90\|180\|270`, `--flip h\|v` | Clockwise turns, left-right or top-bottom reflection. |
| `--channels 1\|3\|4` | Change storage. RGB drops alpha without blending. |
| `--grayscale`, `--invert`, `--sepia` | Change color while retaining alpha. Grayscale keeps RGB storage, use --channels 1 for packed gray. |
| `--brightness N`, `--threshold N` | Signed offset −255…255, cutoff 0…255. |
| `--contrast N`, `--saturation N`, `--opacity N` | Percentages 0…400, 0…400 and 0…100. |
| `--posterize N` | 2…256 levels. |
| `--pixelate N`, `--blur N`, `--shift N` | Block side 1…16384, box radius 1…256, RGB separation offset 0…16384. |
| `--sobel`, `--sharpen` | Edge map or five-point sharpening. |
| `--effect ascii\|dither\|gameboy\|duotone` | Bitmap glyphs, ordered dots, four greens or purple to orange. |
| `--scramble`, `--restore` | One permutation or its inverse. Use identical dimensions, channels and lossless storage. |
| `--timings` | Print ns followed by read, decode, operations, encode and write times. |

Exit 0 means success. Exit 1 means unequal pixels of matching layout. Exit 2 covers incompatible layouts, input, arguments and I/O errors. An OS failure or runtime abort can terminate the process separately. Verification counts pixels differing in any channel, including RGB under zero alpha. It does not compare metadata.

## Codec policy

- RAW is tightly packed row-major gray, RGB or straight RGBA. Output .raw keeps channels. Output .rgb and .rgba convert.
- P5 and P6 accept one binary raster, maxval 255 and header comments between numbers. Output .pgm uses luma and .ppm RGB. Both discard alpha.
- PNG supports 8-bit grayscale, RGB and straight RGBA. Non-interlaced, standard zlib stream, contiguous IDAT, all five row filters, CRC and exact length checks. The encoder uses Sub and level 4. No PLTE, tRNS, APNG, grayscale-alpha, color management or metadata preservation. Unknown ancillary chunks are skipped. This is a subset reader, not a conformance checker.
- QOI reads all six chunk types. The writer emits run, index and literal forms only, with the sRGB flag. It rejects gray input until converted. Channel and color space headers are interpreted as layout and advisory color information respectively.
- Maximum file input is 80 MiB, each side 1…16384 and at most 16,777,216 pixels. Peak memory can exceed the 64 MiB limit on a single packed raster. Use trusted fixtures.
