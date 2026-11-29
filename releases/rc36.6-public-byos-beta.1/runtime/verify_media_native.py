# SPDX-License-Identifier: GPL-2.0-or-later
import ctypes as c,ctypes.util,sys,json,hashlib
from pathlib import Path
import numpy as np
from skimage.color import deltaE_ciede2000
lib=c.CDLL(ctypes.util.find_library('lcms2'));P=c.c_void_p;U=c.c_uint32
for n,r,a in [('cmsOpenProfileFromFile',P,[c.c_char_p,c.c_char_p]),('cmsCreateLab4Profile',P,[P]),('cmsFormatterForColorspaceOfProfile',U,[P,U,c.c_int]),('cmsCreateTransform',P,[P,U,P,U,U,U]),('cmsDoTransform',None,[P,P,P,U]),('cmsDeleteTransform',None,[P]),('cmsCloseProfile',c.c_int,[P]),('cmsGetEncodedCMMversion',c.c_int,[])]:
 f=getattr(lib,n);f.restype=r;f.argtypes=a
root=Path(sys.argv[1]);res=json.loads(Path(sys.argv[2]).read_text());inv=json.loads((Path(__file__).parent/'EPSON_TEST_INVENTORY.json').read_text());files={x['sha256']:root/x['file'] for x in inv};p=Path(sys.argv[3]);files[hashlib.sha256(p.read_bytes()).hexdigest()]=p
for h,f in files.items():assert hashlib.sha256(f.read_bytes()).hexdigest()==h
maxdev=maxlab=maxde=0;count=0;unique=set()
for report in [*res['references'],res['mixed']]:
 target=report['reference']['reference']['master_lab'];native_rank=[]
 for r in report['results']:
  h=r['iccProfile']['sha256'];unique.add((report['reference']['reference']['hlc_address'],h));p=lib.cmsOpenProfileFromFile(str(files[h]).encode(),b'r');assert p
  lab=lib.cmsCreateLab4Profile(None);fmt=lib.cmsFormatterForColorspaceOfProfile(p,2,0);n=(fmt>>3)&15
  a=lib.cmsCreateTransform(lab,0x4a0018,p,fmt,1,0x100);b=lib.cmsCreateTransform(p,fmt,lab,0x4a0018,1,0x100);assert a and b
  x=(c.c_double*3)(*target);dev=(c.c_uint16*n)();out=(c.c_double*3)();lib.cmsDoTransform(a,x,dev,1);lib.cmsDoTransform(b,dev,out,1)
  de=float(deltaE_ciede2000(np.array(target),np.array(list(out))));native_rank.append((de,h));maxdev=max(maxdev,max(abs(x-y) for x,y in zip(dev,r['deviceValues'])));maxlab=max(maxlab,max(abs(x-y) for x,y in zip(out,r['simulatedLab'])));maxde=max(maxde,abs(de-r['deltaE00']));count+=1
  for t in (a,b):lib.cmsDeleteTransform(t)
  for v in (lab,p):lib.cmsCloseProfile(v)
 # ensure ranking identical unless numerical ties below tolerance
 ranked=sorted(native_rank);assert all(abs(d-r['deltaE00'])<1e-10 for (d,h),r in zip(ranked,report['results']));assert all(h==r['iccProfile']['sha256'] or abs(d-r['deltaE00'])<1e-12 for (d,h),r in zip(ranked,report['results']))
assert maxdev==0 and maxlab<1e-8 and maxde<1e-8
print(json.dumps({'native_lcms_version':lib.cmsGetEncodedCMMversion(),'checks':count,'unique_profile_reference_pairs':len(unique),'max_device_code_difference':maxdev,'max_lab_component_difference':maxlab,'max_de00_difference':maxde,'rankings_agree_within_numeric_tolerance':True},indent=2))
