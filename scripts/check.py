#!/usr/bin/env python3
"""Check generated routes, SEO metadata, structured data and local links."""
import json
import struct
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urljoin, urlsplit

ROOT = Path(__file__).resolve().parents[1]
BASE = 'https://designcat.co'
ERRORS = []


class Document(HTMLParser):
    def __init__(self, path):
        super().__init__(convert_charrefs=True)
        self.path = path
        self.ids = set()
        self.links = []
        self.meta = {}
        self.canonicals = []
        self.h1 = 0
        self.titles = []
        self.in_title = False
        self.json_text = None
        self.schemas = []
        self.texts = []
        self.feed(path.read_text())

    def error(self, text):
        ERRORS.append(f'{self.path.relative_to(ROOT)}: {text}')

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if 'id' in a:
            if a['id'] in self.ids:
                self.error('duplicate ID: ' + a['id'])
            self.ids.add(a['id'])
        if tag == 'html' and a.get('lang') != 'ja':
            self.error('missing Japanese language declaration')
        if tag == 'h1':
            self.h1 += 1
        if tag == 'title':
            self.in_title = True
        if tag == 'meta':
            self.meta[a.get('name', a.get('property'))] = a.get('content')
        if tag == 'link' and a.get('rel') == 'canonical':
            self.canonicals.append(a.get('href'))
        if tag == 'script' and a.get('type') == 'application/ld+json':
            self.json_text = ''
        if tag in ('a', 'link', 'script', 'img'):
            for attr in ('href', 'src'):
                if a.get(attr):
                    self.links.append(a[attr])
        if tag == 'img':
            if 'alt' not in a:
                self.error('image missing alt')
            if not a.get('width') or not a.get('height'):
                self.error('image missing dimensions')
        if tag in ('input', 'textarea') and a.get('name'):
            self.error('contact details must not serialize into a GET query')

    def handle_endtag(self, tag):
        if tag == 'title':
            self.in_title = False
        if tag == 'script' and self.json_text is not None:
            try:
                self.schemas.extend(json.loads(self.json_text)['@graph'])
            except (ValueError, KeyError) as error:
                self.error('invalid JSON-LD: ' + str(error))
            self.json_text = None

    def handle_data(self, text):
        if self.in_title:
            self.titles.append(text)
        if self.json_text is not None:
            self.json_text += text
        else:
            self.texts.append(text)


documents = {p: Document(p) for p in sorted(ROOT.rglob('*.html')) if '.git' not in p.parts}
titles = set()
descriptions = set()
indexed = set()
for path, doc in documents.items():
    route = '/' + str(path.relative_to(ROOT)).removesuffix('index.html')
    if doc.h1 != 1:
        doc.error(f'expected one H1, found {doc.h1}')
    title = ''.join(doc.titles)
    if not title or title in titles:
        doc.error('missing or duplicate title')
    titles.add(title)
    description = doc.meta.get('description')
    if not description or description in descriptions:
        doc.error('missing or duplicate description')
    descriptions.add(description)
    if doc.canonicals != [BASE + route]:
        doc.error('canonical mismatch')
    for key in ('viewport', 'robots', 'og:title', 'og:description', 'og:url', 'og:image', 'twitter:card'):
        if not doc.meta.get(key):
            doc.error('missing ' + key)
    if 'noindex' not in doc.meta.get('robots', ''):
        indexed.add(BASE + route)
    if not any(s['@type'] == 'Organization' for s in doc.schemas):
        doc.error('organization missing')
    for schema in doc.schemas:
        if schema['@type'] == 'FAQPage':
            visible = ''.join(doc.texts)
            for qa in schema['mainEntity']:
                if qa['name'] not in visible or qa['acceptedAnswer']['text'] not in visible:
                    doc.error('FAQ schema does not match visible content')
        if schema['@type'] == 'Service' and schema['provider']['@id'] != BASE + '/#organization':
            doc.error('service provider mismatch')
    for link in doc.links + [doc.meta.get('og:image', '')]:
        url = urlsplit(urljoin(BASE + route, link))
        if url.scheme not in ('http', 'https') or url.netloc != 'designcat.co':
            continue
        local = ROOT / unquote(url.path).lstrip('/')
        if url.path.endswith('/'):
            local /= 'index.html'
        if not local.is_file():
            doc.error('broken local link: ' + link)
        elif url.fragment and local in documents and unquote(url.fragment) not in documents[local].ids:
            doc.error('missing anchor: ' + link)

sitemap = ET.parse(ROOT / 'sitemap.xml')
listed = {node.text for node in sitemap.findall('.//{*}loc')}
if listed != indexed:
    ERRORS.append('Sitemap and indexable pages differ: ' + str(listed ^ indexed))
robots = (ROOT / 'robots.txt').read_text()
if 'Sitemap: https://designcat.co/sitemap.xml' not in robots or 'Allow: /' not in robots:
    ERRORS.append('robots.txt must allow search crawling and reference sitemap')
og = ROOT / 'assets/social-card.png'
if og.exists():
    if struct.unpack('>II', og.read_bytes()[16:24]) != (1200, 630):
        ERRORS.append('social-card.png must be 1200x630')
else:
    ERRORS.append('social-card.png missing')
if ERRORS:
    raise SystemExit('\n'.join(ERRORS))
print(f'PASS: {len(documents)} HTML pages; unique metadata; routes/anchors/assets; JSON-LD; FAQ text; {len(indexed)} sitemap URLs; robots; 1200×630 social image.')
