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
