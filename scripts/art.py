#!/usr/bin/env python3
"""Stage local files for rimg. All decoding, pixel operations and encoding run in Rattle."""
import argparse
from contextlib import contextmanager
import json
import os
from pathlib import Path
import re
import shlex
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]


@contextmanager
def runtime():
    if os.environ.get("RIMG"):
        yield shlex.split(os.environ["RIMG"])
        return
    if not (ROOT/"dist/rimg").is_file():
        raise ValueError("Build dist/rimg or set RIMG to the path of an existing rimg.")
    if sys.platform != "darwin":
        yield [str(ROOT/"dist/rimg")]
        return
    profile = os.getenv("RIMG_PROFILE", "rimg")
    status = subprocess.run(["colima","status","-p",profile], cwd="/", capture_output=True)
    if status.returncode:
        if not (Path.home()/".colima"/profile/"colima.yaml").is_file():
            raise ValueError("No prepared Colima profile. See docs/BUILD.md or supply RIMG.")
        subprocess.run(["colima","start",profile,"--activate=false"], cwd="/", check=True)
    try:
        yield [str(ROOT/"scripts/colima-run.sh")]
    finally:
        if status.returncode:
            subprocess.run(["colima","stop",profile], cwd="/", check=True)


def stage(path, temp, name, weights=False):
    suffix = path.suffix.lower()
    if weights:
        if suffix != ".bin" or path.stat().st_size not in (2485704,4853192):
            raise ValueError("Expected a .bin from scripts/prepare-sr.py")
    elif suffix not in {".png",".pgm",".ppm",".qoi"}:
        raise ValueError(f"Expected PNG, PGM, PPM or QOI: {path}")
    if not path.is_file() or path.stat().st_size > 80*1024*1024:
        raise ValueError(f"Expected a regular file up to 80 MiB: {path}")
    local = temp/(name+suffix)
    shutil.copyfile(path,local)
    return str(local.relative_to(ROOT))


def tile_plan(grid, width, height):
    match = re.fullmatch(r"([0-9]+)x([0-9]+)",grid)
    if not match:
        raise ValueError("Use --grid COLUMNSxROWS")
    cols,rows = map(int,match.groups())
    if not (1 <= cols <= width and 1 <= rows <= height):
        raise ValueError("Each tile must contain at least one pixel")
    for y in range(rows):
        t,b = y*height//rows,(y+1)*height//rows
        for x in range(cols):
            l,r = x*width//cols,(x+1)*width//cols
            yield (f"row-{y+1:03d}-col-{x+1:03d}.png",["--crop",f"{l},{t},{r-l},{b-t}"])


def read_plan(path):
    def reject_duplicates(pairs):
        if len({key.casefold() for key,_ in pairs}) != len(pairs):
            raise ValueError("Repeated output name")
        return dict(pairs)
    plan = json.loads(path.read_text(),object_pairs_hook=reject_duplicates)
    if not isinstance(plan,dict) or not plan:
        raise ValueError("Expected a nonempty JSON object of output names and operation lists")
    for name,ops in plan.items():
        if Path(name).name != name or not name.endswith(".png"):
            raise ValueError("Each output must be a simple .png filename")
        if not isinstance(ops,list) or not all(isinstance(x,str) for x in ops):
            raise ValueError("Operations must be arrays of separate argument strings")
    return plan.items()


def export(args, command, temp):
    def run(*words):
        return subprocess.check_output([*command,*words],cwd=ROOT,text=True).strip()

    source = stage(args.input,temp,"source")
    dest,ops = args.output,args.ops
    if dest is None:
        print(run("info",source))
        return
    base = Path.cwd()
    if ops[:1] in (["--grid"],["--plan"]):
        if len(ops) != 2:
            raise ValueError("Use --plan FILE.json or --grid COLUMNSxROWS")
        if ops[0] == "--grid":
            w,h = map(int,run("info",source).split()[0].split("x"))
            jobs = tile_plan(ops[1],w,h)
        else:
            path = Path(ops[1])
            jobs = read_plan(path)
            base = path.parent
    else:
        if dest.suffix.lower() != ".png":
            raise ValueError("Choose a .png output or supply a directory and --plan or --grid")
        jobs = [(dest.name,ops)]
        dest = dest.parent
    for index,(name,flags) in enumerate(jobs):
        target = dest/name
        if os.path.lexists(target):
            raise FileExistsError(f"Output already exists: {target}")
        flags = list(flags)
        for i,op in enumerate(flags):
            if op in ("--at","--replace-at"):
                if i+2 >= len(flags):
                    raise ValueError(f"Missing position or file for {op}")
                flags[i+2] = stage(base/flags[i+2],temp,f"arg-{index}-{i}")
            if op in ("--mask","--clean-mask","--refine-mask","--sr4x","--frame","--overlay"):
                if i+1 == len(flags):
                    raise ValueError(f"Missing path for {op}")
                flags[i+1] = stage(base/flags[i+1],temp,f"arg-{index}-{i}",weights=op=="--sr4x")
        # A shared VM mount may retain a stale directory entry after host unlink.
        rendered = temp/f"result-{index}.png"
        run(source,str(rendered.relative_to(ROOT)),*flags)
        dest.mkdir(exist_ok=True,parents=True)
        with rendered.open("rb") as src, target.open("xb") as dst:
            shutil.copyfileobj(src,dst)
        rendered.unlink()
        print(target,flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input",type=Path)
    parser.add_argument("output",type=Path,nargs="?",help="PNG path or directory. Omit for image info.")
    parser.add_argument("ops",nargs=argparse.REMAINDER,help="rimg flags, --plan FILE.json or --grid COLSxROWS")
    args = parser.parse_args()
    cache = ROOT/".cache"
    cache.mkdir(exist_ok=True)
    with runtime() as command, tempfile.TemporaryDirectory(dir=cache,prefix="art-") as temp:
        export(args,command,Path(temp))


if __name__ == "__main__":
    try:
        main()
    except (ValueError,OSError,subprocess.CalledProcessError) as error:
        sys.exit(f"art: {error}")
