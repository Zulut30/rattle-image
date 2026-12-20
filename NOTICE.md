# Third-party notices

Rattle Image's original code and procedural artwork are MIT licensed. The author of the artwork grants use under the same terms. The compiler, its standard library, the AnTT checker and Rattle zlib come from [Anthropic's pinned repository](https://github.com/anthropics/rattle/tree/3237c1496bb7566637d2bacf51c67d8c984d4e56). See its [license](https://github.com/anthropics/rattle/blob/main/LICENSE) and [component notices](https://github.com/anthropics/rattle/blob/main/rattle/NOTICE). A binary distribution must include applicable upstream notices and licenses. The packaging script collects these for review. It does not redistribute the compiler. Neither surveyed third-party image codec is included. No affiliation with or endorsement by Anthropic is implied.

## Optional neural models

The neural gallery uses the general and weak-denoising checkpoints from [Real-ESRGAN](https://github.com/xinntao/Real-ESRGAN) by Xintao Wang and contributors. The Rattle implementation follows the [SRVGGNetCompact architecture](https://github.com/xinntao/Real-ESRGAN/blob/master/realesrgan/archs/srvgg_arch.py). The repository and demo contain rendered PNGs. The optional helper retrieves [model weights](https://github.com/xinntao/Real-ESRGAN/releases/tag/v0.2.5.0) directly from upstream and checks their hashes. No checkpoints are bundled.

## Optional vision weights

The [preparation script](scripts/prepare-vision.py) uses [OpenCV Zoo YuNet](https://github.com/opencv/opencv_zoo/tree/main/models/face_detection_yunet) for faces and [U²-NetP](https://github.com/xuebinqin/U-2-Net) from [rembg](https://github.com/danielgatis/rembg/releases/tag/v0.0.0) for salient foreground. Detailed cutouts use [IS-Net](https://github.com/xuebinqin/DIS) from the [rembg release](https://github.com/danielgatis/rembg/releases/tag/v0.0.0) (`isnet-general-use.onnx`). Text detection uses PP-OCRv4 and recognition uses the Latin and Cyrillic PP-OCRv5 readers from [PaddleOCR](https://github.com/PaddlePaddle/PaddleOCR), distributed in ONNX format by [RapidOCR](https://github.com/RapidAI/RapidOCR). Upstream terms apply to each model. Weights and converted packs are excluded from the repository. Review each upstream license before redistribution. The optional [FLUX Outpainting API](https://docs.bfl.ai/flux_tools/flux_outpainting) is provided separately by Black Forest Labs.

## Gallery fixtures

The face example uses the [NASA portrait of Eileen Collins distributed by scikit-image](https://scikit-image.org/docs/stable/api/skimage.data.html#skimage.data.astronaut). The source lists it as public domain. The portrait demonstrates face localization and automatic cutouts. The multilingual text sample is a synthetic test card. The overlay, frame and mask examples use the existing red panda illustration and the [Rattle rendering recipe](scripts/render-media.sh).
