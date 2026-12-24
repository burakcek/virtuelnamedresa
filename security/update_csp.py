#!/usr/bin/env python3
"""Rebuild page-local CSP hashes after changing any inline script in this site."""
import argparse, base64, hashlib, html, re
from html.parser import HTMLParser
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
TAG=re.compile(r'<meta\s+id="infoislam-csp"[^>]*>',re.I)
JS='https://unpkg.com/leaflet@1.9.4/dist/leaflet.js'
CSS='https://unpkg.com/leaflet@1.9.4/dist/leaflet.css'
JS_SRI='sha256-20nQCchB9co0qIjJZRGuk2/Z9VM+kNiyxNV1lvTlZBo='
CSS_SRI='sha256-p4NxAoJBhIIN+hmNHrzRCf9tD/miZyoHS5obTRR9BMY='
def digest(s):
 return "'sha256-"+base64.b64encode(hashlib.sha256(s.replace('\r\n','\n').replace('\r','\n').encode()).digest()).decode()+"'"
class Parser(HTMLParser):
 def __init__(self):
  super().__init__();self.scripts=[];self.active=None;self.attrs=[];self.external=[]
 def handle_starttag(self,t,attrs):
  a=dict(attrs)
  if t=='script':
   if a.get('src'):self.external.append(a['src'])
   else:self.active=''
  self.attrs.extend(v for k,v in attrs if k.startswith('on') and v is not None)
 def handle_data(self,d):
  if self.active is not None:self.active+=d
 def handle_endtag(self,t):
  if t=='script' and self.active is not None:self.scripts.append(self.active); self.active=None
def patch(source):
 source=TAG.sub('',source)
 # Pin precisely the official Leaflet 1.9.4 assets already used by the maps.
 source=re.sub(r'<script src="'+re.escape(JS)+r'"(?: crossorigin="")?(?: integrity="[^"]*")?(?: crossorigin="anonymous")?>',
               f'<script src="{JS}" integrity="{JS_SRI}" crossorigin="anonymous">', source)
 source=re.sub(r'<link rel="stylesheet" href="'+re.escape(CSS)+r'"(?: crossorigin="")?(?: integrity="[^"]*")?(?: crossorigin="anonymous")?>',
               f'<link rel="stylesheet" href="{CSS}" integrity="{CSS_SRI}" crossorigin="anonymous">',source)
 p=Parser();p.feed(source)
 external=set(p.external)
 if not external.issubset({JS}):raise ValueError(f'Unreviewed external scripts: {external-{JS}}')
 scripts="script-src 'self'"+(' '+JS if JS in external else '')+(' '+' '.join(sorted(set(map(digest,p.scripts)))) if p.scripts else '')
 # Two existing image-failure fallback functions use inline attributes.
 # Their precise hash is allowed, not arbitrary inline handlers.
 attrs="script-src-attr "+("'unsafe-hashes' "+' '.join(sorted(set(map(digest,p.attrs)))) if p.attrs else "'none'")
 policy="; ".join(["base-uri 'none'","object-src 'none'","form-action 'self' https://infoislamik.wordpress.com",scripts,attrs])
 meta='<meta id="infoislam-csp" http-equiv="Content-Security-Policy" content="'+html.escape(policy,quote=True)+'">'
 # CSP must precede all script/stylesheet loading.
 src,count=re.subn(r'<head(?:\s[^>]*)?>',lambda m:m[0]+meta,source,count=1,flags=re.I)
 if count!=1:raise ValueError('No head tag')
 return src
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--apply',action='store_true');args=ap.parse_args()
 paths=sorted(ROOT.rglob('index.html'))
 changed=[]
 for p in paths:
  if '.git' in p.parts:continue
  old=p.read_text();new=patch(old)
  if new!=old:
   changed.append(p.relative_to(ROOT))
   if args.apply:p.write_text(new)
 print(f'{len(paths)} HTML pages checked; {len(changed)} needing policy refresh')
 if changed and not args.apply:raise SystemExit(1)
if __name__=='__main__':main()
