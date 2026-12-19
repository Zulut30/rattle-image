# Performance notebook

Run `RIMG=dist/rimg ROUNDS=3 python3 benchmarks/run.py` from the project root on Linux with GNU time. For a different build, set BENCH_BUILD, BENCH_CPU and BENCH_ENGINE to describe it. Each sample starts a new process. Timings use Rattle's monotonic clock and exclude process startup. The five stages are read, decode, transform (including option dispatch), encode and write. The measured median selects one stage. Throughput uses input pixels, including for resize. Peak KiB is the whole-process high-water mark from GNU time, including the input and output buffers and, on QEMU runs, emulation. RSS is not scoped to the selected stage.

The [72 native samples](results.json) were collected in the [Linux job](https://github.com/Zulut30/rattle-image/actions/runs/50530592454) on an AMD EPYC 7763 host, Ubuntu 24.04, four virtual CPUs and about 15.6 GiB of RAM. The executable uses one processing thread and Rattle development mode with -O3. The fixture repeats a deterministic RGB byte ramp per row. It compresses easily. The PNG decoder receives the encoder's output. No warmup or statistical outlier exclusion. Timing precision and shared host load vary. The [earlier QEMU measurements](emulated.json) use the same executable hash on Apple M4 with concurrent build load. Keep the two environments separate.

| Operation | 512² ms | 1080p ms | 4K ms |
|---|---:|---:|---:|
| Grayscale | 1.404 | 11.051 | 44.184 |
| Invert | 0.453 | 3.640 | 14.498 |
| Bilinear half-size | 1.691 | 13.216 | 52.365 |
| Rotate 90° | 1.031 | 8.195 | 47.344 |
| Box blur r=3 | 4.093 | 31.941 | 127.324 |
| Pixelate 12 | 1.060 | 8.404 | 33.249 |
| PNG encode | 4.053 | 29.984 | 119.815 |
| PNG decode | 2.509 | 19.919 | 80.963 |

A multi-library speed comparison needs a shared native host, equal thread counts, comparable quality settings and matching kernels. Pillow served as an independent correctness reference. Rust Image and Sharp were not timed.
