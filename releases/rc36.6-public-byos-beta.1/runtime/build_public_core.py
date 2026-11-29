#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later
"""Derive public projection solely from exact freeFarbe CxF; no legacy/master RGB data."""
import hashlib,json,math,re,sys,xml.etree.ElementTree as ET
from pathlib import Path
BASE=Path(__file__).parent
p=BASE/'source/HLC-Colour-Atlas-XL_SpectralData_v1-2.cxf'
b=p.read_bytes();sha=hashlib.sha256(b).hexdigest()
assert sha=='b385b04067eeb7883c3178e37c2b4d0c2f03e24216ad425bc239b139efd75eab'
ns={'c':'http://colorexchangeformat.com/CxF3-core'}
rows=[]; names=set();w=list(range(380,731,10))
for o in ET.fromstring(b).findall('.//c:Object',ns):
    n=o.attrib['Name'];assert re.fullmatch(r'H\d{3}_L\d{3}_C\d{3}',n) and n not in names; names.add(n)
    sp=o.find('.//c:ReflectanceSpectrum',ns); assert sp.attrib['StartWL']=='380'
    r=list(map(float,sp.text.split()));assert len(r)==36 and all(math.isfinite(x) and 0<=x<=1 for x in r)
    rows.append([n,r])
assert len(rows)==13283
payload={'schema':'atlas-clarus-public-cxf-projection/0.1','source_sha256':sha,'source':'freieFarbe e.V. · HLC Colour Atlas XL v1.2 · optimized CxF','wavelength_nm':w,'rows':rows}
(BASE/'assets/public-cxf-data.js').write_text('/* Copyright (c) freieFarbe e.V. — modified data projection: XML converted to JS, no spectral values changed. zlib; see licenses. */\nwindow.ATLAS_PUBLIC_CXF='+json.dumps(payload,separators=(',',':'),ensure_ascii=False)+';\n',encoding='utf-8')
print('PASS: 13283 unique original CxF references, 36 unchanged values each')
