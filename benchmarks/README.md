# Performance notebook

Run `RIMG=dist/rimg ROUNDS=3 python3 benchmarks/run.py` from the project root on Linux with GNU time. For a different build, set BENCH_BUILD, BENCH_CPU and BENCH_ENGINE to describe it. Each sample starts a new process. Timings use Rattle's monotonic clock and exclude process startup. The five stages are read, decode, transform (including option dispatch), encode and write. The measured median selects one stage. Throughput uses input pixels, including for resize. Peak KiB is the whole-process high-water mark from GNU time, including emulation, input and output buffers. RSS is not scoped to the selected stage.

The [raw observations](results.json) are 72 runs of an -O3 development executable, one processing thread, Apple M4 host with 16 GiB, six-vCPU Linux VM with 8 GiB, QEMU 10.0.13. Other builds used the VM concurrently. The fixture repeats a deterministic RGB byte ramp per row. It compresses easily. The PNG decoder receives the encoder's output. No warmup or statistical outlier exclusion. Timing precision varies. These measurements are for reproducing this experiment only.

| Operation | 512² ms | 1080p ms | 4K ms |
|---|---:|---:|---:|
| Grayscale | 13.275 | 114.185 | 445.242 |
| Invert | 2.309 | 17.959 | 69.015 |
| Bilinear half-size | 15.902 | 116.708 | 840.252 |
| Rotate 90° | 8.241 | 73.553 | 563.51 |
| Box blur r=3 | 35.420 | 259.009 | 1093.905 |
| Pixelate 12 | 9.396 | 68.815 | 268.476 |
| PNG encode | 25.358 | 114.789 | 505.860 |
| PNG decode | 23.910 | 137.309 | 1189.537 |

A multi-library speed comparison needs a shared native host, equal thread counts, comparable quality settings and matching kernels. Pillow was an independent correctness oracle. Rust Image and Sharp were not timed.
