/* ATLAS Clarus contributors. SPDX-License-Identifier: GPL-2.0-or-later */
(function(root){'use strict';
const intent='Relative colorimetric';
const supported=x=>['CMYK','RGB '].includes(x.deviceSpace);
function assertReference(record){
 const r=record?.reference,s=record?.spectral;
 if(!r||!s||!Array.isArray(r.master_lab)||r.master_lab.length!==3||!r.master_lab.every(Number.isFinite)||!Array.isArray(s.reflectance)||s.reflectance.length!==36||!s.reflectance.every(v=>Number.isFinite(v)&&v>=0&&v<=1)||record.evidence?.physicalProofMeasured!==false||record.evidence?.productionApproval!==false)throw Error('Invalid reference record');
 const publicRef=record.schema==='atlas-clarus-public-cxf-open-dcm/0.1'&&r.kind==='PUBLIC_CXF_REFERENCE'&&r.lab_basis==='NOMINAL_HLC_TARGET_D50_NOT_SPECTRAL_RECALCULATION';
 const privateRef=record.schema==='atlas-rc36-wide-gamut-open-dcm/0.1'&&record.master_sha256==='8283ab91b10f89ac758d09ecf5fb4d6343536600a06dd468b1cc1ecf4ec747c4'&&record.source?.origin==='PINNED_LOCAL_BYOS'&&((r.kind==='ORIGINAL_MASTER_REFERENCE'&&r.lab_basis==='STORED_MASTER_D50'&&Number.isInteger(r.atlas_row_id)&&r.atlas_row_id>=0&&r.atlas_row_id<13283)||(r.kind==='SYNTHETIC_REFERENCE_RESEARCH'&&r.lab_basis==='SYNTHETIC_TARGET_D50'&&r.atlas_row_id===null));
 if(!publicRef&&!privateRef)throw Error('Unsupported reference provenance');
}
async function compare(record,tolerance,onProgress=()=>{},filter='all'){
 if(!Number.isFinite(tolerance)||tolerance<=0||tolerance>100)throw Error('Toleranz muss > 0 und ≤ 100 sein');
 if(!['all','RGB ','CMYK'].includes(filter))throw Error('Invalid profile filter');
 assertReference(record);
 const api=root.ATLAS_RC36_BYOS, profiles=api.list().filter(x=>filter==='all'||x.deviceSpace===filter);
 if(!profiles.some(supported))throw Error('Zuerst lokale RGB- oder CMYK-Ausgabeprofile laden');
 const signature=()=>api.list().map(x=>x.sha256).sort().join('|');const initial=signature();
 const successes=[],failures=[];let done=0;
 for(const profile of profiles){
  if(signature()!==initial)throw Error('Profilbestand geändert; Vergleich erneut starten');
  try{
   if(!supported(profile))throw Error('Nicht unterstützter Ausgabefarbraum');
   const result=await root.ATLAS_RC36_LAB_CARD.calculateForProfile(record,profile,intent,null);
   if(!Number.isFinite(result.output.deltaE00))throw Error('Ungültiges ΔE00');
   successes.push(result.output);
  }catch(e){failures.push({profile,error:String(e.message||e)})}
  onProgress(++done,profiles.length);
 }
 if(signature()!==initial)throw Error('Profilbestand geändert; Vergleich erneut starten');
 successes.sort((a,b)=>a.deltaE00-b.deltaE00||(a.iccProfile.sha256<b.iccProfile.sha256?-1:1));
 return {schema:'atlas-clarus-media-comparison/0.1',reference:JSON.parse(JSON.stringify(record)),renderingIntent:intent,bpc:false,tolerance,criterion:'deltaE00 <= user tolerance',scope:'LOCAL_IMPORTED_PROFILES_ONLY',referenceScope:record.reference.kind,filter,profileCount:profiles.length,successCount:successes.length,failedCount:failures.length,complete:failures.length===0,results:successes.map((x,i)=>({...x,rank:i+1,withinTolerance:x.deltaE00<=tolerance,mediaIdentity:'PROFILE_DESCRIPTION_ONLY_NOT_VERIFIED'})),failures,physicalProof:'NOT_MEASURED',productionApproval:false};
}
function mount(target,record,download){
 const doc=target.document,box=doc.createElement('section');box.style.cssText='border-top:2px solid #81918b;margin:24px 0;padding:16px 0;overflow-wrap:anywhere';
 const add=(tag,text,parent=box)=>{const x=doc.createElement(tag);x.textContent=text;parent.append(x);return x};
 add('h2','Medienvergleich · Media recommendation (Test)');add('p',record.reference.hlc_address+' · '+record.reference.kind+' · '+record.reference.lab_basis);if(record.reference.kind==='SYNTHETIC_REFERENCE_RESEARCH')add('p','Synthetisches Forschungsziel · keine gemessene Originalfarbe.');
 add('p','Vergleicht ausschließlich lokal geladene Ausgabeprofile. Sortiert nach berechnetem ΔE00 (relativ farbmetrisch, BPC aus). Profilname ist kein verifizierter Materialnachweis. Keine Druckfreigabe.');
 const label=add('label','Kundentoleranz ΔE00 ≤ ');const tol=doc.createElement('input');tol.type='number';tol.min='0.001';tol.max='100';tol.step='any';tol.value='2';tol.style.width='85px';label.append(tol);
 const fl=add('label',' · Profile: ');const filter=doc.createElement('select');for(const [v,t] of [['all','Alle'],['RGB ','RGB-Drucker'],['CMYK','CMYK']]){const o=add('option',t,filter);o.value=v}fl.append(filter);
 const go=add('button','Profile vergleichen');const status=add('p','Noch nicht berechnet');status.setAttribute('role','status');const list=add('div','');const save=add('button','Vergleich JSON');save.disabled=true;let saved=null;
 function reset(){saved=null;save.disabled=true;list.replaceChildren();status.textContent='Noch nicht berechnet'}
 tol.addEventListener('input',reset);filter.addEventListener('change',reset);
 go.onclick=async()=>{reset();go.disabled=tol.disabled=filter.disabled=true;try{
  const r=await compare(record,Number(tol.value),(n,total)=>{status.textContent=`Berechne ${n} / ${total} Profile …`},filter.value);saved=r;
  status.textContent=`${r.successCount} / ${r.profileCount} berechnet · ${r.results.filter(x=>x.withinTolerance).length} innerhalb Toleranz · ${r.failedCount} Fehler. ${r.complete?'Vollständig.':'Unvollständig: keine globale Bestempfehlung.'}`;
  if(r.complete&&!r.results.some(x=>x.withinTolerance))add('p','Kein geladenes Profil innerhalb der gewählten Toleranz. Die Rangliste zeigt nur die kleinste rechnerische Abweichung.',list);
  const t=add('table','',list);t.style.cssText='border-collapse:collapse;width:100%;font-size:14px';const tr=add('tr','',t);for(const h of ['Rang','ICC-Profil / Medienhinweis','ΔE00','Ausgabe16','Toleranz'])add('th',h,tr).style.textAlign='left';
  for(const x of r.results){const row=add('tr','',t);for(const s of [String(x.rank),(x.iccProfile.description||x.iccProfile.name)+' · '+x.iccProfile.sha256.slice(0,12),x.deltaE00.toFixed(5),x.deviceChannelOrder.join('')+' '+x.deviceValues.join(' / '),x.withinTolerance?'innerhalb':'außerhalb']){const c=add('td',s,row);c.style.cssText='border-top:1px solid #bbb;padding:8px 4px;vertical-align:top'}}
  if(r.failures.length){add('h3','Nicht berechnet',list);for(const e of r.failures)add('p',e.profile.name+': '+e.error,list)}save.disabled=false;
 }catch(e){status.textContent='Vergleich abgebrochen: '+e.message}finally{go.disabled=tol.disabled=filter.disabled=false}};
 save.onclick=()=>{if(saved)download('ATLAS_Media_Comparison_'+record.reference.hlc_address+'.json',JSON.stringify(saved,null,2),'application/json')};doc.querySelector('main').append(box);
}
root.ATLAS_RC365_MEDIA=Object.freeze({compare,mount,assertReference});
})(globalThis);
