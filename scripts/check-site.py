"""Validate the static deploy, link targets and social metadata without a browser."""
from html.parser import HTMLParser
import json
from pathlib import Path
from urllib.parse import urlparse
import xml.etree.ElementTree as ET

base = 'https://zulut30.github.io/rattle-image/'
root = Path(__file__).resolve().parents[1] / 'demo' / 'dist'
urls = {loc.text for loc in ET.parse(root / 'sitemap.xml').iterfind('.//{*}loc')}

class Site(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.path = path
        self.meta = {}
        self.reading_json = False
        self.schema = {}
        self.feed(path.read_text())
        self.close()

    def handle_starttag(self, tag, attrs):
        info = dict(attrs)
        for key in ('href', 'src'):
            url = info.get(key)
            if not url or urlparse(url).scheme:
                continue
            parts = urlparse(url)
            target = (self.path.parent / parts.path).resolve() if parts.path else self.path
            assert target.is_relative_to(root) and target.is_file(), (self.path, url)
            if parts.fragment and target.suffix == '.html':
                assert f'id="{parts.fragment}"' in target.read_text(), (self.path, url)
            assert target.suffix != '.md', (self.path, url)
        if tag == 'meta':
            self.meta[info.get('property', info.get('name'))] = info.get('content')
        if tag == 'link' and info.get('rel') == 'canonical':
            self.canonical = info['href']
        if tag == 'script' and info.get('type') == 'application/ld+json':
            self.reading_json = True

    def handle_endtag(self, tag):
        if tag == 'script':
            self.reading_json = False

    def handle_data(self, data):
        if self.reading_json:
            self.schema = json.loads(data)

seen = set()
for page in root.rglob('*.html'):
    site = Site(page)
    expected = base + ('' if page.name == 'index.html' else page.relative_to(root).as_posix())
    assert site.canonical == expected and site.meta['description']
    seen.add(expected)
    for key in ('description', 'og:title', 'og:description', 'twitter:title', 'twitter:description'):
        assert 'Rattle' in site.meta[key], (page, key)
    assert site.meta['twitter:card'] == 'summary_large_image'
    assert site.meta['og:url'] == expected
    assert site.meta['twitter:image'] == site.meta['og:image'] == base + 'social-preview.png'
    if expected == base:
        assert site.schema['url'] == base
        assert site.schema['programmingLanguage'] == 'Rattle'
assert seen == urls and base in seen
assert (root / 'social-preview.png').is_file()
assert not any(f.suffix in {'.pth','.bin'} for f in root.rglob('*'))
print(f'{len(seen)} HTML pages, local links, sitemap and social metadata checked.')
