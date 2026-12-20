#!/usr/bin/env python3
"""Prepare fixed Real-ESRGAN weights for the optional Rattle upscaler."""
import argparse
from hashlib import sha256
import io
from pathlib import Path
import pickletools
from urllib.request import urlopen
import zipfile

BASE = "https://github.com/xinntao/Real-ESRGAN/releases/download/v0.2.5.0/"
# Upstream basename, SHA-256, number of convolutions.
MODELS = {
    "general": ("realesr-general-x4v3",
                "8dc7edb9ac80ccdc30c3a5dca6616509367f05fbc184ad95b731f05bece96292",34),
    "weak": ("realesr-general-wdn-x4v3",
             "1641f8c4464b9f097c9fdda5589273713f67cf59f3d909e0bd688f0cee269dca",34),
    "anime": ("realesr-animevideov3",
              "b8a8376811077954d82ca3fcf476f1ac3da3e8a68a4f4d71363008000a18b75d",18),
}
PACKED_SHA256 = {
    "general": "d3af7f16cb00e5415db223374291f09b3bb7d0ae24d1824a7f9c2d06850db586",
    "weak": "22d442afcf05c792f44c12e045c5ab9f1e64392129b6ee16d5f7c85c904d800f",
    "anime": "2acc83c8a86d4b2793fe816eaa823007b0bf4a8572f70104544fe3ffdbd9dd1b",
}


def prepare(data, model):
    name,digest,depth = MODELS[model]
    if sha256(data).hexdigest() != digest:
        raise ValueError(f"Expected the pinned {name}.pth archive")
    # Read string tokens only. Never execute a checkpoint's pickle.
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        tokens = [s for op,s,_ in pickletools.genops(z.read("archive/data.pkl"))
                  if op.name == "BINUNICODE"]
        names = [s for s in tokens if s.endswith((".weight",".bias"))]
        ids = [s for s in tokens if s.isdecimal()]
        files = dict(zip(names,ids,strict=True))
        output = bytearray(b"RIMGSRA3" if depth == 18 else b"RIMGSRG3")
        for i in range(depth):
            inputs = 3 if i == 0 else 64
            outputs = 48 if i == depth-1 else 64
            fields = [(f"body.{2*i}.weight",9*inputs*outputs), (f"body.{2*i}.bias",outputs)]
            if i < depth-1:
                fields.append((f"body.{2*i+1}.weight",outputs))
            for key,count in fields:
                raw = z.read("archive/data/"+files.pop(key))
                if len(raw) != 4*count:
                    raise ValueError("Unexpected tensor size for "+key)
                output.extend(raw)
        if files:
            raise ValueError("Unexpected extra tensors")
    if sha256(output).hexdigest() != PACKED_SHA256[model]:
        raise ValueError("Packed tensors differ from the expected layout")
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive",nargs="?",type=Path,help="Use a local .pth instead of downloading")
    parser.add_argument("--model",choices=MODELS,default="general")
    args = parser.parse_args()
    target = Path(__file__).resolve().parents[1]/".cache"/f"sr-{args.model}.bin"
    if target.exists():
        if sha256(target.read_bytes()).hexdigest() != PACKED_SHA256[args.model]:
            parser.error(f"Existing file failed the checksum check. Move it aside and retry: {target}")
        if not args.archive:
            print(f"Verified cached weights: {target}")
            return
    if args.archive:
        data = args.archive.read_bytes()
    else:
        with urlopen(BASE+MODELS[args.model][0]+".pth",timeout=60) as response:
            data = response.read(6*1024*1024)
    weights = prepare(data,args.model)
    target.parent.mkdir(exist_ok=True)
    if target.exists() and target.read_bytes() == weights:
        print(f"Already prepared {target}")
        return
    with target.open("xb") as writer:
        writer.write(weights)
    print(f"Prepared {target} ({len(weights)} bytes)")


if __name__ == "__main__":
    main()
