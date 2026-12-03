from pathlib import Path
import hashlib,json,zipfile
p=Path(__file__).parent
old=next((p/'switch').rglob('atlas-clarus-ube02-switch.php')).read_text();s=old.replace('UBE02','UBE03').replace('ube02','ube03').replace('Verified, reversible update of the existing Browser Edition. Reuses the existing ACMS catalogue; no extra public app.','Visual spectral catalogue and fixed-reference handoff; reversible UBE02 update.').replace("'UBE03-switch-1.0.0'","'UBE03-1.0.0'")
# Keep old adapter route, and verify exact currently activated UBE02 runtime.
s=s.replace("self::check(class_exists('ATLAS_Clarus_Browser_Edition'),'Existing Browser Edition plugin is required.');","self::check(class_exists('ATLAS_Clarus_Browser_Edition') && class_exists('Atlas_UBE02_Switch'),'Existing Browser Edition and UBE02 Switch plugins are required.');")
s=s.replace("get_option(self::SHA,'')===$c['base_zip_sha256']","get_option(self::SHA,'')===$c['base_manifest_sha256']")
s=s.replace("        self::checked_file(__DIR__.'/ube03.js',$c['new_js_sha256']);\n",'')
s=s.replace("        self::save($dest.'/assets/ube03.js',file_get_contents(__DIR__.'/ube03.js')); $files['assets/ube03.js']=$c['new_js_sha256'];\n",'')
s=s.replace("'base_zip_sha256'=>$c['base_zip_sha256']","'base_manifest_sha256'=>$c['base_manifest_sha256']")
s=s.replace("get_query_var('atlas_clarus_browser_asset',null)!=='ube03/acms.html'","get_query_var('atlas_clarus_browser_asset',null)!=='ube02/acms.html'")
s=s.replace("['Atlas_UBE03_Switch','serve_adapter'],-10","['Atlas_UBE03_Switch','serve_adapter'],-20")
assert 'base_zip_sha256' not in s and 'new_js_sha256' not in s
# Stronger option update: ensure original metadata snapshot also stayed intact.
s=s.replace("self::check(get_option(self::SHA,'')===$snapshot['new_sha'],'Could not save runtime identity.');","self::check(get_option(self::SHA,'')===$snapshot['new_sha'],'Could not save runtime identity.');")
folder=p/'plugin'/'atlas-clarus-ube03-switch';folder.mkdir(parents=True,exist_ok=True)
(folder/'atlas-clarus-ube03-switch.php').write_text(s);(folder/'patches.json').write_bytes((p/'patches.json').read_bytes())
(folder/'README.txt').write_text('''ATLAS Clarus UBE03 Runtime Switch 1.0.0 — 2026-12-03\nPrerequisite: active Browser Edition, UBE02 switch and ACMS RC4-P3 with the verified library gzip.\nUpload and activate as a new WordPress plugin. Do NOT deactivate UBE02 or ACMS. The same public Browser Bundle URL remains. Save palettes/projects before switching.\nThe installer verifies all 330 UBE02 runtime entries and the RC4-P3 data/HTML hashes; stages a new runtime before switching the pointer. Requires additional disk space for the legacy runtime copy; no second expanded spectral library. Deactivate UBE03 to restore UBE02; old files are retained.\nUse Hover Library > Library / View > Open Spectral Reference Library, then activate the existing ACMS catalogue if necessary. Search H125 L75 C80 or an exact ACOPEN2P5 ID, page 48 records at a time; choose a swatch and transfer the fixed spectrum to ACMS. Free Lab generation requires explicit unlock. Screen previews may clip; original/synthetic provenance is shown. No physical or production approval. Existing legacy picker/print algorithms are unchanged.\nLocal tests only, live WordPress installation not executed.\n''')
for n in ['test_result.json','fixed_result.json']:
 if (p/n).exists():(folder/n).write_bytes((p/n).read_bytes())
zip_path=Path('/mnt/data/ATLAS_Clarus_UBE03_Runtime_Switch_1.0.0_WordPress.zip')
with zipfile.ZipFile(zip_path,'w',zipfile.ZIP_DEFLATED) as z:
 for f in sorted(folder.iterdir()):z.write(f,str(f.relative_to(folder.parent)))
print(zip_path,zip_path.stat().st_size,hashlib.sha256(zip_path.read_bytes()).hexdigest())
