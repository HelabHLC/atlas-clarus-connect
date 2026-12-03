/* UBE03 paged read-only view over the active public ACMS catalogue. GPL-2.0-or-later. */
function browseReferences(query='',family='all',page=0){
 if(!['PUBLIC_13283','INDEPENDENT_RC1_171658'].includes(scope))throw Error('Select a public reference pool first');
 if(typeof query!=='string'||query.length>128||!['all','original','synthetic'].includes(family)||!Number.isSafeInteger(page)||page<0)throw Error('Invalid search');
 const q=query.trim().toUpperCase(),axes=/^(?:[HLC]\d+(?:\.\d+)?)(?:[\s_]+[HLC]\d+(?:\.\d+)?)*$/.test(q)?q.split(/[\s_]+/):null;
 const match=b=>{if(family==='original'&&b.kind!=='ORIGINAL_HLC'||family==='synthetic'&&b.kind!=='SYNTHETIC_OPEN_GRID')return false;if(!q)return true;if(axes){let id=b.id.split('::').pop();return axes.every(a=>{let m=id.match(new RegExp('(?:^|_)'+a[0]+'(\\d+(?:\\.\\d+)?)(?:_|$)'));return m&&Number(m[1])===Number(a.slice(1))})}return b.id.toUpperCase().includes(q)||b.sid.includes(q)};
 const size=48;let total=0,rows=[];for(const b of catalogue){if(!match(b))continue;let i=total++;if(i>=page*size&&i<(page+1)*size)rows.push({id:b.id,kind:b.kind,lab:b.lab.slice(),preview:root.ACMS.hex(b.lab),generation_method:b.generation_method??null})}return {scope,count:catalogue.length,total,page,size,rows};
}
