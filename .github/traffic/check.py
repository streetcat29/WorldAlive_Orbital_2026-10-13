"""Run from the root of a built site: python3 .github/traffic/check.py"""
from pathlib import Path
import hashlib
import json
import re
import xml.etree.ElementTree as ET

base = 'https://www.theworldalive.com/'
urls = [e.text for e in ET.parse('sitemap.xml').iterfind('.//{*}loc')]
assert len(set(urls)) == len(urls), 'Duplicate sitemap entries'
assert all(u.startswith(base) for u in urls)

def page(route):
    assert base + route in urls, route
    markup = Path(route + 'index.html').read_text(encoding='utf-8')
    assert f'rel="canonical" href="{base}{route}"' in markup, route
    for schema in re.findall(r'<script type="application/ld\+json"[^>]*>(.*?)</script>', markup, re.S):
        json.loads(schema)
    return markup

history = page('history/')
years = re.findall(r'href="/born/(\d{4})/"', history)
assert years == list(map(str,range(1960,2026)))
born = json.loads(Path('data/born.json').read_text(encoding='utf-8'))
series = dict(zip(born['years'],born['world']['pop']))
for year in years:
    assert base + 'born/' + year + '/' in urls
    entry = page(f'born/{year}/')
    assert f'World Population in {year}' in entry
    assert f"{series[int(year)]:,}" in re.search(r'name="description" content="(.*?)"',entry)[1]
    assert 'href="/history/"' in entry

for p in Path('rankings').glob('*/index.html'):
    route = p.parent.as_posix() + '/'
    s = page(route)
    if route == 'rankings/largest-cities/':
        period = '2025'
    elif route == 'rankings/fastest-growing-cities/':
        period = '2015–2025'
    else:
        period = re.search(r'Data years?: ([0-9–]+)\.', s)[1]
    for pattern in [r'<title>(.*?)</title>', r'<h1>(.*?)</h1>', r'property="og:title" content="(.*?)"']:
        assert period in re.search(pattern,s)[1], (route, pattern)
    assert 'data-citation' in s, route

lesson = page('teachers/')
assert lesson.count('<article ') == 3 and 'id="answers"' in lesson
assert '4,150,917' in lesson and '5,638,830' in lesson
for a,b in [(5638830,4150917),(8215424893,5298962018),(85878556,83491249)]:
    for value in (a,b,a-b):
        assert f'{value:,}' in lesson
assert f'{(8215424893/5298962018-1)*100:.1f}%' in lesson
assert f'{(85878556/83491249-1)*100:.1f}%' in lesson
for route in ['','learn/','learn/urban-and-administrative-population/','history/']:
    assert 'href="/teachers/' in Path(route+'index.html').read_text(encoding='utf-8')
for route in ['','sixty/','history/']:
    markup = Path(route+'index.html').read_text(encoding='utf-8')
    for src, digest in re.findall(r'src="(/?(?:game|timeline|app|experience|sixty|citation)\.js)\?v=([a-f0-9]+)"',markup):
        path = Path(src[1:] if src.startswith('/') else route+src)
        assert hashlib.sha256(path.read_bytes()).hexdigest().startswith(digest), src
print(f'Checked {len(urls)} sitemap entries, {len(years)} birth-year links, rankings, citations and worksheets.')
