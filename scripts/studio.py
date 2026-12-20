#!/usr/bin/env python3
"""Stage trusted local jobs for Codex. All pixel work and inference run in rimg."""
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile

from art import ROOT, runtime, stage
from outpaint import Deferred, Ledger

PRESETS = dict(article="1200x630",youtube="1280x720",telegram="1280x720",
               square="1080x1080",portrait="1080x1350",shorts="1080x1920",thumb="400x225")
MODELS = ".cache/vision"
EXTENSIONS = {".png",".ppm",".pgm",".qoi"}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def json_bytes(data):
    return (json.dumps(data,ensure_ascii=False,indent=2,sort_keys=True)+"\n").encode()


def save(path,data):
    """Reuse identical outputs. Keep prior versions if inputs or settings change."""
    path.parent.mkdir(parents=True,exist_ok=True)
    for candidate in (path,path.with_stem(path.stem+"-"+digest(data)[:12])):
        if candidate.is_symlink():
            raise ValueError(f"Refusing output symlink {candidate}")
        if candidate.exists():
            if candidate.read_bytes()==data:
                return candidate
            continue
        with candidate.open("xb") as f:
            f.write(data)
        return candidate
    raise ValueError("Output name collision")


def mapping(entries):
    items={}
    for entry in entries:
        name,sep,value=entry.partition("=")
        if not sep or not value or not re.fullmatch(r"[a-z0-9][a-z0-9_-]{0,48}",name):
            raise ValueError("Expected name=value with a simple lowercase name")
        items[name]=value
    return items


def sizes(args):
    chosen={}
    if args.profile:
        config=json.loads(args.profile.read_text(encoding="utf-8"))
        if not isinstance(config,dict):
            raise ValueError("A preset profile must be a JSON object")
        chosen.update(mapping([f"{k}={v}" for k,v in config.items()]))
    for name in args.preset or ([] if chosen or args.size else ["all"]):
        chosen.update(PRESETS if name=="all" else {name:PRESETS[name]})
    chosen.update(mapping(args.size))
    for label,value in chosen.items():
        if not re.fullmatch(r"[1-9]\d{0,4}x[1-9]\d{0,4}",value):
            raise ValueError(f"Bad size for {label}")
        w,h=map(int,value.split("x"))
        if max(w,h)>16384 or w*h>16777216:
            raise ValueError(f"Size outside rimg limits for {label}")
    return chosen


def parse_analysis(lines):
    result={"face":[],"object":[],"text":[],"focus":"50,50"}
    for line in lines.split("\n"):
        if not line:
            continue
        kind,*fields=line.split("\t")
        if kind=="size":
            result["size"]="x".join(fields)
        elif kind=="focus":
            result["focus"]=",".join(fields)
        else:
            x,y,r,b,det,score,text=fields
            area=dict(box=list(map(int,(x,y,r,b))),confidence=int(det)/1000)
            if kind=="text":
                area.update(text=text,recognition=int(score)/1000,
                            review=not text.strip() or int(score)<900)
            result[kind].append(area)
    return result


def sheet_cell(s):
    # Quote spreadsheet formulas while leaving the exact original in JSON/TXT.
    return "'"+s if s.lstrip().startswith(("=","+","-","@")) else s


def correct_lines(analysis, entries):
    seen=set()
    for spec in entries:
        index,sep,value=spec.partition("=")
        if not sep or not index.isdecimal() or not value.strip() or "\n" in value or "\r" in value:
            raise ValueError("Expected --correct LINE=TEXT with one nonempty line")
        n=int(index)
        if n in seen or not 1<=n<=len(analysis["text"]):
            raise ValueError("Repeated or unknown OCR line number")
        seen.add(n)
        line=analysis["text"][n-1]
        line.update(original_text=line["text"],text=value,corrected=True,review=False)
    return analysis


def protect_labels(analysis,args):
    regions=analysis["text"]
    if args.false_text:
        if min(args.false_text)<1 or max(args.false_text)>len(regions):
            raise ValueError("Text detection index out of bounds")
        regions=[r for i,r in enumerate(regions,1) if i not in args.false_text]
    width,height=map(int,analysis["size"].split("x"))
    for spec in args.protect:
        if not re.fullmatch(r"\d+,\d+,\d+,\d+",spec):
            raise ValueError("Expected --protect X,Y,W,H")
        x,y,w,h=map(int,spec.split(","))
        if not w or not h or x+w>width or y+h>height:
            raise ValueError("Protected text rectangle outside the image")
        regions.append(dict(box=[x,y,x+w,y+h],manual=True,review=False,text=""))
    analysis["text"]=regions


def export_text(results,root,args):
    reports=[]
    if args.input.is_dir() or args.format in ("csv","all"):
        data=io.StringIO(newline="")
        writer=csv.writer(data)
        writer.writerow(["source","line","text","left","top","right","bottom","confidence","review",
                         "corrected","original_text"])
        for name,analysis in results.items():
            for i,line in enumerate(analysis["text"],1):
                writer.writerow([sheet_cell(name),i,sheet_cell(line["text"]),*line["box"],
                                 line["recognition"],line["review"],line.get("corrected",False),
                                 sheet_cell(line.get("original_text",""))])
        reports.append(str(save(root/"ocr.csv",data.getvalue().encode("utf-8-sig"))))
    if args.format in ("txt","all"):
        data="\n\n".join((name+"\n" if args.input.is_dir() else "")+
                         "\n".join(line["text"] for line in meta["text"]) for name,meta in results.items())
        reports.append(str(save(root/"ocr.txt",data.encode("utf-8"))))
    if args.format in ("json","all") or args.action=="inspect" or args.correct:
        reports.append(str(save(root/"analysis.json",json_bytes(results))))
    if not args.input.is_dir():
        for analysis in results.values():
            if args.action=="inspect":
                print(json.dumps(analysis,ensure_ascii=False))
            else:
                for line in analysis["text"]:
                    print(line["text"])
    return reports


class Job:
    def __init__(self,args,cmd,temp,source):
        self.args,self.command,self.temp=args,cmd,temp
        self.source=stage(source,temp,"source")
        self.name=source.name
        self.sha=digest((ROOT/self.source).read_bytes())
        self.base=args.output/source.name
        if self.base.is_symlink():
            raise ValueError("Use a fresh output directory")
        self.cache={}
        self.serial=0
        self.meta=None

    def call(self,*args):
        p=subprocess.run([*self.command,*args],cwd=ROOT,text=True,encoding="utf-8",capture_output=True)
        if p.returncode:
            raise ValueError(p.stderr.strip()[-450:] or f"rimg failed ({p.returncode})")
        return p.stdout

    def render(self,src,*flags):
        key=(src,*flags)
        if key not in self.cache:
            self.serial+=1
            path=str((self.temp/f"render-{self.serial}.png").relative_to(ROOT))
            self.call(src,path,*flags)
            self.cache[key]=path
        return self.cache[key]

    def analyze(self,mode,write_mask=False):
        extra=[]
        if write_mask:
            self.mask=str((self.temp/"mask.png").relative_to(ROOT))
            extra=["--mask-out",self.mask,"--subject",self.subject]
        self.meta=parse_analysis(self.call("analyze",self.source,MODELS,mode,
                                           "--script",self.args.script,*extra))
        return self.meta

    def optimize(self):
        before=(ROOT/self.source).read_bytes()
        if not self.source.endswith(".png"):
            raise ValueError("Lossless optimization expects PNG")
        protected=len(self.analyze("text")["text"]) if self.args.protect_text else 0
        cleared=0
        if self.args.clear_hidden and not protected:
            best=str((self.temp/"compact.png").relative_to(ROOT))
            result=self.call(self.source,best,"--optimize-alpha").strip()
            if not re.fullmatch(r"cleared [0-9]+",result):
                raise ValueError("Unexpected alpha optimizer result")
            cleared=int(result.split()[1])
        else:
            best=self.render(self.source,"--optimize")
        after=(ROOT/best).read_bytes()
        if len(after)>=len(before):
            after=before
        name=self.name
        codec="png"
        quality=self.args.quality
        if self.args.web and not protected:
            target=(self.temp/"web.jpg").relative_to(ROOT)
            status=self.call("web",self.source,str(target),str(quality or "auto")).strip()
            if status.startswith("jpeg "):
                status,value=status.split()
                quality=int(value)
            if status=="jpeg":
                jpeg=(ROOT/target).read_bytes()
                if len(jpeg)<len(after):
                    name=Path(name).with_suffix(".jpg").name
                    codec="jpeg"
                    after=jpeg
            elif status!="keep-png":
                raise ValueError("Unexpected web encoder result")
        path=save(self.args.output/"ready"/name,after)
        return dict(status="ready",file=str(path),before=len(before),after=len(after),
                    saved=len(before)-len(after),codec=codec,lossless=codec=="png" and not cleared,cleared_pixels=cleared,
                    quality=quality if codec=="jpeg" else None,protected_labels=protected)

    def cut(self):
        a=self.args
        reused=False
        self.subject=a.subject
        if self.subject=="auto":
            self.subject="detail" if (ROOT/MODELS/"detail.rim").is_file() else "whole"
        if a.mask:
            self.mask=stage(a.mask,self.temp,"manual-mask")
            if not self.mask.endswith(".png"):
                self.mask=self.render(self.mask)
        else:
            key=digest(json_bytes(["matte-v3.3",self.subject,self.sha]))
            entry=self.base/"jobs"/(key+".json")
            if entry.parent.is_symlink() or entry.is_symlink():
                raise ValueError("Refusing a symlink in the mask cache")
            if entry.is_file() and entry.stat().st_size<=1024:
                try:
                    record=json.loads(entry.read_text(encoding="utf-8"))
                except ValueError:
                    record=None
                name=record.get("mask") if isinstance(record,dict) else None
                if isinstance(name,str) and re.fullmatch(r"mask(?:-[0-9a-f]{12})?\.png",name):
                    cached=self.base/name
                    if cached.is_file() and not cached.is_symlink():
                        candidate=stage(cached,self.temp,"cached-mask")
                        if digest((ROOT/candidate).read_bytes())==record.get("sha"):
                            self.mask=candidate
                            reused=True
            if not reused:
                self.analyze("objects",True)
                if not self.meta["object"]:
                    sample=save(self.base/"review"/"mask.png",(ROOT/self.mask).read_bytes())
                    return dict(status="review",reason="No confident subject detected.",preview=str(sample))
                data=(ROOT/self.mask).read_bytes()
                path=save(self.base/"mask.png",data)
                # Repair stale private metadata atomically. Keep previous images.
                entry.parent.mkdir(parents=True,exist_ok=True)
                with tempfile.TemporaryDirectory(dir=entry.parent) as work:
                    index=Path(work)/"mask.json"
                    index.write_bytes(json_bytes(dict(mask=path.name,sha=digest(data))))
                    index.replace(entry)
        edits=[]
        for color,polygons in (("255,255,255,255",a.keep_poly),("0,0,0,255",a.drop_poly)):
            for poly in polygons:
                edits.extend(["--paint",color+":"+poly])
        if edits:
            if a.mask and "channels=1 " not in self.call("info",self.mask):
                raise ValueError("Polygon edits require a grayscale or automatic mask")
            self.mask=self.render(self.mask,*edits)
        clean=not a.mask and self.subject=="detail"
        flags=["--clean-mask" if clean else "--mask",self.mask]
        if a.trim:
            flags+=["--trim","8"]
        if a.pad:
            flags+=["--pad",str(a.pad)]
        if a.outline:
            flags+=["--outline",a.outline]
        if a.glow:
            flags+=["--glow",a.glow]
        if a.frame:
            frame=stage(a.frame,self.temp,"frame")
            if "channels=4" not in self.call("info",frame):
                raise ValueError("A cutout frame requires RGBA")
            flags+=["--frame",frame]
        result=self.render(self.source,*flags,"--optimize")
        proofs=[]
        if a.proof:
            for name,color in (("dark","12,13,16"),("light","250,250,250")):
                preview=self.render(result,"--flatten",color)
                proofs.append(str(save(self.base/(name+".png"),(ROOT/preview).read_bytes())))
        return dict(status="ready",subject="manual" if a.mask else self.subject,
                    reused_mask=reused,proofs=proofs,
                    file=str(save(self.base/"cut.png",(ROOT/result).read_bytes())),
                    mask=str(save(self.base/"mask.png",(ROOT/self.mask).read_bytes())))

    def cover(self,label,dims,ledger):
        a=self.args
        tw,th=map(int,dims.split("x"))
        focus=a.focus_for.get(label,a.focus or self.meta["focus"])
        # A reviewed exception may crop extra space. Never clip a detected line.
        safe=a.safe or ("full" if a.keep_all or self.meta["text"] else "free")
        if a.no_text and self.meta["text"]:
            raise ValueError("--no-text conflicts with detected text; check the source")
        layout=self.call("layout",self.meta["size"],dims,focus,safe)
        x,y,cw,ch,dx,dy,w,h=map(int,layout.split())
        ref=self.render(self.source,"--crop",f"{x},{y},{cw},{ch}","--lanczos",f"{w}x{h}")
        needs_fill=(tw,th)!=(w,h)
        preview=self.render(ref,"--canvas",f"{tw},{th},{dx},{dy}") if needs_fill else ref
        risks=[]
        blockers=[]
        boxes=[]
        display=min(a.view_width,tw)
        for text in self.meta["text"]:
            left,top,right,bottom=text["box"]
            if left<x or top<y or right>x+cw or bottom>y+ch:
                blockers.append("Text crosses crop. Widen --safe or use full.")
                continue
            l=dx+(left-x)*w//cw
            t=dy+(top-y)*h//ch
            r=dx+((right-x)*w+cw-1)//cw
            b=dy+((bottom-y)*h+ch-1)//ch
            boxes.append(f"{l},{t},{r-l},{b-t}")
            if (b-t)*display<tw*a.min_text or text["review"]:
                risks.append(text)
        frame=a.frames.get(label,a.frame)
        frame_key=""
        if frame:
            frame=stage(Path(frame),self.temp,"frame-"+label)
            frame_key=digest((ROOT/frame).read_bytes())
            if self.call("frame-check",frame,dims,*boxes).strip()!="clear":
                blockers.append("Frame covers a detected label. Change the frame.")
            preview=self.render(preview,"--frame",frame)
        key=digest(json_bytes([self.sha,self.name,label,dims,focus,safe,layout,frame_key,a.blur_fill,
                               self.meta["text"],a.view_width,a.min_text]))[:16]
        result=dict(preset=label,size=dims,focus=focus,id=key,layout=list(map(int,layout.split())))
        index=self.base/"jobs"/(key+".json")
        if index.is_file():
            last=json.loads(index.read_text(encoding="utf-8"))
            path=self.base/"ready"/last["name"]
            if path.parent==self.base/"ready" and path.is_file() and digest(path.read_bytes())==last["digest"]:
                return dict(result,status="ready",file=str(path),reused=True)
        reasons=blockers[:]
        if risks and key not in a.approve:
            reasons.append("Check small or uncertain text before export")
        final=preview
        if not reasons and needs_fill:
            if a.blur_fill:
                background=self.render(self.source,"--cover",dims,"--blur","24","--blur","24","--brightness","-22")
                final=self.render(background,"--replace-at",f"{dx},{dy}",ref)
                center=self.render(final,"--crop",f"{dx},{dy},{w},{h}")
                self.call("verify",center,self.render(ref,"--channels","4"))
                if frame:
                    final=self.render(final,"--frame",frame)
            elif ledger is None:
                reasons.append("Needs outpainting. No paid request enabled.")
            else:
                try:
                    bg=ledger.expand((ROOT/ref).read_bytes(),tw,th,dx,dy)
                    background=stage(bg,self.temp,"background-"+label)
                    final=self.render(background,"--replace-at",f"{dx},{dy}",ref)
                    # Compare the decoded center before any frame and final encoding.
                    center=self.render(final,"--crop",f"{dx},{dy},{w},{h}")
                    expected=self.render(ref,"--channels","4")
                    self.call("verify",center,expected)
                    if frame:
                        final=self.render(final,"--frame",frame)
                except Deferred as exc:
                    reasons.append(str(exc))
        if reasons:
            review=self.base/"review"/key
            sample=save(review/"preview.png",(ROOT/preview).read_bytes())
            details=[]
            for no,text in enumerate(risks[:8]):
                l,t,r,b=text["box"]
                detail=self.render(self.source,"--crop",f"{l},{t},{r-l},{b-t}")
                details.append(str(save(review/f"detail-{no+1}.png",(ROOT/detail).read_bytes())))
            return dict(result,status="review",reason=reasons,preview=str(sample),details=details,
                        text=risks,needs_extension=needs_fill)
        optimized=self.render(final,"--optimize")
        best=(ROOT/optimized).read_bytes()
        path=save(self.base/"ready"/(label+".png"),best)
        save(index,json_bytes(dict(name=path.name,digest=digest(best))))
        return dict(result,status="ready",file=str(path),reused=False)


def parser():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("action",choices=("inspect","ocr","cut","covers","optimize"))
    p.add_argument("input",type=Path)
    p.add_argument("output",type=Path)
    p.add_argument("--format",choices=("auto","txt","csv","json","all"),default="auto")
    p.add_argument("--script",choices=("auto","latin","cyrillic"),default="auto")
    p.add_argument("--line",action="store_true",help="OCR a single already cropped text line")
    p.add_argument("--correct",action="append",default=[],metavar="LINE=TEXT",
                   help="Correct a visually checked OCR line in a single image, counted from one")
    p.add_argument("--mask",type=Path)
    p.add_argument("--subject",choices=("auto","detail","whole","salient"),default="auto",
                   help="Use the local 1024 px model when available, otherwise the two-pass model")
    p.add_argument("--keep-poly",action="append",default=[],help="Fill a mask polygon 'X,Y;X,Y;X,Y' in source pixels")
    p.add_argument("--drop-poly",action="append",default=[],help="Erase a mask polygon after filling")
    p.add_argument("--web",action="store_true",help="Allow lossy 4:4:4 JPEG for smaller opaque web exports")
    p.add_argument("--clear-hidden",action="store_true",help="Allow zeroing RGB under fully transparent pixels for smaller PNGs")
    p.add_argument("--protect-text",action="store_true",help="Use lossless PNG for any detected text in --web mode")
    p.add_argument("--proof",action="store_true",help="Render a cutout on both dark and light backgrounds")
    p.add_argument("--quality",type=int,help="JPEG quality for --web, 50 to 100 (default adaptive 80–92)")
    p.add_argument("--trim",action="store_true")
    p.add_argument("--pad",type=int)
    p.add_argument("--outline",help="radius,r,g,b,a")
    p.add_argument("--glow",help="radius,r,g,b,a")
    p.add_argument("--frame",type=Path)
    p.add_argument("--frame-for",action="append",default=[],metavar="NAME=PATH")
    p.add_argument("--preset",action="append",choices=["all",*PRESETS])
    p.add_argument("--size",action="append",default=[],metavar="NAME=WxH")
    p.add_argument("--profile",type=Path)
    p.add_argument("--save-profile",type=Path)
    p.add_argument("--focus",metavar="X,Y")
    p.add_argument("--focus-for",action="append",default=[],metavar="NAME=X,Y")
    safe=p.add_mutually_exclusive_group()
    safe.add_argument("--keep-all",action="store_true",help="Preserve the complete source even without text")
    safe.add_argument("--safe",metavar="X,Y,W,H",help="Reviewed bounds enclosing all text and subjects")
    safe.add_argument("--no-text",action="store_true",help="Reviewed text-free art. Permit focal cropping.")
    p.add_argument("--false-text",type=int,action="append",default=[],
                   help="One-based false positive from inspect, on a reviewed single source")
    p.add_argument("--protect",action="append",default=[],metavar="X,Y,W,H",
                   help="Protect a missed label in source pixels, repeat for each label")
    p.add_argument("--view-width",type=int,default=360)
    p.add_argument("--min-text",type=int,default=12)
    p.add_argument("--approve",action="append",default=[],metavar="REVIEW_ID")
    fills=p.add_mutually_exclusive_group()
    fills.add_argument("--extend",action="store_true",help="Enable paid external outpainting")
    fills.add_argument("--blur-fill",action="store_true",help="Fill margins locally with a blurred background")
    p.add_argument("--project",type=Path,help="Shared local ledger directory")
    for flag in ("project-cents","run-cents","rate-cents-per-mp"):
        p.add_argument("--"+flag,type=int,default=0)
    return p


def main():
    a=parser().parse_args()
    a.input=a.input.resolve()
    a.output=a.output.resolve()
    if not a.input.exists() or a.output==a.input or (a.input.is_dir() and a.output in a.input.parents):
        raise ValueError("Use an existing input and a distinct output directory")
    if min(a.view_width,a.min_text)<1:
        raise ValueError("Expected positive display width and minimum label height")
    if a.correct and (a.action not in ("ocr","inspect") or a.input.is_dir()):
        raise ValueError("Use --correct with ocr or inspect on a single image")
    if a.line and a.action!="ocr":
        raise ValueError("Use --line with ocr")
    if a.web and a.action!="optimize":
        raise ValueError("Use --web with optimize")
    if a.clear_hidden and a.action!="optimize":
        raise ValueError("Use --clear-hidden with optimize")
    if a.protect_text and not a.web:
        raise ValueError("Use --protect-text with optimize --web")
    if a.proof and a.action!="cut":
        raise ValueError("Use --proof with cut")
    if a.blur_fill and a.action!="covers":
        raise ValueError("Use --blur-fill with covers")
    if (a.drop_poly or a.keep_poly) and (a.action!="cut" or a.input.is_dir()):
        raise ValueError("Apply mask corrections to a single source with cut")
    if a.quality is not None and (not a.web or not 50<=a.quality<=100):
        raise ValueError("Use --quality 50..100 with --web")
    selected=sizes(a)
    a.focus_for=mapping(a.focus_for)
    a.frames=mapping(a.frame_for)
    if (set(a.focus_for)|set(a.frames))-set(selected):
        raise ValueError("Unknown format in override")
    if a.safe and not re.fullmatch(r"\d+,\d+,\d+,\d+",a.safe):
        raise ValueError("Expected a reviewed X,Y,W,H rectangle")
    if a.save_profile:
        with a.save_profile.open("xb") as file:
            file.write(json_bytes(selected))
    sources=[a.input]
    if a.input.is_dir():
        if a.false_text or a.safe or a.protect:
            raise ValueError("Reviewed text corrections require an individual source")
        sources=sorted(f for f in a.input.iterdir() if f.is_file() and not f.is_symlink()
                       and f.suffix.lower() in ({".png"} if a.action=="optimize" else EXTENSIONS))
    if not sources:
        raise ValueError("No compatible files")
    ledger=None
    if a.extend:
        if a.action!="covers" or not a.project or a.rate_cents_per_mp<10:
            raise ValueError("Outpainting requires covers, shared --project and a verified high-mode rate")
        ledger=Ledger(a.project,a.project_cents,a.run_cents,a.rate_cents_per_mp)
    root=ROOT/".cache"
    root.mkdir(exist_ok=True)
    tasks=[]
    results={}
    failures=(OSError,ValueError,subprocess.SubprocessError)
    with runtime() as cmd:
        for path in sources:
            try:
                with tempfile.TemporaryDirectory(dir=root,prefix="media-") as directory:
                    job=Job(a,cmd,Path(directory),path)
                    if a.action=="covers":
                        job.analyze("all")
                        protect_labels(job.meta,a)
                        for label,dims in selected.items():
                            try:
                                item=job.cover(label,dims,ledger)
                            except failures as exc:
                                item=dict(status="error",preset=label,reason=str(exc))
                            tasks.append(dict(source=path.name,**item))
                    elif a.action in ("ocr","inspect"):
                        mode="all" if a.action=="inspect" else ("line" if a.line else "ocr")
                        results[path.name]=correct_lines(job.analyze(mode),a.correct)
                    else:
                        item=job.cut() if a.action=="cut" else job.optimize()
                        tasks.append(dict(source=path.name,**item))
            except failures as exc:
                tasks.append(dict(source=path.name,status="error",reason=str(exc)))
    files=export_text(results,a.output,a) if results else []
    report=dict(tasks=tasks,reports=files,analyzed=len(results),savings_bytes=sum(t.get("saved",0) for t in tasks))
    if ledger:
        report["budget"]=ledger.summary()
        ledger.db.close()
    if tasks or files:
        status=save(a.output/"report.json",json_bytes(report))
        if a.action in ("ocr","inspect"):
            lines=[line for analysis in results.values() for line in analysis["text"]]
            print(status,file=sys.stderr)
            print(f"analyzed={len(results)} lines={len(lines)} needs_check={sum(l['review'] for l in lines)} "
                  f"corrected={sum(l.get('corrected',False) for l in lines)} errors={len(tasks)}",file=sys.stderr)
        else:
            print(status)
            print(" ".join(f"{key}={sum(t['status']==key for t in tasks)}" for key in ("ready","review","error")),
                  f"saved={report['savings_bytes']}")
    if any(t["status"]=="error" for t in tasks):
        for item in tasks:
            if item["status"]=="error":
                print(item["source"],item["reason"],file=sys.stderr)
        return 2
    return 0


if __name__=="__main__":
    try:
        sys.exit(main())
    except (ValueError,OSError) as exc:
        sys.exit(str(exc))
