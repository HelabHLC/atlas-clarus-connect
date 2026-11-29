/* SPDX-License-Identifier: GPL-2.0-or-later */
const fs=require('fs'),vm=require('vm'),crypto=require('crypto'),assert=require('node:assert/strict'),path=require('path');
const assets=n=>fs.readFileSync(__dirname+'/assets/'+n,'utf8');
const box={console,WebAssembly,TextDecoder,TextEncoder,Uint8Array,DataView,Float64Array,Uint16Array,ArrayBuffer,atob,setTimeout,clearTimeout,performance,crypto:crypto.webcrypto};box.window=box;vm.createContext(box);
for(const n of ['lcms-worker.js','rc36-byos-lab-worker.js','rc36-byos-profile-registry.js','rc36-byos-lab-card.js','rc365-media.js','public-cxf-data.js'])vm.runInContext(assets(n),box);
box.document={querySelector:id=>({textContent:JSON.stringify(assets(id.includes('print')?'lcms-worker.js':'rc36-byos-lab-worker.js'))})};
box.Blob=Blob;box.URL={createObjectURL:()=> 'mock-worker',revokeObjectURL:()=>{}};
box.Worker=class{terminate(){}postMessage(job){box.ATLAS_RC36_LAB_ROUNDTRIP(job).then(result=>this.onmessage({data:{type:'rc36-lab-result',result}}),e=>this.onmessage({data:{type:'error',message:e.message}}))}};
const api=box.ATLAS_RC36_BYOS,media=box.ATLAS_RC365_MEDIA;
const workerDoc=box.document;delete box.document;vm.runInContext(assets('rc36-wide-gamut-integration.js'),box);box.document=workerDoc;

(async()=>{
const dir=process.argv[2], profileDir=process.argv[3], cmykPath=process.argv[4];const names=['master_original.json','master_address_index.json','synthetic_reference_library.json'];
const cat=await box.ATLAS_RC36_WIDE_GAMUT.load(names.map(n=>new File([fs.readFileSync(path.join(dir,n))],n)));assert.equal(cat.count,20115);assert.equal(cat.collisions,9);
const original=JSON.parse(fs.readFileSync(path.join(dir,names[1]))).rows,synthetic=JSON.parse(fs.readFileSync(path.join(dir,names[2]))).rows;
let coverage={original:0,p3:0,prophoto:0};for(const r of [...original,...synthetic]){const matches=cat.find(r.hlc);assert.equal(matches.length,1);const rec=box.ATLAS_RC36_WIDE_GAMUT.record(matches[0]);media.assertReference(rec);assert.equal(rec.reference.address6,r.address6);assert.equal(cat.find(r.address6)[0].hlc,r.hlc);assert.equal(rec.reference.kind,r.kind);assert.equal(JSON.stringify(rec.reference.master_lab),JSON.stringify(r.lab_d50_stored||r.lab_d50_target));assert.equal(rec.evidence.productionApproval,false);assert.equal(rec.evidence.physicalProofMeasured,false);if(r.kind==='ORIGINAL_MASTER_REFERENCE')coverage.original++;else if(r.libraries.includes('display-p3'))coverage.p3++;else coverage.prophoto++;}assert.deepEqual(coverage,{original:13283,p3:3237,prophoto:3595});
const inv=JSON.parse(fs.readFileSync(__dirname+'/EPSON_TEST_INVENTORY.json'));for(const x of inv){let b=fs.readFileSync(path.join(profileDir,x.file));assert.equal(crypto.createHash('sha256').update(b).digest('hex'),x.sha256);await api.add(new File([b],x.file))}assert.equal(api.list().length,38);
const refs=['H125_L075_C080','H020_L060_C090','H055_L060_C125'];const results=[];for(const h of refs){const rec=box.ATLAS_RC36_WIDE_GAMUT.record(cat.find(h)[0]);const before=JSON.stringify(rec);const out=await media.compare(rec,2);assert.equal(out.successCount,38);assert.equal(out.failedCount,0);assert(out.complete);assert.equal(JSON.stringify(out.reference),before);assert.equal(JSON.stringify(rec),before);assert(out.results.every((x,i)=>x.rank===i+1&&x.withinTolerance===(x.deltaE00<=2)&&x.productionApproval===false&&x.physicalProof==='NOT_MEASURED'&&(!i||out.results[i-1].deltaE00<=x.deltaE00)));results.push(out)}
const b=fs.readFileSync(cmykPath);await api.add(new File([b],'PSOcoated_v3.icc'));const rec=box.ATLAS_RC36_WIDE_GAMUT.record(cat.find(refs[0])[0]);const mixed=await media.compare(rec,2);assert.equal(mixed.successCount,39);assert(mixed.results.some(x=>x.deviceChannelOrder.length===4));const bad=JSON.parse(JSON.stringify(rec));bad.reference.lab_basis='SYNTHETIC_TARGET_D50';await assert.rejects(media.compare(bad,2),/provenance/);
console.log(JSON.stringify({coverage,references:results,mixed},null,2));
})().catch(e=>{console.error(e);process.exitCode=1});
