"""Optional numeric regression against the original pinned ONNX models and character masks on gallery art."""
import argparse
import hashlib
from pathlib import Path
import runpy
import subprocess
import tempfile

import numpy as np
import onnxruntime as ort
from PIL import Image

from check import command, run


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True, help="Local directory of original ONNX files")
    args = parser.parse_args()
    definitions = runpy.run_path("scripts/prepare-vision.py")
    with tempfile.TemporaryDirectory(dir=".cache", prefix="net-") as directory:
        temp = Path(directory).relative_to(Path.cwd()) if Path(directory).is_absolute() else Path(directory)
        for kind, (name, (_, sha, height, count)) in enumerate(definitions["MODELS"].items(), 1):
            model = (args.source / (name + ".onnx")).read_bytes()
            packed = Path(".cache/vision") / (name + ".rim")
            assert hashlib.sha256(model).hexdigest() == sha
            assert hashlib.sha256(packed.read_bytes()).hexdigest() == definitions["PACKED"][name]
            session = ort.InferenceSession(model, providers=["CPUExecutionProvider"])
            shape = (1, 3, height, 320 if height == 48 else height)
            sample = np.random.default_rng(kind).integers(0, 256, shape, dtype="uint8")
            sample.tofile(temp / "input.raw")
            names = [out.name for out in session.get_outputs()[:count]]
            outputs = session.run(names, {session.get_inputs()[0].name: sample.astype("float32") / 255})
            expected = np.concatenate([out.ravel() for out in outputs[:count]])
            result = temp / (name + ".f32")
            run("net-test", packed, kind, temp / "input.raw", result)
            actual = np.fromfile(result, "<f4")
            assert np.isfinite(actual).all()
            error = np.max(np.abs(actual - expected))
            print(name, actual.size, "max absolute error", float(error), flush=True)
            np.testing.assert_allclose(actual, expected, atol=2e-5, rtol=2e-5, equal_nan=False)
            damaged = bytearray(packed.read_bytes())
            damaged[-1] ^= 1
            (temp / "damaged.rim").write_bytes(damaged)
            # Colima wraps nonzero guest exit codes. Check the actual diagnostic too.
            bad = subprocess.run([*command, "net-test", temp / "damaged.rim", str(kind),
                                  temp / "input.raw", temp / "bad.f32"], capture_output=True, timeout=30)
            assert bad.returncode and b"rimg: vision data mismatch" in bad.stderr, bad.stderr
            assert not (temp / "bad.f32").exists()
        # A head-only regression must fail even when numerical layer tests pass.
        source = "assets/gallery/art/panda.png"
        for mode in ("salient", "whole"):
            path = temp / (mode + ".png")
            run("analyze", source, ".cache/vision", "objects", "--mask-out", path, "--subject", mode)
            with Image.open(path) as mask:
                assert mask.mode == "L" and mask.size == (600,400)
                assert mask.getpixel((200,150)) > 200
                assert mask.getpixel((520,65)) < 10
                for xy in ((215,365), (390,282), (465,255)):
                    assert (mask.getpixel(xy) > 160) == (mode == "whole"), (mode,xy,mask.getpixel(xy))
        for name in ("panda", "panda-2k"):
            path = temp / (name + "-detail.png")
            run("analyze", f"assets/gallery/art/{name}.png", ".cache/vision", "objects",
                "--mask-out", path, "--subject", "detail")
            with Image.open(path) as mask:
                assert mask.mode == "L"
                k = mask.width / 600
                for x,y in ((200,150),(215,365),(390,282),(465,255)):
                    assert mask.getpixel((int(x*k),int(y*k))) >= 240
                def region(box):
                    return np.asarray(mask.crop(tuple(int(i*k) for i in box)))
                # Isolated areas of rock below the scarf and the left shoulder.
                for box in ((330,367,440,392),(15,384,120,398)):
                    assert region(box).max() == 0, (name,box)
                # Several fine whiskers extend beyond the right cheek.
                whiskers = region((340,150,376,227))
                assert (whiskers > 100).mean() > 0.035
                assert ((whiskers > 0) & (whiskers < 255)).mean() > 0.035
        print("Panda face, torso, scarf, whiskers and background checks passed.")


if __name__ == "__main__":
    main()
