# API and arithmetic

Depend on the Bazel library `//:raster` and optionally `//codecs`. The external Rattle module is fixed in MODULE.bazel. The working [example](../examples/src/main.rt) tests the API. Read [the CLI guide](CLI.md) for all parameter ranges.

```rattle
#![dialect(Rust)]
use raster::{Image, Sampling, Tone};

fn preview(bytes: &[u8]) -> Result<Vec<u8>, raster::Error> {
    let source = codecs::png::decode(bytes)?;
    let mut image = source.resize(800, 600, Sampling::Bilinear)?;
    image.tone(Tone::Grayscale)?;
    image.tone(Tone::Contrast(120))?;
    codecs::png::encode(&image)
}
```

The .rt modules use the compiler's checked-operator dialect. [Kernels](../kernels/src/lib.rt) use plain Rattle and total contracts. All code runs through Rattle's own front end, standard library and backend. No Rust image implementation or foreign pixel calls.

- `Image::new(w,h,c)` zero-fills, including alpha. `Image::solid(w,h,c,color)` repeats a color. `Image::from_bytes` moves in the exact-length vector. `width`, `height`, `channels`, `bytes` borrow and `into_bytes` transfers ownership. `clone` makes an independent copy.
- `Color` is [R,G,B,A]. `get(x,y)` returns an optional Pixel with position and color. `set(pixel)` returns a result. Gray is expanded equally to RGB. Missing alpha is 255. `difference` compares identical layouts.
- `tone`, `flip(horizontal)`, `pixelate` and `convert` mutate. `resize`, `fit(w,h,enlarge)`, `rotate`, `crop`, `pad(n,color)`, `blur`, `edges(sharpen)`, `rgb_shift`, `ascii` and `permute(reverse)` return a fresh image. Errors are static strings. Stages only allocate when needed for layout, spatial access or an independent result.

## Cleanup and enlargement

```rattle
fn catalog(input: &Image) -> Result<Image, raster::Error> {
    let object = input.cutout(12)?.trim(0)?.pad(6,[0;4])?;
    let mut large = object.upscale(3)?;
    large.detail(40)?;
    Ok(large)
}
```

- [Cleanup](../src/cleanup.rt) includes `shave(left,top,right,bottom)`, `trim(tolerance)` and `cutout(tolerance)`. All return fresh images. Cutout produces RGBA and uses a byte mask plus a stack of 32-bit indices. Each candidate enters the stack at most once. Trim uses the bounds of all visible pixels that differ from the selected corner. Transparent pixels count as background for both. See the [CLI guide](CLI.md) for the tolerance rules.
- [`sr4x(weights: &[u8])`](../src/super_resolution.rt) returns a new RGB image at four times the width and height. Provide [prepared weights](CLI.md#optional-neural-upscaling). The implementation uses 18 or 34 valid 3×3 convolutions with per-channel PReLU between layers, a 4× pixel shuffle and a nearest-neighbor residual connection. It replicates the input edges across the receptive radius. This boundary convention can differ from other [SRVGGNetCompact](https://github.com/xinntao/Real-ESRGAN/blob/master/realesrgan/archs/srvgg_arch.py) implementations. Two adjacent feature maps can each require 256 bytes per padded input pixel.
- [`clarity(strength)`](../src/clarity.rt) accepts 0…100 and updates an image in place. It estimates edge direction from an alpha-weighted luminance guide, then limits the adjustment using nearby brightness and available RGB range. Each channel receives the same signed offset. Alpha and fully transparent pixels stay unchanged. The guide uses two bytes per pixel at nonzero strength.
- `detail(amount)` mutates visible RGB channels. Let S be the radius-one alpha-weighted box blur. The result is clamp(C + trunc((C−S) × amount / 100)). Alpha and fully transparent pixels stay unchanged.
- [Upscaling](../src/upscale.rt) returns a new image with the original channel count. `upscale_pixel(factor)` uses nearest neighbors. `upscale(factor)` uses a separable Catmull–Rom cubic with four replicated-edge samples on each axis. Both require a factor from 2 through 4 and validate the destination before allocating it.
- Sample center i maps to (i+½)/factor−½. With d = 2 × factor, integer weights on each axis sum to 2d³. Accumulate alpha and color times alpha in signed 64-bit integers, caching four horizontally filtered rows. Normalize color by the unrounded weighted alpha and alpha by the squared axis weight sum. Round to nearest with ties up and clamp to bytes. Return transparent black when the final alpha rounds to zero. Negative lobes can create slight halos near strong contrast.

## Framing and transparency

`Image::lanczos(w,h)`, `Image::long_edge(side)` and `Image::cover(w,h,fx,fy)` return new images. [Lanczos-3](../src/lanczos.rt) uses center-aligned sinc(x) × sinc(x/3) over a radius of three, widening the support on each shrinking axis. Out-of-bounds taps are excluded. Successive differences of the rounded cumulative weights sum to 2²⁰. A temporary row stores signed premultiplied color and alpha until the other axis completes. Color is interpolated on encoded values. Negative lobes can create ringing near sharp edges.

`Image::shape(Shape)` and `Image::mask(&template)` mutate in place and convert to RGBA. The [shape module](../src/shapes.rt) exports Circle, Ellipse, Rounded(radius), Diamond and Hexagon. For each covered pixel the old alpha is multiplied by the coverage fraction and rounded. Partially covered pixels keep their original straight color. Fully cut pixels are transparent black.

## Sample math

Work on encoded byte values. Clamp final color values to [0,255]. Integer division truncates toward zero unless rounding is specified. Round nonnegative ratios to nearest, ties up, by adding half the denominator before division. Alpha stays unchanged except where described. Intensity Y is round((299R+587G+114B)/1000).

| Operation | Per-channel calculation |
|---|---|
| Grayscale, invert | Y replicated, or 255−C |
| Brightness b | C+b |
| Contrast p | 128+trunc((C−128)p/100) |
| Saturation p | Y+trunc((C−Y)p/100) |
| Threshold t | 255 if Y≥t, else 0 |
| Sepia | Multiply RGB by rows (393,769,189), (349,686,168), (272,534,131), divide by 1000 and round |
| Opacity p | Convert to RGBA and replace A with round(Ap/100) |
| Posterize n | q=round(C(n−1)/255), then round(255q/(n−1)) |
| Duotone | round(((255−Y)lo+Yhi)/255). CLI endpoints #190f42 and #ff864a |
| Four greens | floor(Y/64) indexes #0f380f, #306230, #8bac0f, #9bbc0f |
| Dither | White when 32Y > 255(2B+1). B repeats the 4×4 matrix with rows 0 8 2 10, 12 4 14 6, 3 11 1 9, 15 7 13 5 |
| ASCII | Per 6×8 cell, floor(center Y/32) selects a 5×7 glyph. Foreground #ffd09c, background #14151e |

For nearest, sample floor((i+½)src/dst). Bilinear samples at (i+½)src/dst−½ with edge replication. Use products of the two axes' linear weights. Fit selects the limiting side, rounds the other and keeps at least one pixel. Equal sizes clone. Cropping translates by (x,y). Rotations send (x,y) to (h−1−y,x), (w−1−x,h−1−y) or (y,w−1−x). Reflections replace one coordinate i by n−1−i.

Bilinear, pixelation and blur average alpha using the sample weights and round. RGB is round(ΣwAC/ΣwA), black when the denominator vanishes. Square blocks and (2r+1)² box windows clip to the image. Blur keeps four sums per column and a running horizontal total. Block size one leaves hidden RGB intact.

Sobel uses the standard horizontal mask [−1 0 1, −2 0 2, −1 0 1] and its transpose on Y. Clamp |Gx|+|Gy|. Sharpen uses 5C−N−S−E−W. Borders replicate. Fully transparent neighbors use the center color. RGB shift reads red at x−n, blue at x+n, clamping indices and falling back to center for invisible samples. These artistic filters retain the center alpha and do not implement compositing.

The scramble reads from u=(x+13y²+73y+19) mod w, v=(y+7u²+151u+31) mod h. Restore first subtracts the vertical shift evaluated at x, then the horizontal shift evaluated at the recovered row. This is a visual permutation only.
