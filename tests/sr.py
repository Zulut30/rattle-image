"""Optional float64 reference for the prepared SRVGG models on synthetic samples."""
import argparse
from pathlib import Path
import tempfile

import numpy as np

from check import run


def reference(samples, weights, depth):
    h,w,_ = samples.shape
    values = np.pad(samples.astype(np.float64)/255,((depth,depth),(depth,depth),(0,0)),mode='edge')
    params = np.fromfile(weights,offset=8,dtype='<f4').astype(np.float64)
    for i in range(depth):
        out = 48 if i == depth-1 else 64
        count = values.shape[2]*9*out
        kernel = params[:count].reshape(out,-1)
        patches = np.lib.stride_tricks.sliding_window_view(values,(3,3),axis=(0,1))
        result = patches.reshape(-1,kernel.shape[1]) @ kernel.T + params[count:count+out]
        values = result.reshape(patches.shape[0],patches.shape[1],out)
        params = params[count+out:]
        if i != depth-1:
            values = np.where(values<0,values*params[:out],values)
            params = params[out:]
    assert len(params) == 0
    residual = values.reshape(h,w,3,4,4).transpose(0,3,1,4,2).reshape(h*4,w*4,3)
    return np.clip(np.rint(samples.repeat(4,0).repeat(4,1)+255*residual),0,255)


def verify(name):
    model = Path('.cache')/f'sr-{name}.bin'
    w,h = 9,7
    samples = np.random.default_rng(715).integers(0,256,(h,w,3),dtype=np.uint8)
    # Keep paths relative to the checkout so the same test works in Colima.
    with tempfile.TemporaryDirectory(dir='.cache') as tmp:
        folder = Path(tmp).resolve().relative_to(Path.cwd())
        src,dst = folder/'in.rgb',folder/'out.rgb'
        src.write_bytes(samples.tobytes())
        run(src,dst,'--raw',f'{w}x{h}x3','--sr4x',model)
        actual = np.fromfile(dst,np.uint8).astype(int).reshape(h*4,w*4,3)
    expected = reference(samples,model,18 if name=='anime' else 34)
    diff = abs(actual-expected)
    print(name,'max absolute error',diff.max(),'different',np.count_nonzero(diff),'of',diff.size)
    assert diff.max() <= 1


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('models',nargs='+',choices=['general','weak','anime'])
    for model in parser.parse_args().models:
        verify(model)
