"""Time Rattle stages in-process. Measure peak RSS around the full CLI invocation."""
import hashlib
import json
import os
import platform
import shlex
import statistics
import subprocess
import tempfile
from pathlib import Path

bin_cmd = shlex.split(os.environ.get("RIMG", "bazel-bin/cli/rimg"))
rounds = int(os.environ.get("ROUNDS", 3))
assert rounds >= 3
dest = Path(__file__).with_name("results.json")
results = {
    "os": platform.platform(), "python": platform.python_version(),
    "cpu": os.environ.get("BENCH_CPU", platform.machine()),
    "memory_kib": int(Path('/proc/meminfo').read_text().split()[1]),
    "engine": os.environ.get("BENCH_ENGINE", "native Linux x86-64"),
    "compiler": "Rattle 3237c1496 -O3", "threads": 1,
    "build": os.environ.get("BENCH_BUILD","Bazel cli:rimg"),
    "sha256": hashlib.sha256(Path(bin_cmd[-1]).read_bytes()).hexdigest(),
    "rounds": rounds, "measurements": [],
}
with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    ppm, png = root/'source.ppm', root/'source.png'
    for w,h in [(512,512),(1920,1080),(3840,2160)]:
        shape = f'{w}x{h}'
        row = bytes([i % 256 for i in range(w*3)])
        ppm.write_bytes(f'P6\n{w} {h}\n255\n'.encode()+row*h)
        subprocess.run([*bin_cmd,ppm,png],check=True)
        for label, args in [('grayscale','--grayscale'),('invert','--invert'),
                            ('resize',f'--resize {w//2}x{h//2}'),('rotate','--rotate 90'),
                            ('blur','--blur 3'),('pixelate','--pixelate 12'),
                            ('encode',''),('decode','')]:
            samples = []
            stage = label if label in ('encode','decode') else 'transform'
            for _ in range(rounds):
                source = png if label == 'decode' else ppm
                output = root/('out.png' if label == 'encode' else 'out.raw')
                cmd = ['/usr/bin/time','-f','%M',*bin_cmd,source,output,*args.split(),'--timings']
                run = subprocess.run(cmd,check=True,capture_output=True,text=True)
                ns = list(map(int,run.stdout.split()[1:]))
                sample = dict(zip(['read','decode','transform','encode','write'],ns,strict=True))
                sample['peak_kib'] = int(run.stderr.strip())
                samples.append(sample)
            ns = statistics.median(s[stage] for s in samples)
            record = dict(shape=shape,op=label,stage=stage,samples_ns=samples,
                          median_ms=round(ns/1e6,3),mp_s=round(w*h*1000/ns,3),
                          median_peak_kib=statistics.median(s['peak_kib'] for s in samples))
            results['measurements'].append(record)
            print(shape,label,record['median_ms'],flush=True)
            dest.write_text(json.dumps(results,indent=2)+'\n')
