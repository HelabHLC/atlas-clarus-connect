# SPDX-License-Identifier: GPL-2.0-or-later
import ctypes as c,ctypes.util,sys,json,hashlib
from pathlib import Path
import numpy as np
from skimage.color import deltaE_ciede2000
lib=c.CDLL(ctypes.util.find_library('lcms2'));P=c.c_void_p;U=c.c_uint32
for n,r,a in [('cmsOpenProfileFromFile',P,[c.c_char_p,c.c_char_p]),('cmsCreateLab4Profile',P,[P]),('cmsFormatterForColorspaceOfProfile',U,[P,U,c.c_int]),('cmsCreateTransform',P,[P,U,P,U,U,U]),('cmsDoTransform',None,[P,P,P,U]),('cmsDeleteTransform',None,[P]),('cmsCloseProfile',c.c_int,[P]),('cmsGetEncodedCMMversion',c.c_int,[])]:
 f=getattr(lib,n);f.restype=r;f.argtypes=a
profile=Path(sys.argv[1]);w=json.loads(Path(sys.argv[2]).read_text());assert w['profile_sha256']==hashlib.sha256(profile.read_bytes()).hexdigest()
p=lib.cmsOpenProfileFromFile(str(profile).encode(),b'r');assert p
lab=lib.cmsCreateLab4Profile(None);assert lab
fmt=lib.cmsFormatterForColorspaceOfProfile(p,2,0);n=(fmt>>3)&15;assert n in (3,4)
a=lib.cmsCreateTransform(lab,0x4a0018,p,fmt,1,0x100);b=lib.cmsCreateTransform(p,fmt,lab,0x4a0018,1,0x100);assert a and b
errors=[];ds=[];maxdev=maxlab=maxde=0
for r in w['rows']:
 x=(c.c_double*3)(*r['lab']);dev=(c.c_uint16*n)();out=(c.c_double*3)();lib.cmsDoTransform(a,x,dev,1);lib.cmsDoTransform(b,dev,out,1)
 d=float(deltaE_ciede2000(np.array(r['lab']),np.array(list(out))));ds.append(d)
 ed=max(abs(x-y) for x,y in zip(dev,r['device']));el=max(abs(x-y) for x,y in zip(out,r['returned']));ee=abs(d-r['de00']);maxdev=max(maxdev,ed);maxlab=max(maxlab,el);maxde=max(maxde,ee)
 if ed or el>1e-8 or ee>1e-8:errors.append({'hlc':r['hlc'],'device_error':ed,'lab_error':el,'de00_error':ee})
for t in (a,b):lib.cmsDeleteTransform(t)
for v in (lab,p):lib.cmsCloseProfile(v)
print(json.dumps({'profile_sha256':w['profile_sha256'],'native_lcms_version':lib.cmsGetEncodedCMMversion(),'n':len(ds),'device_channels':n,'max_device_code_difference':maxdev,'max_lab_component_difference':maxlab,'max_de00_difference':maxde,'failed_cases':errors,'tolerance_pass_lt1':sum(x<1 for x in ds),'tolerance_pass_lt2':sum(x<2 for x in ds),'median_de00':float(np.median(ds)),'max_de00':max(ds),'example':next(r for r in w['rows'] if r['hlc']=='H125_L075_C080')},indent=2))
assert not errors
