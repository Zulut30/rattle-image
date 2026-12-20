# Third-party notices

Rattle Image's original code and procedural artwork are MIT licensed. The author of the artwork grants use under the same terms. The compiler, its standard library, the AnTT checker and Rattle zlib come from [Anthropic's pinned repository](https://github.com/anthropics/rattle/tree/3237c1496bb7566637d2bacf51c67d8c984d4e56). See its [license](https://github.com/anthropics/rattle/blob/main/LICENSE) and [component notices](https://github.com/anthropics/rattle/blob/main/rattle/NOTICE). A binary distribution must include applicable upstream notices and licenses. The packaging script collects these for review. It does not redistribute the compiler. Neither surveyed third-party image codec is included. No affiliation with or endorsement by Anthropic is implied.

## Optional neural models

The neural gallery uses the general and weak-denoising checkpoints from [Real-ESRGAN](https://github.com/xinntao/Real-ESRGAN) by Xintao Wang and contributors. The Rattle implementation follows the [SRVGGNetCompact architecture](https://github.com/xinntao/Real-ESRGAN/blob/master/realesrgan/archs/srvgg_arch.py). The repository and demo contain rendered PNGs. The optional helper retrieves [model weights](https://github.com/xinntao/Real-ESRGAN/releases/tag/v0.2.5.0) directly from upstream and checks their hashes. No checkpoints are bundled.
