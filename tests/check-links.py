"""Check every generated page's internal links, anchors, and assets."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit, unquote
import json

ROOT = Path(__file__).resolve().parents[1]
errors = []

class Scan(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links, self.ids = [], set()

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if 'id' in attrs:
            if attrs['id'] in self.ids:
                errors.append('Duplicate ID: ' + attrs['id'])
            self.ids.add(attrs['id'])
        for key in ('href', 'src'):
            if key in attrs:
                self.links.append(attrs[key])

pages = json.loads((ROOT / 'public/search-index.json').read_text())
scans = {}
for page in pages:
    url = page['url'].strip('/')
    file = ROOT / ('index.html' if not url else url if url.endswith('.html') else url + '/index.html')
    scan = Scan()
    scan.feed(file.read_text())
    scans[file] = scan

count = 0
for file, scan in scans.items():
    for link in scan.links:
        url = urlsplit(link)
        if url.scheme or url.netloc:
            continue
        path = unquote(url.path)
        target = ROOT / path.lstrip('/') if path.startswith('/') else file.parent / path if path else file
        if target.is_dir():
            target /= 'index.html'
        if not target.exists():
            errors.append(f'{file.relative_to(ROOT)} missing {link}')
        elif url.fragment and target.suffix == '.html':
            target_scan = scans.get(target)
            if not target_scan:
                target_scan = Scan()
                target_scan.feed(target.read_text())
            if url.fragment not in target_scan.ids:
                errors.append(f'{file.relative_to(ROOT)} missing anchor {link}')
        count += 1

assert not errors, '\n'.join(errors)
print(f'Passed {count} internal link and asset checks across {len(pages)} pages.')
