/* Local-only BYOS staging panel. No profile upload or ICC calculation. */
(function(root){
  'use strict';
  function mount(){
    const api=root.ATLAS_RC36_BYOS;
    if(!api||document.getElementById('rc36-byos-panel'))return;
    const d=document.createElement('details');d.id='rc36-byos-panel';d.open=true;d.style.cssText='margin:12px;padding:12px;border:1px solid #8493a0;border-radius:8px;max-width:100%;overflow-wrap:anywhere';
    const summary=document.createElement('summary');summary.textContent='Open DCM · Eigene ICC-Profile / Bring your own profiles';d.append(summary);
    const p=document.createElement('p');p.textContent='1. ICC-Profile beziehen oder vorhandene Profile verwenden. 2. ICC-Dateien auswählen (bis zu 48 RGB-/CMYK-Druckerprofile, insgesamt 192 MiB). 3. HLC-Farbe suchen, Open DCM Karte öffnen und Profile vergleichen. Alle Dateien bleiben lokal. / Get profiles, import, choose a colour, compare.';d.append(p);
    const sources=document.createElement('p');
    const epson=document.createElement('a');epson.href="https://epson.com/Support/Printers/Single-Function-Inkjet-Printers/SureColor-Series/Epson-SureColor-P9000-Commercial-Edition/s/SPT_SCP9000CE?review-filter=Windows+10+64-bit";epson.target='_blank';epson.rel='noopener noreferrer';epson.textContent='Epson-Profile beziehen · Commercial / Violet (Hersteller)';sources.append(epson);
    const german=document.createElement('a');german.href="https://www.epson.de/de_DE/support/sc/epson-surecolor-sc-p9000/s/s1439";german.target='_blank';german.rel='noopener noreferrer';german.textContent=' · Epson Deutschland';sources.append(german);d.append(sources);
    const guide=document.createElement('p');guide.textContent='Epson: Unter Downloads das Betriebssystem wählen, Treiber oder ICC Profiles öffnen. ICC-/ICM-Dateien aus dem Herstellerpaket entpacken oder aus dem installierten Farbprofilordner wählen. Windows: C:/Windows/System32/spool/drivers/color. Mac: /Library/ColorSync/Profiles. Keine EXE-Datei in Clarus importieren. Auch eigene Druckerprofile anderer Hersteller sind möglich. Herstellerbedingungen beachten.';d.append(guide);
    const file=document.createElement('input');file.type='file';file.accept='.icc,.icm';file.multiple=true;file.setAttribute('aria-label','Local ICC output profile');d.append(file);
    const list=document.createElement('select');list.setAttribute('aria-label','Select local ICC profile');d.append(list);
    const status=document.createElement('p');status.setAttribute('role','status');d.append(status);
    const clear=document.createElement('button');clear.type='button';clear.textContent='Profile entfernen / Clear profiles';d.append(clear);
    const research=document.createElement('a');research.href='research/index.html';research.target='_blank';research.rel='noopener';research.textContent='Colour Advisory & Spectral Lab (Research Beta)';research.style.display='block';d.append(research);
    function refresh(){list.replaceChildren();const m=api.selected();for(const x of api.list()){const o=document.createElement('option');o.value=x.sha256;o.textContent=x.name+' · '+x.deviceSpace.trim()+' · '+x.sha256.slice(0,12);list.append(o)}if(m)list.value=m.sha256;list.disabled=!m;status.textContent=m?api.list().length+' Profile · SHA-256: '+m.sha256+' · structural preflight only · calculation status belongs to each result':'No local profile selected';}
    file.addEventListener('change',async()=>{const files=Array.from(file.files);if(!files.length)return;file.disabled=true;clear.disabled=true;list.disabled=true;let failures=[];try{for(const f of files){try{await api.add(f)}catch(e){failures.push(f.name+': '+e.message)}}refresh();if(failures.length)status.textContent+=' · Abgelehnt: '+failures.join(' | ')}finally{file.value='';file.disabled=false;clear.disabled=false;list.disabled=!api.selected()}});
    list.addEventListener('change',()=>{api.select(list.value);refresh()});
    clear.addEventListener('click',()=>{api.clear();refresh()});
    refresh();document.body.prepend(d);
  }
  if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',mount,{once:true});else mount();
})(globalThis);
