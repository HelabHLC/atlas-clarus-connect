from pathlib import Path
from playwright.sync_api import sync_playwright,expect
import json
p=Path(__file__).parent;checks=[];errors=[]
def check(s):checks.append(s);print(s,flush=True)
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox','--disable-dev-shm-usage']);pg=b.new_page(viewport={'width':1500,'height':1000},accept_downloads=True);pg.set_default_timeout(12000);pg.on('pageerror',lambda e:errors.append(str(e)))
 parent=(p/'index_test.html').read_text().replace("const online=location.protocol==='https:'&&location.hostname==='arbe-lambda-star.com';","const online=true;").replace('frame.src=canonical;','frame.srcdoc=window.__acmsFixture;window.__frameStarts=(window.__frameStarts||0)+1;')
 child=(p/'acms_test.html').read_text().replace('includes(location.protocol)','includes(testLocation.protocol)').replace('location.href);if(url.origin!==location.origin)','testLocation.href);if(url.origin!==testLocation.origin)')
 fixture='''<script>const testLocation=new URL('https://arbe-lambda-star.com/atlas-clarus-browser-bundle/ube02/acms.html');window.mockRequests=[];window.fetch=async (url,options)=>{mockRequests.push(String(url));return new Response(document.getElementById('fixtureFile').files[0].stream());};</script><input type="file" id="fixtureFile" style="display:none">'''
 child=child.replace('<body>','<body>'+fixture,1)
 pg.set_content(parent,wait_until='load',timeout=90000);pg.evaluate('(s)=>window.__acmsFixture=s',child);expect(pg.locator('#picker')).to_have_class('view active');assert not pg.evaluate('window.__frameStarts');check('legacy start, no download')
 pg.locator('#primary-nav a[href="#library"]').click();pg.locator('#ube03-view').select_option('open');expect(pg.locator('#ube03-status')).to_contain_text('activate');check('extended mode without active session')
 pg.locator('#ube03-activate').click();f=pg.frame_locator('#ube-acms-frame');expect(f.locator('#poolStatus')).to_contain_text('13,283',timeout=60000);f.locator('#fixtureFile').set_input_files(str(p/'library.gz'));f.locator('#openOnline').click();expect(f.locator('#poolStatus')).to_contain_text('171,658',timeout=120000);check('real gzip import with fixture transport')
 pg.locator('#primary-nav a[href="#library"]').click();expect(pg.locator('#ube03-status')).to_contain_text('171,658 matching');assert pg.locator('#ube03-grid button').count()==48;check('48 paged previews from shared pool')
 first=pg.locator('#ube03-grid button').first.get_attribute('data-ref');pg.locator('#ube03-next').click();assert pg.locator('#ube03-grid button').first.get_attribute('data-ref')!=first;pg.locator('#ube03-prev').click();assert pg.locator('#ube03-grid button').first.get_attribute('data-ref')==first;check('pagination')
 pg.locator('#ube03-family').select_option('synthetic');expect(pg.locator('#ube03-status')).to_contain_text('158,375 matching');check('synthetic family count')
 pg.locator('#ube03-family').select_option('original');expect(pg.locator('#ube03-status')).to_contain_text('13,283 matching');check('original family count')
 pg.locator('#ube03-family').select_option('all');pg.locator('#ube03-query').fill('H125 L75 C80');pg.locator('#ube03-search').click();expect(pg.locator('#ube03-grid button[data-ref="H125_L075_C080"]')).to_be_visible();check('numeric HLC search')
 rid='ACOPEN2P5::H000.0_L002.5_C002.5';pg.locator('#ube03-query').fill(rid);pg.locator('#ube03-search').click();expect(pg.locator('#ube03-grid button')).to_have_count(1);pg.locator('#ube03-grid button').click();expect(pg.locator('#ube03-detail svg')).to_be_visible();expect(pg.locator('#ube03-detail')).to_contain_text('SID6:');check('synthetic detail and real spectral plot')
 ref=pg.evaluate('(id)=>document.querySelector("#ube-acms-frame").contentWindow.ATLAS_RC376.lookupReference(id)',rid);assert len(ref['reflectance'])==36
 pg.locator('#ube03-detail').get_by_role('button',name='Use fixed spectrum in ACMS').click();expect(f.locator('#ube03-lock')).to_contain_text(rid);assert f.locator('#l').get_attribute('readonly') is not None;check('fixed spectrum handoff and read-only Lab')
 f.locator('#go').click();expect(f.locator('#status')).to_contain_text('Completed',timeout=120000);expect(f.locator('#identity')).to_contain_text(ref['sid6']);check('fixed formulation calculation completed')
 with pg.expect_download() as dl:f.locator('#save').click()
 d=dl.value;d.save_as(str(p/'fixed_result.json'));r=json.loads((p/'fixed_result.json').read_text());print('result keys',r.keys(),flush=True);assert r['reference']['reflectance']==ref['reflectance'];assert r['reference']['sid6']==ref['sid6'] and r['reference']['selected_id']==rid and r['production_release']==False;check('export preserves all 36 values, SID6 and ID')
 f.locator('#ube03-unlock').click();assert f.locator('#l').get_attribute('readonly') is None;check('explicit unlock restores free Lab')
 pg.locator('#primary-nav a[href="#library"]').click();pg.locator('#ube03-query').fill('H125');pg.locator('#ube03-search').click();pg.screenshot(path=str(p/'preview.png'));assert pg.evaluate('document.querySelector("#ube-acms-frame").contentWindow.mockRequests.length')==1;assert pg.evaluate('window.__frameStarts')==1;check('single shared frame and download')
 pg.locator('#ube03-view').select_option('core');expect(pg.locator('#colour-grid')).to_be_visible();assert pg.evaluate('ATLAS_CLARUS_DATA.colors.length')==13283;check('legacy view and master retained')
 pg.locator('#ube-acms-nav').click();f.locator('#poolReset').click();expect(f.locator('#poolStatus')).to_contain_text('13,283');pg.locator('#primary-nav a[href="#library"]').click();pg.locator('#ube03-view').select_option('open');pg.locator('#ube03-family').select_option('synthetic');expect(pg.locator('#ube03-status')).to_contain_text('0 matching');check('reset removes extended rows')
 assert not errors,errors;b.close()
(p/'test_result.json').write_text(json.dumps({'checks':checks,'page_errors':errors,'environment':'Chromium local srcdoc; simulated deployment origin and transport; actual gzip bytes','passed':True},indent=2));print('PASS',len(checks))
