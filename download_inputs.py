"""Acquire the six fixed real scan/label pairs, using publisher URLs and pinned SHA-256.
Review data-specific terms before running. No raw data is published in this repo.
"""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
ROOT=Path(__file__).resolve().parent
dest=ROOT/'inputs'
if dest.exists():raise SystemExit('Refusing existing inputs directory; use a fresh copy')
manifest=json.loads((ROOT/'data_manifest.json').read_text())
selection=json.loads((ROOT/'selection.json').read_text())
for r in manifest:
 p=dest/r['group']/r['kind']/r['filename'];p.parent.mkdir(parents=True,exist_ok=True)
 h=hashlib.sha256();n=0
 with urlopen(r['url'],timeout=45) as response,p.with_suffix('.part').open('xb') as f:
  while chunk:=response.read(1<<20):
   n+=len(chunk)
   if n>r['bytes']:raise RuntimeError('File exceeds pinned byte length')
   h.update(chunk);f.write(chunk)
 if n!=r['bytes'] or h.hexdigest()!=r['sha256']:raise RuntimeError('Unexpected input content')
 p.with_suffix('.part').rename(p)
 print('verified',r['group'],r['kind'],p.name,flush=True)
for group,names in selection.items():
 # These are demonstrative splits assigned for testing mapping only; not an official model split.
 (dest/group/'splits_final.json').write_text(json.dumps({'train':[names[0].replace('_0000.tif','')],'val':[names[1].replace('_0000.tif','')]},indent=2)+'\n')
