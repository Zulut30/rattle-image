"""Black-box Rattle pixel tests plus a simulated transport, never a paid request."""
from concurrent.futures import ThreadPoolExecutor
import csv
import io
import json
import os
import random
from pathlib import Path
import sys
import tempfile
from unittest.mock import patch

from PIL import Image
from PIL.PngImagePlugin import PngInfo
from check import command, run, exact

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
import outpaint
import studio


def layers(base):
    src=base/"sprite.png"
    out=base/"out.png"
    layer=base/"layer.png"
    art=Image.new("RGBA",(17,13),(32,64,200,140))
    top=Image.new("RGBA",(2,3),(227,156,3,111))
    top.save(layer)
    art.save(src)
    run(src,out,"--at","4,7",layer,"--optimize")
    expected=art.copy()
    expected.alpha_composite(top,(4,7))
    exact(Image.open(out),expected)
    top.putpixel((1,1),(190,18,77,0))
    top.save(layer)
    run(src,out,"--replace-at","4,7",layer)
    expected=art.copy()
    expected.paste(top,(4,7))
    exact(Image.open(out),expected)
    run(src,out,"--replace-at","16,4",layer,status=2)
    run(src,out,"--at","16,4",layer,status=2)
    run(src,out,"--frame",layer,status=2)
    run(src,out,"--outline","12,300,0,0,15",status=2)
    run(src,out,"--glow","0,100,0,0,40",status=2)
    run(src,out,"--canvas","30,20,7,5")
    assert Image.open(out).getpixel((7,5))==art.getpixel((0,0))
    assert Image.open(out).getpixel((6,5))[3]==0
    run(src,out,"--canvas","30,20,30,0",status=2)
    art=Image.new("RGBA",(31,31),(0,0,0,0))
    art.putpixel((15,15),(35,80,170,255))
    art.putpixel((4,4),(12,32,1,1))
    art.save(src)
    run(src,out,"--outline","2,220,90,4,255")
    with Image.open(out) as rendered:
        assert rendered.getpixel((15,15))==(35,80,170,255)
        assert rendered.getpixel((17,15))==(220,90,4,255)
        assert rendered.getpixel((18,15))[3]==0
        assert rendered.getpixel((5,4))[3]==0
    run(src,out,"--glow","4,0,200,150,255")
    with Image.open(out) as glow:
        assert glow.getpixel((15,15))==art.getpixel((15,15))
        assert glow.getpixel((16,15))[3]>glow.getpixel((26,15))[3]
    assert run("frame-check",src,"31x31","1,1,2,2").strip()==b"clear"
    assert run("frame-check",src,"31x31","15,15,1,1").strip()==b"obstructed"
    run("frame-check",src,"31x31","30,30,2,2",status=2)
    run(src,out,"--frame",src)
    for mode in ("L","RGB","RGBA"):
        art=Image.new(mode,(127,73))
        art.putpixel((3,4),{"L":90,"RGB":(44,40,0),"RGBA":(44,40,0,0)}[mode])
        art.save(src)
        run(src,layer)
        run(src,out,"--optimize")
        exact(Image.open(out),art)
        assert out.stat().st_size<=layer.stat().st_size
    run(src,base/"bad.qoi","--optimize",status=2)
    meta=PngInfo()
    meta.add_text("Caption","Урон 22")
    art.save(src,compress_level=0,pnginfo=meta,dpi=(144,144),icc_profile=b"test profile")
    run(src,out,"--optimize")
    assert out.stat().st_size<src.stat().st_size
    with Image.open(src) as orig, Image.open(out) as rendered:
        exact(rendered,orig)
        assert orig.info==rendered.info and rendered.info["Caption"]=="Урон 22"
    directory=base/"batch"
    directory.mkdir()
    top.save(directory/"alpha.png")
    run("batch",directory,base/"done","--format","png","--optimize")
    exact(Image.open(base/"done/alpha.png"),top)


def transparent_exports(base):
    src=base/"hidden.png"
    out=base/"small.png"
    image=Image.frombytes("RGB",(96,72),random.Random(42).randbytes(96*72*3))
    image.putalpha(0)
    for x,a in enumerate((1,21,128,254,255)):
        image.putpixel((x,3),(20,31,44,a))
    meta=PngInfo()
    meta.add_text("Caption","Keep me")
    image.save(src,pnginfo=meta,dpi=(144,144))
    run(src,out,"--optimize")
    exact(Image.open(out),image)
    result=run(src,out,"--optimize-alpha").strip()
    assert result==b"cleared 6907" and out.stat().st_size<src.stat().st_size//10
    with Image.open(out) as rendered:
        assert rendered.info==Image.open(src).info
        for input_pixel,output_pixel in zip(image.getdata(),rendered.getdata()):
            assert output_pixel==(input_pixel if input_pixel[3] else (0,0,0,0))
    assert run(out,base/"again.png","--optimize-alpha").strip()==b"cleared 0"
    args=studio.parser().parse_args(["optimize",str(src),str(base/"reduced"),"--web","--clear-hidden"])
    with tempfile.TemporaryDirectory(dir=studio.ROOT/".cache") as temp:
        job=studio.Job(args,command,Path(temp),src)
        item=job.optimize()
        assert item["codec"]=="png" and item["cleared_pixels"]==6907 and not item["lossless"]
        assert Path(item["file"]).read_bytes()==out.read_bytes()
        args.protect_text=True
        with patch.object(job,"analyze",return_value={"text":[{}]}):
            protected=job.optimize()
            assert protected["lossless"] and protected["cleared_pixels"]==0
            exact(Image.open(protected["file"]),image)
    directory=base/"mixed"
    directory.mkdir()
    (directory/src.name).write_bytes(src.read_bytes())
    run("batch",directory,base/"result","--format","png","--optimize-alpha")
    assert (base/"result"/src.name).read_bytes()==out.read_bytes()


def layouts():
    def layout(focus,safe):
        return list(map(int,run("layout","1280x720","1080x1920",focus,safe).split()))
    assert layout("50,50","full")==[0,0,1280,720,0,656,1080,608]
    assert layout("0,0","free")==[0,0,405,720,0,0,1080,1920]
    assert layout("100,50","free")[0]==875
    assert layout("100,50","120,50,230,60")[0]==120
    assert layout("0,50","650,50,500,40")[2]==1280
    run("layout","10x20","2x2","101,50","free",status=2)
    run("layout","10x20","2x2","0,0","0,0,11,1",status=2)


def web_exports(base):
    src=base/"sample.png"
    rng=random.Random(920)
    for i,(width,height,quality) in enumerate([(93,67,92),(96,64,100),(180,135,50),(5,175,95)]):
        size=(width,height)
        art=Image.frombytes("RGB",size,rng.randbytes(3*width*height))
        art.save(src,compress_level=0)
        target=base/f"sample-{i}.jpg"
        result=run("web",src,target,quality).strip()
        if result==b"keep-png":
            assert not target.exists() and (quality==100 or width<8), (width,height,quality)
            continue
        assert result==b"jpeg" and target.stat().st_size<src.stat().st_size
        with Image.open(target) as copy:
            copy.load()
            assert copy.size==size and copy.mode=="RGB"
            assert all(c[1:3]==(1,1) for c in copy.layer)
            error=sum(abs(a-b) for a,b in zip(copy.tobytes(),art.tobytes()))/(3*width*height)
            assert error < (12 if quality>=90 else 45), error
        run("web",src,target,quality,status=2)
    for i,mode in enumerate(("L","RGB","RGBA")):
        target=base/f"flat-{i}.jpg"
        art=Image.new(mode,(129,97),80 if mode=="L" else (200,90,10,255)[:len(mode)])
        art.save(src,compress_level=0)
        assert run("web",src,target,92).strip()==b"jpeg"
        with Image.open(target) as copy:
            assert max(abs(a-b) for a,b in zip(copy.getpixel((128,96)),art.convert("RGB").getpixel((0,0))))<=2
    automatic=base/"auto.jpg"
    assert run("web",src,automatic,"auto").strip()==b"jpeg 80"
    assert Image.open(automatic).size==art.size
    run("web",src,automatic,"auto",status=2)
    target=base/"skip.jpg"
    art.putpixel((128,96),(222,99,15,254))
    art.save(src,compress_level=0)
    assert run("web",src,target,92).strip()==b"keep-png" and not target.exists()
    assert run("web",src,target,"auto").strip()==b"keep-png" and not target.exists()
    art.convert("RGB").save(src,compress_level=0,dpi=(144,144))
    assert run("web",src,target,92).strip()==b"keep-png" and not target.exists()
    run("web",src,target,101,status=2)
    run("web",src,target,49,status=2)


def polygons(base):
    src=base/"matte.png"
    target=base/"patch.png"
    Image.new("L",(17,14),0).save(src)
    run(src,target,"--paint","255,255,255,255:0,0;17,0;17,14;0,14",
        "--paint","0,0,0,255:4,3;9,3;4,8")
    with Image.open(target) as patch:
        assert patch.mode=="L" and patch.getpixel((16,13))==255
        assert patch.getpixel((4,3))==0 and 0<patch.getpixel((6,5))<255
    run(src,target,"--paint","0,0,0,255:1,1;2,1",status=2)
    run(src,target,"--paint","0,0,0,255:1,1;18,1;3,3",status=2)


def budgets(base):
    def reserve(i):
        book=outpaint.Ledger(base/"race",100,70,10)
        try:
            book.reserve(str(i),70)
            return True
        except outpaint.Deferred:
            return False
        finally:
            book.db.close()
    with ThreadPoolExecutor(2) as pool:
        assert sum(pool.map(reserve,[1,2]))==1
    book=outpaint.Ledger(base/"race",100,70,10)
    assert book.summary()["project_bound_cents"]==70
    book.reserve("final",30)
    assert book.summary()["project_bound_cents"]==100
    book.db.close()
    calls=[]
    def mock(url,key=None,body=None):
        calls.append(url)
        if body:
            assert body["auto_crop"] is False and body["mode"]=="high"
            return {"id":"1"}
        if key:
            return {"status":"Ready","result":{"sample":"https://sample.invalid/image.png"}}
        data=io.BytesIO()
        Image.new("RGB",(640,360)).save(data,"PNG")
        return data.getvalue()
    book=outpaint.Ledger(base/"ok",60,20,10)
    with patch.dict(os.environ,BFL_API_KEY="test-only"):
        res=book.expand(b"x",640,360,0,10,mock)
        assert book.expand(b"x",640,360,0,10,mock)==res
        assert len(calls)==3 and book.summary()["project_bound_cents"]==10
        def uncertain(*args):
            calls.append("lost-response")
            raise outpaint.Deferred("timeout")
        for _ in range(2):
            try:
                book.expand(b"y",640,360,0,10,uncertain)
            except outpaint.Deferred:
                pass
            else:
                raise AssertionError("an uncertain request was released")
        assert calls.count("lost-response")==1
        assert book.summary()["unresolved"]==1
        try:
            book.expand(b"z",640,360,0,10,mock)
        except outpaint.Deferred:
            pass
        else:
            raise AssertionError("run cap exceeded")
        assert len(calls)==4
    book.db.close()


def reports(base):
    args=studio.parser().parse_args(["ocr",str(base),str(base/"ocr"),"--format","all"])
    text='Ёж, "Rüstung" · Dégâts / Daño / Łowca 52,8%'
    records=studio.parse_analysis(f"size\t500\t200\ntext\t1\t3\t100\t62\t975\t990\t{text}\n")
    reports=studio.export_text({"маг.png":records},args.output,args)
    assert len(reports)==3
    assert json.loads((args.output/"analysis.json").read_text())["маг.png"]["text"][0]["text"]==text
    with (args.output/"ocr.csv").open(encoding="utf-8-sig",newline="") as f:
        assert list(csv.reader(f))[1][2]==text
    assert (args.output/"ocr.txt").read_text().endswith(text)
    assert studio.sheet_cell("=1+2").startswith("'")
    assert len(studio.sizes(args))==7
    corrected=studio.correct_lines(records,["1=Łowca"])
    line=corrected["text"][0]
    assert line["original_text"]==text and line["text"]=="Łowca" and line["corrected"]
    for bad in [["0=bad"],["2=bad"],["1="],["1=A","1=B"]]:
        try:
            studio.correct_lines(records,bad)
        except ValueError:
            pass
        else:
            raise AssertionError(bad)


def cover_review(base):
    class FakeFill:
        def __init__(self):
            self.count=0

        def expand(self,ref,w,h,x,y):
            self.count+=1
            bg=base/"generated.png"
            Image.new("RGB",(w,h),(18,50,45)).save(bg)
            return bg

    original=Image.new("RGBA",(120,80),(220,110,30,128))
    original.putpixel((4,4),(40,30,20,0))
    source=base/"labels.png"
    original.save(source)
    args=studio.parser().parse_args(["covers",str(source),str(base/"covers"),"--size","tile=120x120"])
    args.focus_for={}
    args.frames={}
    ledger=FakeFill()
    cache=studio.ROOT/".cache"
    cache.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=cache) as temp:
        job=studio.Job(args,command,Path(temp),source)
        job.meta=studio.parse_analysis("size\t120\t80\ntext\t0\t0\t40\t8\t955\t998\t20 HP\n")
        def render():
            return job.cover("tile","120x120",ledger)
        review=render()
        assert review["status"]=="review" and review["details"] and ledger.count==0
        args.approve=[review["id"]]
        args.focus="20,20"
        assert render()["status"]=="review" and ledger.count==0
        args.focus=None
        assert job.cover("tile","120x120",None)["status"]=="review"
        args.blur_fill=True
        args.approve=[render()["id"]]
        local=render()
        assert local["status"]=="ready" and ledger.count==0
        exact(Image.open(local["file"]).crop((0,20,120,100)),original)
        args.blur_fill=False
        args.approve=[review["id"]]
        saved=render()
        assert saved["status"]=="ready" and ledger.count==1
        exact(Image.open(saved["file"]).crop((0,20,120,100)),original)
        assert render()["reused"] and ledger.count==1
        args.safe="50,0,20,20"
        blocked=render()
        assert blocked["status"]=="review" and "Text crosses" in blocked["reason"][0]
        assert ledger.count==1
        args.protect=["0,0,40,8"]
        args.false_text=[1]
        studio.protect_labels(job.meta,args)
        assert job.meta["text"][0]["manual"]
        assert render()["status"]=="review" and ledger.count==1
        args.safe=None
        frame=base/"frame.png"
        art=Image.new("RGBA",(120,120),(0,0,0,0))
        art.putpixel((1,21),(100,20,255,255))
        art.save(frame)
        args.frame=frame
        framed=render()
        args.approve=[framed["id"]]
        assert "Frame covers" in framed["reason"][0]
        assert render()["status"]=="review" and ledger.count==1


def details(base):
    src=base/"hair.png"
    prob=base/"prob.png"
    out=base/"fine.png"
    matte=base/"clean.png"
    size=(100,80)
    art=Image.new("RGB",size,(24,180,210))
    alpha=Image.new("L",size,0)
    # Opaque core, thin attached strand and independent speck on a blue screen.
    for box,score in [((20,20,60,60),255),((60,40,90,41),145),((80,12,81,13),255)]:
        art.paste((186,82,11),box)
        alpha.paste(score,box)
    art.save(src)
    alpha.save(prob)
    run(src,matte,"--refine-mask",prob)
    with Image.open(matte) as result:
        assert result.mode=="L" and result.getpixel((40,40))==255
        assert result.getpixel((80,12))==0 and result.getpixel((0,0))==0
        assert 0<result.getpixel((80,40))<255
    run(src,out,"--clean-mask",matte)
    with Image.open(out) as result:
        exact(result.getchannel("A"),Image.open(matte))
        assert result.getpixel((40,40))==(186,82,11,255)
    run(src,out,"--refine-mask",src,status=2)
    run(src,out,"--clean-mask",src,status=2)
    run(src,out,"--flatten","0,0,256",status=2)
    run(src,out,"--clean-mask",matte,"--flatten","19,20,21")
    with Image.open(out) as result:
        assert result.mode=="RGB" and result.getpixel((0,0))==(19,20,21)
        assert result.getpixel((40,40))==art.getpixel((40,40))
    # Broad, connected frame clutter can carry stronger local fragments.
    # Preserve the core and its thin strand on the opposite edge.
    field=alpha.copy()
    field.paste(175,(17,60,63,80))
    field.paste(220,(30,65,41,71))
    clutter=base/"clutter.png"
    field.save(clutter)
    run(src,out,"--refine-mask",clutter)
    with Image.open(out) as result:
        assert result.getpixel((40,40))==255 and result.getpixel((80,40))>0
        assert result.getpixel((34,68))==0 and result.getpixel((27,79))==0
    args=studio.parser().parse_args(["cut",str(src),str(base/"automatic"),"--subject","detail"])
    calls=[]
    def mock_analysis(job,mode,write_mask):
        calls.append(mode)
        job.mask=studio.stage(matte,job.temp,"prediction")
        job.meta={"object":[{}]}
    with patch.object(studio.Job,"analyze",mock_analysis):
        def cut():
            with tempfile.TemporaryDirectory(dir=studio.ROOT/".cache") as temp:
                return studio.Job(args,command,Path(temp),src).cut()
        first=cut()
        assert not first["reused_mask"]
        args.pad=5
        args.proof=True
        second=cut()
        assert second["reused_mask"] and len(second["proofs"])==2 and calls==["objects"]
        for proof,color in zip(second["proofs"],[(12,13,16),(250,250,250)]):
            assert Image.open(proof).getpixel((0,0))==color
        Path(first["mask"]).write_bytes(b"damaged")
        assert not cut()["reused_mask"] and len(calls)==2
        assert cut()["reused_mask"] and len(calls)==2
        next((args.output/src.name/"jobs").glob("*.json")).write_text("{")
        assert not cut()["reused_mask"] and len(calls)==3
        assert cut()["reused_mask"] and len(calls)==3
        art.putpixel((0,0),(0,0,0))
        art.save(src)
        assert not cut()["reused_mask"] and len(calls)==4
    args=studio.parser().parse_args(["optimize",str(src),str(base/"protected"),"--web","--protect-text"])
    with tempfile.TemporaryDirectory(dir=studio.ROOT/".cache") as temp:
        job=studio.Job(args,command,Path(temp),src)
        with patch.object(job,"analyze",return_value={"text":[{}]}) as detect:
            item=job.optimize()
            detect.assert_called_once_with("text")
            assert item["lossless"] and item["protected_labels"]==1
            exact(Image.open(item["file"]),art)


def manual_cut(base):
    source=base/"manual.png"
    mask=base/"silhouette.pgm"
    Image.new("RGB",(34,24),(80,20,220)).save(source)
    Image.new("L",(34,24),108).save(mask)
    args=studio.parser().parse_args(["cut",str(source),str(base/"manual"),"--mask",str(mask)])
    with tempfile.TemporaryDirectory(dir=studio.ROOT/".cache") as temp:
        saved=studio.Job(args,command,Path(temp),source).cut()
        assert Image.open(saved["mask"]).format=="PNG"
        assert Image.open(saved["file"]).getpixel((4,4))==(80,20,220,108)


if __name__=="__main__":
    with tempfile.TemporaryDirectory() as temp:
        path=Path(temp)
        layers(path)
        web_exports(path)
        transparent_exports(path)
        polygons(path)
        layouts()
        budgets(path)
        reports(path)
        cover_review(path)
        details(path)
        manual_cut(path)
    print("Rattle compositing, lossless encodes, layouts, OCR reports and simulated budgets passed.")
