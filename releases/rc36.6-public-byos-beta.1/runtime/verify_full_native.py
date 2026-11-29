# SPDX-License-Identifier: GPL-2.0-or-later
# Batch calculation is an independent native test, not a browser performance test.
import ctypes as c,ctypes.util,sys,json,hashlib
from pathlib import Path
import numpy as np
from skimage.color import deltaE_ciede2000
lib=c.CDLL(ctypes.util.find_library('lcms2'));P=c.c_void_p;U=c.c_uint32
for n,r,a in [('cmsOpenProfileFromFile',P,[c.c_char_p,c.c_char_p]),('cmsCreateLab4Profile',P,[P]),('cmsFormatterForColorspaceOfProfile',U,[P,U,c.c_int]),('cmsCreateTransform',P,[P,U,P,U,U,U]),('cmsDoTransform',None,[P,P,P,U]),('cmsDeleteTransform',None,[P]),('cmsCloseProfile',c.c_int,[P]),('cmsGetEncodedCMMversion',c.c_int,[])]:
 f=getattr(lib,n);f.restype=r;f.argtypes=a
root=Path(sys.argv[1]);profiles=Path(sys.argv[2]);actual=json.loads(Path(sys.argv[3]).read_text());inv=json.loads((Path(__file__).parent/'EPSON_TEST_INVENTORY.json').read_text())
manifest={'master_original.json':'b35b0489e04df68fe8796a78329616703137a54317285015891d98ae345cb062','master_address_index.json':'a7e3010324e82e82673d77f23e07324cf5f9bda6da4c9e61ab750b92e9b15ea0','synthetic_reference_library.json':'a7e00ed99994f66691807ced836b93184980782e93282c938ea1ab98645a11bc'}
for n,h in manifest.items():assert hashlib.sha256((root/n).read_bytes()).hexdigest()==h
orig=json.loads((root/'master_address_index.json').read_text())['rows'];syn=json.loads((root/'synthetic_reference_library.json').read_text())['rows'];rows=orig+syn
lab=np.ascontiguousarray([x['lab_d50_stored'] for x in orig]+[x['lab_d50_target'] for x in syn],dtype=np.float64);ids={r['hlc']:i for i,r in enumerate(rows)};groups=np.array(['original']*len(orig)+['p3' if 'display-p3' in r['libraries'] else 'prophoto' for r in syn]);N=len(rows);assert N==20115 and len(ids)==N
assert np.isfinite(lab).all() and (lab[:,0]>=0).all() and (lab[:,0]<=100).all() and (lab[:,1:]>=-128).all() and (lab[:,1:]<=127).all()
all_de=[];max_dev=max_lab=max_de=0;checked=0
for meta in inv:
 f=profiles/meta['file'];assert hashlib.sha256(f.read_bytes()).hexdigest()==meta['sha256'];p=lib.cmsOpenProfileFromFile(str(f).encode(),b'r');assert p
 lp=lib.cmsCreateLab4Profile(None);fmt=lib.cmsFormatterForColorspaceOfProfile(p,2,0);assert (fmt>>3)&15==3
 a=lib.cmsCreateTransform(lp,0x4a0018,p,fmt,1,0x100);b=lib.cmsCreateTransform(p,fmt,lp,0x4a0018,1,0x100);assert a and b
 dev=np.empty((N,3),dtype=np.uint16);out=np.empty_like(lab);lib.cmsDoTransform(a,lab.ctypes.data,dev.ctypes.data,N);lib.cmsDoTransform(b,dev.ctypes.data,out.ctypes.data,N);assert np.isfinite(out).all();de=deltaE_ciede2000(lab,out);assert np.isfinite(de).all();all_de.append(de)
 for report in actual['references']:
  i=ids[report['reference']['reference']['hlc_address']];r=next(x for x in report['results'] if x['iccProfile']['sha256']==meta['sha256']);max_dev=max(max_dev,int(np.max(np.abs(dev[i].astype(int)-r['deviceValues']))));max_lab=max(max_lab,float(np.max(np.abs(out[i]-r['simulatedLab']))));max_de=max(max_de,float(abs(de[i]-r['deltaE00'])));checked+=1
 for t in (a,b):lib.cmsDeleteTransform(t)
 for v in (lp,p):lib.cmsCloseProfile(v)
assert max_dev==0 and max_lab<1e-8 and max_de<1e-8
D=np.array(all_de);assert D.shape==(38,20115);best=D.min(axis=0);npass=(D<=2).sum(axis=0)
result={'native_lcms_version':lib.cmsGetEncodedCMMversion(),'scope':'native batch only; sampled JS/WASM agreement, not a full browser run','references':N,'profiles':len(inv),'calculations':D.size,'failed':0,'intent':'relative colorimetric','bpc':False,'groups':{},'sample_crosscheck':{'checks':checked,'max_device_code_difference':max_dev,'max_lab_component_difference':max_lab,'max_de00_difference':max_de}}
for g in ['original','p3','prophoto','all']:
 m=groups==g if g!='all' else np.ones(N,bool);result['groups'][g]={'count':int(m.sum()),'at_least_one_le2':int((best[m]<=2).sum()),'no_profile_le2':int((best[m]>2).sum()),'at_least_one_le1':int((best[m]<=1).sum()),'all_38_le2':int((npass[m]==38).sum()),'worst_best_deltaE00':float(best[m].max())}
print(json.dumps(result,indent=2))
