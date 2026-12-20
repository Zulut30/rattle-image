"""Reject dead local links, incomplete galleries, and inconsistent benchmark summaries."""
import json
from pathlib import Path
import re
from statistics import median

root = Path(__file__).resolve().parents[1]
for folder in [root, root/'docs',root/'benchmarks',root/'marketing']:
    for md in folder.glob('*.md'):
        for url in re.findall(r'\]\(([^ )]+)\)|(?:src|href)="([^"]+)"',md.read_text()):
            ref = ''.join(url).split('#')[0]
            if ref and not ref.startswith('https://') and not ref.startswith('http://127.0.0.1'):
                assert (md.parent/ref).exists(),(md,ref)
g = root/'assets/gallery'
gallery = json.loads((g/'index.json').read_text())
for scene in ('summit','harbor'):
    for op in [*gallery['operations'],'restored']:
        assert (g/f'{scene}-{op}.png').read_bytes().startswith(b'\x89PNG\r\n\x1a\n')
    assert (g/f'{scene}.png').is_file()
for scene in ('summit','harbor','fullHD'):
    assert gallery['comparisons'][scene] == 'Pixel Difference: 0'
art = g/'art'
plan = json.loads((art/'plan.json').read_text())
sizes = {
    'panda.png': (600,400), 'before.png': (512,256), 'after.png': (512,256),
    'panda-2k.png': (2048,1365), 'panda-detail.png': (2048,1365), 'panda-3x.png': (1800,1200),
}
for name,args in plan.items():
    if name.startswith('panda-'):
        continue
    assert args[::2] == ['--crop','--long-edge','--shape'], name
    x,y,w,h = map(int,args[1].split(','))
    assert 0 <= x < x+w <= 600 and 0 <= y < y+h <= 400
    scale = int(args[3])/max(w,h)
    sizes[name] = (round(w*scale),round(h*scale))
assert set(plan) == {name+'.png' for name in (
    'panda-2k','panda-detail','panda-3x','avatar','hexagon','oval','banner','card','compass')}
regions = json.loads((art/'sr/regions.json').read_text())
assert set(regions) == {'eyes','compass'}
for model in ('2k','general','weak'):
    if model != '2k':
        sizes[f'sr/panda-{model}.png'] = (2048,1365)
    for region,(x,y,w,h) in regions.items():
        assert 0 <= x < x+w <= 2048 and 0 <= y < y+h <= 1365 and (w,h) == (512,448)
        sizes[f'sr/{model}-{region}.png'] = (w,h)
for name,shape in sizes.items():
    with (art/name).open('rb') as f:
        header = f.read(26)
    assert header[:8] == b'\x89PNG\r\n\x1a\n'
    assert tuple(int.from_bytes(header[i:i+4],'big') for i in (16,20)) == shape, name
    assert header[25] == (6 if name in plan and '--shape' in plan[name] else 2), name
batch = g/'batch'
recipes = json.loads((batch/'recipes.json').read_text())
assert set(recipes) == {'catalog', 'sprite', 'edges'}
for name,recipe in recipes.items():
    data = (batch/(name+'.png')).read_bytes()
    assert data[:8] == b'\x89PNG\r\n\x1a\n'
    assert int.from_bytes(data[16:20], 'big') == recipe['width']
    assert int.from_bytes(data[20:24], 'big') == recipe['height']
    command = f"rimg batch assets/gallery/batch/input output/{name} --format png {recipe['flags']}"
    assert command in (root/'README.md').read_text()
bench = json.loads((root/'benchmarks/results.json').read_text())
rows = bench['measurements']
assert len({(r['shape'],r['op']) for r in rows}) == 24
for row in rows:
    raw = row['samples_ns']
    assert len(raw) == bench['rounds'] >= 3
    assert row['median_ms'] == round(median(s[row['stage']] for s in raw)/1e6,3)
    assert row['median_peak_kib'] == median(s['peak_kib'] for s in raw)
for name in ['logo.svg','banner.png','showcase.png','social-preview.png','demo.mp4','demo.gif','filter-gallery.png']:
    assert (root/'assets'/name).stat().st_size > 0
print('Documentation, release media, gallery inventory and benchmark summaries checked.')

media = g/'media'
for key, spec in json.loads((media/'sizes.json').read_text()).items():
    with (media/(key+'.png')).open('rb') as f:
        header = f.read(24)
    assert header[:8] == b'\x89PNG\r\n\x1a\n'
    assert [int.from_bytes(header[i:i+4],'big') for i in (16,20)] == list(map(int,spec.split('x')))
for name in ['lossless','compression']:
    stats = json.loads((media/(name+'.json')).read_text())
    items = stats['files']
    assert len(items) == len({row['source'] for row in items}) == 20
    for row in items:
        assert row['before'] == (root/row['source']).stat().st_size
        assert row['before']-row['after'] == row['saved'] >= 0
    for field in ('before','after','saved'):
        assert sum(row[field] for row in items)==stats[field]
    example = next(r for r in items if r['source'].endswith('/panda-2k.png'))
    assert example['after'] == (media/('web.jpg' if name=='compression' else 'lossless.png')).stat().st_size
for name in ['web.jpg','web-q92.jpg']:
    with (media/name).open('rb') as f:
        assert f.read(2)==b'\xff\xd8', name
for left,right in [('frame-before.png','frame.png'),('captions.png','captions-optimized.png'),
                   ('whole.png','edited.png'),('astronaut.png','portrait-cut.png')]:
    with (media/left).open('rb') as a, (media/right).open('rb') as b:
        assert a.read(24)==b.read(24), (left,right)
readme=(root/'README.md').read_text()
for left,right in [(art/'panda-2k.png',media/'web.jpg'),(media/'web-q92.jpg',media/'web.jpg'),
                   (media/'frame-before.png',media/'frame.png'),(media/'captions.png',media/'captions-optimized.png')]:
    before,after=left.stat().st_size,right.stat().st_size
    row=next(line for line in readme.splitlines() if str(left.relative_to(root)) in line and str(right.relative_to(root)) in line)
    assert 0<after<before and f'{100*(before-after)/before:.1f}%' in row, (left,right)
for stem in ['salient','whole','edited','light','dark','portrait-cut','refined-mask','outline','glow','layer','framed','mask','frame','backdrop','fit']:
    assert (media/(stem+'.png')).is_file()
original=json.loads((media/'ocr.json').read_text())['captions.png']['text']
corrected=json.loads((media/'reviewed.json').read_text())['captions.png']['text']
assert len(original)==len(corrected)==7
assert sum(a['text']!=b['text'] for a,b in zip(original,corrected))==2
print('Media profiles, reports and sample bytes checked.')
