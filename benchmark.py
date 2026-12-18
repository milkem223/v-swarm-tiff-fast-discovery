"""Native full CLI conversion, independent exact full-array verification.
Requires native vc_reader, NumPy, SciPy, tifffile, Zarr. No output reuse.
"""
from pathlib import Path
import sys,json,hashlib,subprocess,math,statistics,os,shutil
import numpy as np, tifffile,zarr
from scipy import ndimage
ROOT=Path(__file__).resolve().parent
M23=ROOT
INPUTS=ROOT/'inputs'
runs=ROOT/'runs'
runs.mkdir(exist_ok=False)
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  while data:=f.read(1<<20):h.update(data)
 return h.hexdigest()
records=json.loads((ROOT/'data_manifest.json').read_text())
assert len(records)==12
for r in records:
 assert sha(INPUTS/r['group']/r['kind']/r['filename'])==r['sha256']
# Mix real sources with different shapes; intentional common-size resampling.
mix=INPUTS/'mixed'
for kind in ('images','labels'):
 (mix/kind).mkdir(parents=True,exist_ok=False)
 for r in records:
  if r['kind']==kind:os.link(INPUTS/r['group']/kind/r['filename'],mix/kind/r['filename'])
train=[];val=[]
for group in ('s1','s4','s5'):
 split=json.loads((INPUTS/group/'splits_final.json').read_text());train+=split['train'];val+=split['val']
(mix/'splits_final.json').write_text(json.dumps({'train':train,'val':val},indent=2)+'\n')
def validate(source,out,target,gap):
 paths=sorted((source/'images').glob('*.tif'))
 side=math.ceil(len(paths)**(1/3))
 cell=target+gap
 dim=math.ceil(side*cell/64)*64
 expected_pos=[(i//(side*side)*cell,(i//side%side)*cell,i%side*cell) for i in range(len(paths))]
 mapping=json.loads((out/'samples_mapping.json').read_text())
 assert mapping['layout']['volume_shape']==[dim]*3 and mapping['layout']['sample_shape']==[target]*3
 assert len(mapping['samples'])==len(paths)
 split=json.loads((source/'splits_final.json').read_text())
 for i,(p,pos,m) in enumerate(zip(paths,expected_pos,mapping['samples'])):
  assert m['index']==i and m['filename']==p.name and m['zarr_position']==list(pos) and m['sample_shape']==[target]*3
  assert m['split']==('train' if p.stem in split['train'] else 'val')
  a=tifffile.imread(source/'labels'/p.name);assert m['labeled_ratio']==np.count_nonzero(a)/a.size
 results=[]
 for kind,sub in [('images','images/volume.zarr'),('labels','labels/volume_fiber.zarr')]:
  g=zarr.open_group(str(out/sub),mode='r')
  meta=g.attrs['multiscales'][0]
  assert [d['path'] for d in meta['datasets']]==['0','1']
  assert [d['coordinateTransformations'][0]['scale'] for d in meta['datasets']]==[[1.]*3,[2.]*3]
  # Build expected volume one resolution at a time; bounded to 512^3.
  for l in (0,1):
   stride=2**l;d=dim//stride; expected=np.zeros((d,)*3,np.uint8)
   for p,pos in zip(paths,expected_pos):
    a=tifffile.imread(source/kind/p.name)
    if a.shape!=(target,)*3:
     a=ndimage.zoom(a,[target/n for n in a.shape],order=0 if kind=='labels' else 1)
     assert a.shape==(target,)*3
    a=a[::stride,::stride,::stride]
    slc=tuple(slice(x//stride,x//stride+n) for x,n in zip(pos,a.shape))
    expected[slc]=a
   actual=g[str(l)]
   assert actual.shape==expected.shape and str(actual.dtype)=='uint8'
   digest=hashlib.sha256()
   for z in range(0,d,32):
    block=actual[z:z+32]
    assert np.array_equal(block,expected[z:z+32]),(kind,l,z)
    digest.update(block.tobytes())
   results.append({'kind':kind,'level':l,'shape':list(expected.shape),'voxels':expected.size,'sha256':digest.hexdigest(),'exact':True})
   del expected
 return results,mapping
# Four runs per group; mix with explicit resize and 4 workers. Cell 256 is aligned at all tested levels.
settings=[('s1',172,84,1),('s4',236,20,1),('s5',170,86,1),('mixed',192,64,4)]
results=[]
for group,target,gap,workers in settings:
 source=INPUTS/group
 for i,arm in enumerate(['upstream','candidate','candidate','upstream']):
  tag=f'{group}_{i}_{arm}';out=runs/tag;measure=runs/(tag+'.time.json');log=runs/(tag+'.log')
  cmd=[sys.executable,str(M23/f'{arm}.py'),'--source',str(source),'--output',str(out),'--gap',str(gap),'--chunk-size','64','--num-levels','2','--num-workers',str(workers)]
  if group=='mixed':cmd+=['--resize','--resize-shape',str(target)]
  if arm=='candidate':cmd+=['--fast-discovery']
  with log.open('xb') as f:
   subprocess.run([sys.executable,str(ROOT/'measure.py'),str(measure)]+cmd,stdout=f,stderr=subprocess.STDOUT,check=True,timeout=180)
  timing=json.loads(measure.read_text())
  checks,mapping=validate(source,out,target,gap)
  prior=[r for r in results if r['group']==group]
  if prior:assert mapping==prior[0]['mapping'] and checks==prior[0]['checks']
  row={'group':group,'arm':arm,'workers':workers,'target_shape':target,'gap':gap,'pairs':len(mapping['samples']),**timing,'checks':checks,'mapping':mapping,'command':cmd}
  results.append(row);(ROOT/'results.json').write_text(json.dumps(results,indent=2)+'\n')
  print(tag,round(timing['seconds'],3),timing['rss_kib'],'exact',flush=True)
  # Retain only mixed candidate final output for the interactive actual-result walkthrough.
  if not (group=='mixed' and i==2):shutil.rmtree(out)
 for arm in ['upstream','candidate']:
  rows=[r for r in results if r['group']==group and r['arm']==arm]
  print('MEDIAN',group,arm,statistics.median(r['seconds'] for r in rows),statistics.median(r['rss_kib'] for r in rows),flush=True)
