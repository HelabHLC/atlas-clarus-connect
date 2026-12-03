/* ATLAS Clarus UBE02, GPL-2.0-or-later. Shared ACMS session, no duplicate catalogue. */
(function(){'use strict';
 const $=id=>document.getElementById(id), frame=$('ube-acms-frame'), status=$('ube-shared-status'), out=$('ube-shared-result');
 const online=location.protocol==='https:'&&location.hostname==='arbe-lambda-star.com';
 const canonical='/wp-content/plugins/atlas-clarus-acms-public/runtime/ACMS_Public_Research_Beta.html';
 let started=false, pending=null;
 function engine(){try{return frame.contentWindow.location.origin===location.origin?frame.contentWindow.ATLAS_RC376:null}catch(_){return null}}
 function setStatus(s){status.textContent=s}
 function start(){if(!online){setStatus('Online ACMS requires the hosted ATLAS Clarus site. Existing offline functions remain available.');return false}if(!started){started=true;frame.src=canonical;setStatus('Opening shared ACMS session…')}return true}
 function scope(){const api=engine();if(!api)return null;try{return api.getScope()}catch(_){return null}}
 function refresh(){let s=scope();if(!s)return;setStatus(`${s.count.toLocaleString('en-US')} · ${s.scope} · ${typeof engine().lookupReference==='function'?'shared lookup ready':'lookup adapter requires ACMS update'}`);}
 function open(){if(location.hash==='#acms')start()}
 frame.addEventListener('load',()=>{refresh();if(pending){let id=pending;pending=null;lookup(id)}});
 window.addEventListener('hashchange',open);open();
 $('ube-shared-open').onclick=()=>{if(start())location.hash='acms'};
 $('ube-shared-activate').onclick=()=>{if(!start())return;location.hash='acms';setStatus('Use Activate extended reference library in ACMS. The same catalogue is then available for lookup here.')};
 $('ube-shared-refresh').onclick=refresh;
 function lookup(id){out.textContent='';if(!/^(?:H\d{3}_L\d{3}_C\d{3}|ACOPEN2P5::[A-Za-z0-9_.:-]{1,100})$/.test(id)){out.textContent='Enter an exact HLC or ACOPEN2P5 reference ID.';return}if(!start())return;const api=engine();if(!api){pending=id;out.textContent='Opening shared catalogue…';return}refresh();if(typeof api.lookupReference!=='function'){out.textContent='The ACMS lookup adapter is not yet installed.';return}try{const r=api.lookupReference(id);if(!r){out.textContent='Reference not found in the active shared catalogue.';return}out.textContent=JSON.stringify(r,null,2)}catch(e){out.textContent='Lookup rejected: '+e.message}}
 $('ube-shared-lookup').onclick=()=>lookup($('ube-shared-id').value.trim());
 window.addEventListener('atlas-ube-master-selected',e=>{const id=e.detail;if(typeof id==='string'&&/^H\d{3}_L\d{3}_C\d{3}$/.test(id))$('ube-shared-id').value=id});
 window.addEventListener('focus',refresh);window.addEventListener('hashchange',refresh);
})();
