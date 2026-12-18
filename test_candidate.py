"""Native regression: test metadata parity, default/fast routes, fail closed."""
import tempfile, unittest, sys, json, subprocess, importlib.util
from pathlib import Path
from unittest.mock import patch
import numpy as np, tifffile
from vc_reader import images
ROOT=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('candidate',ROOT/'candidate.py')
m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m)

class TestFast(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory(); self.root=Path(self.tmp.name)
  self.source=self.root/'src'; (self.source/'images').mkdir(parents=True); (self.source/'labels').mkdir()
 def tearDown(self):self.tmp.cleanup()
 def pair(self,shape,dtype='uint8',compression=None,tile=None):
  a=np.arange(np.prod(shape),dtype=dtype).reshape(shape)
  name='s1_z0_y0_x0.tif'; p=self.source/'images'/name; l=self.source/'labels'/name
  tifffile.imwrite(p,a,photometric='minisblack',compression=compression,tile=tile)
  tifffile.imwrite(l,(a%2).astype(dtype),photometric='minisblack')
  return p,l
 def config(self,out,fast=True):
  return [str(ROOT/'candidate.py'),'--source',str(self.source),'--output',str(out),'--gap','0','--chunk-size','16','--num-levels','1','--num-workers','1']+(['--fast-discovery'] if fast else [])
 def test_metadata_parity_and_no_image_read(self):
  for shape,dt,codec,tile in [((32,32),'uint8',None,None),((5,32,32),'uint16','deflate',None),((32,32),'uint16','deflate',(16,16))]:
   p,l=self.pair(shape,dt,codec,tile)
   baseline=m._process_single_sample(0,p,l.parent,{})
   with patch.object(m.images,'read',wraps=images.read) as read:
    fast=m._process_single_sample(0,p,l.parent,{},True)
    self.assertEqual(read.call_count,1); self.assertEqual(read.call_args.args,(str(l),))
   self.assertEqual(fast.shape,baseline.shape);self.assertEqual(fast.discovery_image_dtype,str(images.read(p).dtype));self.assertEqual(fast.labeled_ratio,baseline.labeled_ratio)
 def test_valid_cli_both_modes(self):
  import zarr
  p,l=self.pair((16,16,16),'uint16','deflate')
  for fast in [False,True]:
   out=self.root/str(fast)
   r=subprocess.run([sys.executable]+self.config(out,fast),capture_output=True,text=True)
   self.assertEqual(r.returncode,0,r.stderr)
   for src,sub in [(p,'images/volume.zarr'),(l,'labels/volume_fiber.zarr')]:
    np.testing.assert_array_equal(zarr.open_group(str(out/sub),mode='r')['0'][:],tifffile.imread(src))
   self.assertTrue((out/'samples_mapping.json').exists())
 def test_existing_output_refused(self):
  self.pair((16,16));out=self.root/'exists';out.mkdir();sentinel=out/'samples_mapping.json';sentinel.write_text('old')
  r=subprocess.run([sys.executable]+self.config(out),capture_output=True,text=True)
  self.assertNotEqual(r.returncode,0);self.assertEqual(sentinel.read_text(),'old')
 def test_payload_failure_after_header(self):
  p,l=self.pair((16,16,16))
  out=self.root/'bad';original=images.read
  def fail(path,*args,**kw):
   if Path(path)==p:raise RuntimeError('injected image decode failure after successful metadata')
   return original(path,*args,**kw)
  with patch.object(sys,'argv',self.config(out)),patch.object(m.images,'read',side_effect=fail):
   with self.assertRaisesRegex(RuntimeError,'incomplete output'): m.main()
  self.assertFalse((out/'samples_mapping.json').exists())
 def test_bad_label_shape_fails_closed(self):
  p,l=self.pair((16,16));tifffile.imwrite(l,np.zeros((8,16),dtype=np.uint8),photometric='minisblack')
  out=self.root/'badshape'
  r=subprocess.run([sys.executable]+self.config(out),capture_output=True,text=True)
  self.assertNotEqual(r.returncode,0);self.assertFalse((out/'samples_mapping.json').exists())
 def test_metadata_mismatch_fails_closed(self):
  p,l=self.pair((16,16));out=self.root/'mismatch';original=images.read
  def different(path,*args,**kw):
   x=original(path,*args,**kw)
   return x.astype(np.uint16) if Path(path)==p else x
  with patch.object(sys,'argv',self.config(out)),patch.object(m.images,'read',side_effect=different):
   with self.assertRaisesRegex(RuntimeError,'incomplete output'):m.main()
  self.assertFalse((out/'samples_mapping.json').exists())
if __name__=='__main__':unittest.main(verbosity=2)
