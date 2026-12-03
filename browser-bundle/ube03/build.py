from pathlib import Path
import hashlib,json,zipfile
p=Path(__file__).parent
h=lambda b:hashlib.sha256(b if isinstance(b,bytes) else b.encode()).hexdigest()
old=json.loads(next((p/'switch').rglob('patches.json')).read_text())
z=zipfile.ZipFile('/mnt/data/UBE02/ATLAS_Clarus_Browser_Edition_Test_0.1.7_DE_EN(1).zip')
base='atlas-clarus-browser-bundle/'
def apply(s,ops):
 for mode,a,b in ops:
  if mode=='one':assert s.count(a)==1,(a[:80],s.count(a));s=s.replace(a,b,1)
  else: i=s.rindex(a);s=s[:i]+b+s[i+len(a):]
 return s
orig=z.read(base+'index.html').decode(); index=apply(orig,old['patches']['index.html']['ops']);assert h(index)==old['patches']['index.html']['after']
acms=Path('/mnt/data/UBE02_Switch/adapter.html').read_text();assert h(acms)==old['patches']['acms']['after']
ops=[['one','<details id="ube-shared-panel"', (p/'panel.html').read_text()+'<details id="ube-shared-panel"'],['last','</body>','<script id="ube03-visual-script">\n'+(p/'ube03.js').read_text()+'</script></body>']]
childops=[['one','root.ATLAS_RC376=Object.freeze({lookupReference,',(p/'browse.js').read_text()+'\nroot.ATLAS_RC376=Object.freeze({browseReferences,lookupReference,'],['one','<div class="lab"><label>L*','<p id="ube03-lock" role="status">Free Lab target · no selected spectrum locked</p><button id="ube03-unlock" type="button" hidden>Unlock / use free Lab target</button><div class="lab"><label>L*'],['one',"$('go').onclick=async()=>{",(p/'fixed.js').read_text()+"\n$('go').onclick=async()=>{"],['one',"let intelligent=$('optimisation').value==='intelligent';let r=await ACMS[intelligent?'adaptive':'solve'](profile,t,tol,$('joint').checked,{legacy:$('legacy').checked,progress:s=>txt('status',s)});", "let initial=await ube03Initial(t);let intelligent=!initial&&$('optimisation').value==='intelligent';let r=await ACMS[intelligent?'adaptive':'solve'](profile,t,tol,!initial&&$('joint').checked,{initial,legacy:!initial&&$('legacy').checked,progress:s=>txt('status',s)});if(initial){if(r.reference.sid6!==ube03Fixed.sid6||r.reference.sha256_float64le!==initial.card.reference.curve_sha256_float64le)throw Error('Fixed spectrum identity mismatch');r.reference.adjustment='fixed selected catalogue spectrum';r.reference.selected_id=ube03Fixed.id;}"],['one',"function poolDisplay(){let x=ATLAS_RC376.getScope();", "function poolDisplay(){let x=ATLAS_RC376.getScope();if(ube03Fixed&&ube03Fixed.scope!==x.scope)ube03Unlock();"]]
index3=apply(index,ops);acms3=apply(acms,childops)
(p/'index_test.html').write_text(index3);(p/'acms_test.html').write_text(acms3)
# exact previous UBE02 manifest recomputed, preserving legacy manifest entries
files={line.split(maxsplit=1)[1]:line.split(maxsplit=1)[0] for line in z.read(base+'SHA256SUMS.txt').decode().splitlines() if line.strip()}
for name in ['index.html','assets/app.js']:files[name]=old['patches'][name]['after']
files['assets/ube02.js']=old['new_js_sha256']
# PHP JSON_PRETTY_PRINT uses 4 spaces and unescaped slash; identical values and ordering
meta={'version':old['version'],'base_zip_sha256':old['base_zip_sha256'],'base_files_verified':old['base_files'],'acms_gzip_sha256':old['acms_gzip_sha256'],'shared_catalogue':'171658_OPTIONAL','base_master_rows':13283,'physical_proof':False}
files['UBE02_MANIFEST.json']=h(json.dumps(meta,indent=4)+'\n')
sums=''.join(f'{v}  {k}\n' for k,v in sorted(files.items()))
config={'version':'UBE03-1.0.0','base_manifest_sha256':h(sums),'base_files':len(files),'acms_gzip_sha256':old['acms_gzip_sha256'],'acms_gzip_size':old['acms_gzip_size'],'patches':{'index.html':{'before':h(index),'after':h(index3),'ops':ops},'acms':{'before':old['patches']['acms']['before'],'after':h(acms3),'ops':old['patches']['acms']['ops']+childops}}}
(p/'patches.json').write_text(json.dumps(config,indent=2));print('BASE',len(files),h(sums),'new index',h(index3),'new adapter',h(acms3))
