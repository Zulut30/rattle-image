#!/usr/bin/env python3
"""Build numeric data for the fixed Rattle networks. No user images are read."""
import argparse
import hashlib
from pathlib import Path
import struct
import urllib.request
import zlib

import numpy as np
import onnx
from onnx import helper, numpy_helper
import onnxsim

ROOT = Path(__file__).resolve().parents[1]
OCR = "https://www.modelscope.cn/models/RapidAI/RapidOCR/resolve/v3.10.0/onnx/"
MODELS = {
    "face": ("https://media.githubusercontent.com/media/opencv/opencv_zoo/main/models/face_detection_yunet/face_detection_yunet_2023mar.onnx",
             "8f2383e4dd3cfbb4553ea8718107fc0423210dc964f9f4280604804ed2552fa4", 640, 9),
    "cut": ("https://github.com/danielgatis/rembg/releases/download/v0.0.0/u2netp.onnx",
            "309c8469258dda742793dce0ebea8e6dd393174f89934733ecc8b14c76f4ddd8", 320, 1),
    "ch": (OCR+"PP-OCRv4/det/ch_PP-OCRv4_det_mobile.onnx",
           "d2a7720d45a54257208b1e13e36a8479894cb74155a5efe29462512d42f49da9", 640, 1),
    "latin5": (OCR+"PP-OCRv5/rec/latin_PP-OCRv5_rec_mobile.onnx",
               "b20bd37c168a570f583afbc8cd7925603890efbcdc000a59e22c269d160b5f5a", 48, 1),
    "cyrillic5": (OCR+"PP-OCRv5/rec/cyrillic_PP-OCRv5_rec_mobile.onnx",
                  "90f761b4bfcce0c8c561c0cb5c887b0971d3ec01c32164bdf7374a35b0982711", 48, 1),
    "detail": ("https://github.com/danielgatis/rembg/releases/download/v0.0.0/isnet-general-use.onnx",
               "60920e99c45464f2ba57bee2ad08c919a52bbf852739e96947fbb4358c0d964a", 1024, 1),
}
# Operations and fixed arguments mirror src/vision/network.rt.
PACKED = {
    "face": "b531eb146ea82f2d1ee7301f3b0685fee4e3c5310cad41f51c544d66c039bde8",
    "cut": "0a8f6111fe8c36e88a2b7d96b27e0d0f54791cc7d58cf45b14f15374dcecc041",
    "ch": "ea128aa723651d752e3c82aa9d20f2fd7e5d9ac1507e4d25429d0d91d77dd09e",
    "latin5": "ee4867781740fbf5a67e01a499507be5eb1bef0ca4b521573738c01575aec792",
    "cyrillic5": "5e8d503037c7ae610bd6887e375b4ef3360c629b175ac62a86a147da73080e23",
    "detail": "681d177f18389fc26d3b8c98678c1cfee78f09939781e8272c815ef8012690c3",
}
OPS = ("Input Weights Conv ConvTranspose Relu Sigmoid HardSigmoid HardSwish Clip "
       "MaxPool AveragePool Resize Concat Add Mul Sub Div Pow Sqrt ReduceMean "
       "Transpose Reshape Slice Gemm MatMul Softmax").split()

def words(*items):
    return struct.pack("<%dI" % len(items), *items)

def lower(graph, outputs):
    shapes = {v.name: tuple(d.dim_value for d in v.type.tensor_type.shape.dim)
              for v in [*graph.input, *graph.output, *graph.value_info]}
    const = {v.name:numpy_helper.to_array(v) for v in graph.initializer}
    producers = {}
    for node in graph.node:
        if node.op_type == "Constant":
            const[node.output[0]] = numpy_helper.to_array(node.attribute[0].t)
        else:
            producers[node.output[0]] = node
    shapes.update({k:v.shape for k,v in const.items()})
    code = []
    idx = {graph.input[0].name:0}

    def emit(name):
        if name in idx:
            return idx[name]
        args, inputs, raw = [], [], b""
        shape = shapes[name]
        length = int(np.prod(shape))
        if name in const:
            op = "Weights"
            raw = const[name].astype("<f4").tobytes()
        else:
            node = producers[name]
            op = node.op_type
            att = {a.name:helper.get_attribute_value(a) for a in node.attribute}
            names = list(node.input)
            a = shapes[names[0]]
            inputs = names[:1]
            if op in ("Conv","ConvTranspose"):
                inputs = names
                sy,sx = att["strides"]
                ky,kx = att["kernel_shape"]
                dy,dx = att["dilations"]
                py,px,_,_ = att["pads"]
                groups = att.get("group",1)
                args = [*a[1:],*shape[1:],ky,kx,sy,sx,dy,dx,py,px,groups]
                if op=="ConvTranspose":
                    assert (ky,kx,sy,sx,py,px,groups)==(2,2,2,2,0,0,1)
            elif op=="HardSigmoid":
                assert att["beta"]==0.5
                args = [round(1/att["alpha"])]
            elif op=="Clip":
                assert const[names[1]].item()==0 and const[names[2]].item()==6
            elif op in ("MaxPool","AveragePool"):
                assert att["kernel_shape"]==att["strides"] and att["strides"] in ([2,2],[3,2])
                args = [*a[2:],*shape[2:]]
            elif op=="Resize":
                args = [*a[2:],*shape[2:],int(att["mode"]==b"linear")]
            elif op=="Concat":
                assert att["axis"]==1 and shape[0]==1
                inputs=names
            elif op in ("Add","Mul","Sub","Div"):
                inputs=names
                # Express broadcasting as contiguous repeated blocks.
                for key in names:
                    dims = (1,)*(len(shape)-len(shapes[key]))+shapes[key]
                    used = [i for i,x in enumerate(dims) if x>1]
                    repeat = int(np.prod(shape[used[-1]+1:])) if used else 1
                    if used:
                        assert dims[used[0]:used[-1]+1]==shape[used[0]:used[-1]+1], (op,shape,dims)
                    args.append(repeat)
            elif op=="Pow":
                assert const[names[1]].item()==2
            elif op in ("GlobalAveragePool","ReduceMean"):
                args = [int(np.prod(a))//length]
                assert op=="GlobalAveragePool" or att["axes"]==[-1]
                op="ReduceMean"
            elif op=="Transpose":
                for i in att["perm"]:
                    args += [a[i],int(np.prod(a[i+1:]))]
            elif op=="Slice":
                assert const[names[3]].item()==0 and const[names[4]].item()==1
                args=[const[names[1]].item()*length]
            elif op=="Squeeze":
                op="Reshape"
            elif op in ("Gemm","MatMul"):
                inputs=names
                assert not att.get("transA") and not att.get("transB")
                args=[a[-2],a[-1],shape[-1]]
            elif op=="Softmax":
                assert att["axis"] in (-1,len(a)-1)
                args=[a[-1]]
            elif op not in ("Relu","Sigmoid","Reshape","Sqrt","HardSwish"):
                raise ValueError(op)
        deps=[emit(key) for key in inputs]
        code.append((OPS.index(op),length,deps,args,raw))
        idx[name]=len(code)
        return len(code)

    targets=[emit(t.name) for t in graph.output[:outputs]]
    last={}
    for i,(_,_,deps,_,_) in enumerate(code,1):
        for j in deps:
            last[j]=i
    result=bytearray(words(len(code),len(targets),*targets))
    for i,(tag,length,deps,args,raw) in enumerate(code,1):
        dead=sorted({n for n in deps if last[n]==i and n not in targets})
        result.extend(words(tag,length,len(deps),len(args),len(dead),*deps,*args,*dead))
        result.extend(raw)
    return result

def convert(name, data):
    _,checksum,h,outputs=MODELS[name]
    if hashlib.sha256(data).hexdigest()!=checksum:
        raise ValueError(f"{name}: unexpected model digest")
    source=onnx.load_model_from_string(data)
    alphabet = b""
    if h==48:
        chars=next(p.value for p in source.metadata_props if p.key=="character").splitlines()
        alphabet=("\n".join(chars+[" "])).encode("utf-8")
    shape=[1,3,h,320 if h==48 else h]
    model,ok=onnxsim.simplify(source, check_n=0, overwrite_input_shapes={source.graph.input[0].name:shape})
    if not ok:
        raise ValueError("Model simplification failed")
    payload=words(list(MODELS).index(name)+1,len(alphabet))+alphabet+lower(model.graph,outputs)
    return b"RIM1"+words(zlib.crc32(payload))+payload

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source",type=Path,help="Directory of already downloaded ONNX weights")
    parser.add_argument("--dest",type=Path,default=ROOT/".cache/vision")
    group=parser.add_mutually_exclusive_group()
    group.add_argument("--model",choices=MODELS)
    group.add_argument("--light",action="store_true",help="Skip the larger 1024 px cutout model")
    args=parser.parse_args()
    args.dest.mkdir(exist_ok=True,parents=True)
    for name in ([args.model] if args.model else MODELS):
        if args.light and name=="detail":
            continue
        url=MODELS[name][0]
        if args.source:
            data=(args.source/(name+".onnx")).read_bytes()
        else:
            with urllib.request.urlopen(url,timeout=120) as conn:
                data=conn.read((192 if name=="detail" else 32)*1024*1024)
        blob=convert(name,data)
        if hashlib.sha256(blob).hexdigest()!=PACKED[name]:
            raise ValueError(f"{name}: packed data differs, check pinned converter versions")
        path=args.dest/(name+".rim")
        temp=path.with_suffix(".rim.tmp")
        temp.write_bytes(blob)
        temp.replace(path)
        print(name,len(blob),hashlib.sha256(blob).hexdigest(),flush=True)

if __name__=="__main__":
    main()
