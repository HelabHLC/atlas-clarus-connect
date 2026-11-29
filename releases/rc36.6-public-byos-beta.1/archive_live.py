"""Read only the already-public RC36.6 runtime; fail closed on every mismatch."""
from pathlib import Path, PurePosixPath
from urllib.request import Request, urlopen
import hashlib, re, zipfile, zlib, json, shutil
import sys

BASE = "https://arbe-lambda-star.com/atlas-clarus-rc36-6-public-byos/"
ROOT = Path(__file__).resolve().parent
RUNTIME = ROOT / "runtime"
OUT = Path(sys.argv[1]).resolve() if len(sys.argv)>1 else ROOT / "artifacts"
LIST_SHA = "5323353391c18028e0b1d2b031d4796a99105ad26b8276a5f026759449f653f8"
RUNTIME_SHA = "eb68f5ecb441dbc489126e117037b07cd24741febc739cceeb92aef9cda85753"
INSTALLER_SHA = "8a9e119352cea6f5bd69e6ec0fd81cf9ff45f059c3c9eb77d1e69c869e7fb407"
ADAPTER_SHA = "38c8768232263f74e332ac36ae531249b38ff6b966dc02c997202cbfd8bad5a1"
PREFIX = "atlas-clarus-rc36-6-public-byos/"
GUARD = b"<?php http_response_code(404); exit; __halt_compiler();"
README = b"ATLAS Clarus RC36.6 Public BYOS Beta candidate. Independent route /atlas-clarus-rc36-6-public-byos/. Install, activate, Tools > ATLAS Clarus RC36.6 \xe2\x80\x93 Public BYOS Beta, verify and enable admin preview. Publish only after owner acceptance. Separate options; RC36.3 unchanged."
def digest(data): return hashlib.sha256(data).hexdigest()
def get(path, expected):
    req = Request(BASE + path, headers={"User-Agent":"ATLAS-Clarus-release-verifier/1.0", "Accept-Encoding":"identity"})
    with urlopen(req, timeout=90) as r:
        if r.status != 200 or r.geturl() != BASE + path: raise ValueError("Unexpected response: "+path)
        data = r.read(12_000_001)
    if len(data)>12_000_000 or digest(data)!=expected: raise ValueError("SHA-256 mismatch: "+path)
    return data

def archive():
    raw = get("SHA256SUMS.txt", LIST_SHA)
    entries = []
    for line in raw.decode("ascii").splitlines():
        m = re.fullmatch(r"([a-f0-9]{64})  ([A-Za-z0-9_./-]+)",line)
        if not m: raise ValueError("Invalid checksum line")
        sha,name=m.groups()
        p=PurePosixPath(name)
        if p.is_absolute() or any(v in (".","..","") for v in name.split("/")) or name=="SHA256SUMS.txt" or name.lower().endswith((".icc",".icm",".pkl",".exe",".php")):
            raise ValueError("Forbidden payload path: "+name)
        entries.append((name,sha))
    if len(entries)!=45 or len({n for n,_ in entries})!=45: raise ValueError("Wrong inventory")
    if any(n.rsplit("/",1)[-1] in ("master_original.json","master_address_index.json","synthetic_reference_library.json") for n,_ in entries): raise ValueError("Private input")
    stage=ROOT/"runtime.partial"
    if stage.exists(): shutil.rmtree(stage)
    stage.mkdir()
    for name,sha in entries:
        target=stage/name; target.parent.mkdir(parents=True,exist_ok=True)
        target.write_bytes(get(name,sha))
        print("Verified",name,flush=True)
    (stage/"SHA256SUMS.txt").write_bytes(raw)
    manifest=json.loads((stage/"MANIFEST.json").read_bytes())
    if manifest["version"]!="RC36.6-public-byos-beta.1" or manifest["public_cxf_reference_count"]!=13283 or manifest["private_extension_bundled"] or manifest["icc_profile_binaries_bundled"]!=0: raise ValueError("Manifest scope")
    if RUNTIME.exists(): shutil.rmtree(RUNTIME)
    stage.rename(RUNTIME)
    return [n for n,_ in entries]+["SHA256SUMS.txt"]

def write_entry(z,name,data,seconds,attrs):
    i=zipfile.ZipInfo(name,(2026,11,29,11,1,seconds))
    i.create_system=3; i.external_attr=attrs
    z.writestr(i,data,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)

def package(names):
    OUT.mkdir(parents=True,exist_ok=True)
    runtime=OUT/"ATLAS_Clarus_RC36.6_Public_BYOS_Beta_Runtime.zip"
    installer=OUT/"ATLAS_Clarus_RC36.6_Public_BYOS_Beta_Installer.zip"
    print("zlib",zlib.ZLIB_RUNTIME_VERSION,flush=True)
    with zipfile.ZipFile(runtime,"w") as z:
        for name in names:
            secs=22 if name in ("SHA256SUMS.txt","VALIDATION.json") else 10 if name=="test_profile_sources.cjs" else 12
            write_entry(z,name,(RUNTIME/name).read_bytes(),secs,0x81a40000)
    if digest(runtime.read_bytes())!=RUNTIME_SHA:
        runtime.unlink()
        raise ValueError("Repacked runtime not byte-identical; original must be uploaded manually")
    adapter=(ROOT/"wordpress"/(PREFIX.strip("/")+".php")).read_bytes()
    if digest(adapter)!=ADAPTER_SHA: raise ValueError("Adapter SHA-256 mismatch")
    with zipfile.ZipFile(installer,"w") as z:
        for n,b in [
            ("LICENSE.txt",(RUNTIME/"licenses/GPL-2.0-or-later.txt").read_bytes()),
            (PREFIX.strip("/")+".php",adapter),
            ("readme.txt",README),
            ("runtime/rc36-6-public-byos.php",GUARD+runtime.read_bytes())
        ]: write_entry(z,PREFIX+n,b,28,0x1800000)
    if digest(installer.read_bytes())!=INSTALLER_SHA:
        installer.unlink()
        raise ValueError("Repacked installer not byte-identical; original must be uploaded manually")
    (OUT/"SHA256SUMS.txt").write_text(f"{RUNTIME_SHA}  {runtime.name}\n{INSTALLER_SHA}  {installer.name}\n",encoding="ascii")
    print("Both exact original ZIP fingerprints reproduced")

if __name__=="__main__":
    names=archive()
    if "--snapshot-only" not in sys.argv: package(names)
