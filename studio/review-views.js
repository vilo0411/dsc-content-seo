/* Review views: type-aware summaries above the document and text-neutral decoration of the rendered body.
   Rule: decorate() must never add or remove text nodes inside the reader, because review comments are
   anchored by character offsets of reader.textContent. Labels added there use CSS attr() content only. */
(function(root){
'use strict';
const esc=v=>String(v??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const arr=v=>Array.isArray(v)?v:v==null||v===''?[]:[v];
const str=v=>v==null?'':typeof v==='object'?JSON.stringify(v):String(v);
const norm=v=>str(v).toLowerCase().normalize('NFC').replace(/^h2\s*:\s*/,'').replace(/[“”"'?.:!]/g,'').replace(/\s+/g,' ').trim();
const isOutline=path=>/\/1-outlines\/[^/]+\.md$/.test(path||'')&&!/\/Proposal-/.test(path);
const num=v=>{const n=parseInt(String(v??'').replace(/[^\d]/g,''),10);return Number.isFinite(n)?n:0;};

// Rendered H2 sections of the outline body (### H2: … under "Cấu trúc nội dung"), read from the Markdown source.
function outlineSections(content){
 const lines=String(content||'').split('\n'),out=[];let cur=null;
 for(const line of lines){
  const h=line.match(/^###\s+H2:\s*(.+)$/);
  if(h){cur={heading:h[1].trim(),target:0};out.push(cur);continue;}
  if(/^#{1,3}\s/.test(line)){cur=null;continue;}
  const t=cur&&line.match(/\*\*Target:\*\*\s*([\d.,]+)/);if(t)cur.target=num(t[1]);
 }
 return out;
}
function matchesH2(item,heading){const a=norm(item?.h2),b=norm(heading);return !!a&&!!b&&(a===b||b.includes(a)||a.includes(b));}

// ---- Visual_Plan (images) and Tool_Plan (calculators) -------------------------------------------------
const COMPONENTS={steps:'Các bước (cột)',stat:'Stat lớn',bars:'Bar ngang',compare:'So sánh 2 kịch bản',split:'Thanh chia phần',table:'Bảng',screenshot:'Ảnh chụp app',cover:'Ảnh bìa'};
const KINDS={cover:'Ảnh bìa',infographic:'Infographic',screenshot:'Ảnh chụp app'};
const NUM_TOKEN=/\d[\d.,]*(?:\s*(?:%|triệu|tỷ|nghìn|ngàn|đồng|VNĐ|năm|tháng|ngày|lần))?/gi;
const amount=v=>{const m=str(v).replace(/\./g,'').replace(',', '.').match(/-?\d+(?:\.\d+)?/);return m?Math.abs(parseFloat(m[0])):0;};
const bodyOf=content=>String(content||'').replace(/^---\n[\s\S]*?\n---\n/,'');
// Numbers drawn in an image must already exist in the outline (data table / H2 plan) — no invented figures.
const isCount=t=>/^\d{1,2}$/.test(t.trim())&&+t.trim()<=20;
function unknownNumbers(v,content){const body=bodyOf(content).toLowerCase(),out=new Set();
 for(const it of arr(v.items))for(const f of [it?.value,it?.label,it?.note])for(const t of str(f).match(NUM_TOKEN)||[]){const tok=t.trim().toLowerCase();if(!isCount(tok)&&!body.includes(tok))out.add(t.trim());}
 for(const t of str(v.title).match(NUM_TOKEN)||[]){const tok=t.trim().toLowerCase();if(!isCount(tok)&&!body.includes(tok))out.add(t.trim());}
 return [...out];}

function wfItems(v){return arr(v.items).map(x=>typeof x==='object'&&x?x:{label:str(x)});}
function wireframe(v,domain){
 const comp=COMPONENTS[v.component]?v.component:(v.kind==='cover'?'cover':v.kind==='screenshot'?'screenshot':'table');
 const items=wfItems(v),max=Math.max(1,...items.map(x=>amount(x.value)));
 if(comp==='cover')return `<div class="wf-wrap"><div class="wf wf-cover"><div class="wf-cover-l"><span class="wf-logo inv">LOGO</span>${v.eyebrow?`<span class="wf-pill">${esc(v.eyebrow)}</span>`:''}<div class="wf-display">${esc(v.title)}</div><div class="wf-stats">${items.slice(0,3).map(x=>`<div><b>${esc(x.value)}</b><small>${esc(x.label)}</small></div>`).join('')}</div></div><div class="wf-phone"><span></span><i>${esc(v.phone||'mockup điện thoại: số liệu của bài')}</i></div></div></div>`;
 let body='';
 if(comp==='steps')body=`<div class="wf-steps" style="--n:${Math.max(1,items.length)}">${items.map((x,i)=>`<div class="wf-card${i===items.length-1?' last':''}"><span class="wf-chip">${i+1}</span><b>${esc(x.label)}</b>${x.note?`<small>${esc(x.note)}</small>`:''}${x.value?`<em class="wf-tag">${esc(x.value)}</em>`:''}</div>`).join('')}</div>`;
 else if(comp==='stat')body=`<div class="wf-statrow">${items.map(x=>`<div class="wf-card"><small>${esc(x.label)}</small><div class="wf-num">${esc(x.value)}</div>${x.note?`<small>${esc(x.note)}</small>`:''}</div>`).join('')}</div>`;
 else if(comp==='bars')body=`<div class="wf-card wf-bars">${items.map(x=>`<div class="wf-barrow"><span>${esc(x.label)}</span><b>${esc(x.value)}</b><div class="wf-track"><i style="width:${Math.max(4,Math.round(amount(x.value)/max*100))}%"></i></div></div>`).join('')}</div>`;
 else if(comp==='compare')body=`<div class="wf-compare">${items.slice(0,2).map((x,i)=>{const down=x.trend?x.trend==='down':i===1;return `<div class="wf-card"><small>${esc(x.label)}</small><div class="wf-colzone ${down?'down':'up'}"><i style="height:${Math.max(18,Math.round(amount(x.value)/max*100))}%"></i></div><div class="wf-num sm">${esc(x.value)}</div>${x.note?`<small>${esc(x.note)}</small>`:''}</div>`;}).join('')}</div>`;
 else if(comp==='split'){const tot=items.reduce((s,x)=>s+amount(x.value),0)||1;body=`<div class="wf-card"><div class="wf-split">${items.map((x,i)=>`<i class="s${i%4}" style="flex:${Math.max(.05,amount(x.value)/tot)}"></i>`).join('')}</div>${items.map((x,i)=>`<div class="wf-legend"><i class="s${i%4}"></i><span>${esc(x.label)}</span><b>${esc(x.value)}</b></div>`).join('')}${v.conclusion?`<div class="wf-concl">${esc(v.conclusion)}</div>`:''}</div>`;}
 else if(comp==='screenshot')body=`<div class="wf-shot"><ol>${items.map(x=>`<li><b>${esc(x.label)}</b>${x.note?`<small>${esc(x.note)}</small>`:''}</li>`).join('')}</ol><div class="wf-card wf-screen"><span>${esc(v.screen||'Ảnh chụp màn hình app')}</span>${items.map((_,i)=>`<em style="top:${18+i*(64/Math.max(1,items.length))}%">${i+1}</em>`).join('')}</div></div>`;
 else body=`<div class="wf-card wf-table">${items.map(x=>`<div><span>${esc(x.label)}</span><b>${esc(x.value)}</b><small>${esc(x.note||'')}</small></div>`).join('')}</div>`;
 return `<div class="wf-wrap"><div class="wf"><div class="wf-head"><span class="wf-logo">LOGO</span>${v.eyebrow?`<span class="wf-eyebrow">${esc(v.eyebrow)}</span>`:''}</div><div class="wf-title">${esc(v.title)}</div>${v.subtitle?`<div class="wf-sub">${esc(v.subtitle)}</div>`:''}<div class="wf-body">${body}</div><div class="wf-foot"><span>${v.source?'Nguồn: '+esc(v.source):'<i>chưa ghi nguồn</i>'}</span><span>${esc(domain||'domain')}</span></div></div></div>`;
}
function visualCard(v,i,ctx){
 const id=str(v.id)||'IMG'+(i+1),miss=unknownNumbers(v,ctx.content),h2ok=v.kind==='cover'||ctx.sections.some(s=>matchesH2(v,s.heading));
 const size=v.kind==='cover'?'1000×600':'800×500';
 return `<article class="ov-visual" id="ov-vis-${esc(id)}"><header><span class="ov-vis-id">${esc(id)}</span><strong>${esc(KINDS[v.kind]||v.kind||'Ảnh')}</strong><small>${esc(COMPONENTS[v.component]||v.component||'')} · ${size}${v.h2?' · H2: '+esc(v.h2):''}</small>${noteButton(id+' · '+str(v.title).slice(0,40),ctx.canComment)}</header>
  ${miss.length||!h2ok?`<div class="ov-vis-warn">${miss.length?`Số chưa có trong outline: <b>${miss.map(esc).join(', ')}</b>`:''}${!h2ok?`${miss.length?'<br>':''}H2 “${esc(v.h2||'trống')}” không khớp H2 nào`:''}</div>`:''}
  <div class="ov-vis-row"><div class="ov-vis-sketch">${wireframe(v,ctx.domain)}<small>Phác thảo bố cục — màu, font, chi tiết vẽ ở bước drafting theo image-design-system</small></div>
  <dl class="ov-vis-text">${v.message?`<div><dt>Thông điệp</dt><dd>${esc(v.message)}</dd></div>`:''}<div><dt>Chữ trên ảnh</dt><dd><b>${esc(v.title)}</b>${v.subtitle?'<br>'+esc(v.subtitle):''}${wfItems(v).map(x=>`<br>· ${esc(x.label)}${x.value?': '+esc(x.value):''}${x.note?' — '+esc(x.note):''}`).join('')}</dd></div>${v.screen?`<div><dt>Màn hình cần chụp</dt><dd>${esc(v.screen)}</dd></div>`:''}<div><dt>Alt</dt><dd>${v.alt?esc(v.alt):'<i>chưa có</i>'}</dd></div><div><dt>Nguồn</dt><dd>${v.source?esc(v.source):'<i>chưa có</i>'}</dd></div>${v.file?`<div><dt>Tên file</dt><dd><code>${esc(v.file)}</code></dd></div>`:''}</dl></div></article>`;
}

// Safe arithmetic for tool formulas: numbers, input keys, + - * / ( ), min/max/round/abs.
const FUNCS={min:Math.min,max:Math.max,round:(x,d=0)=>Math.round(x*10**d)/10**d,abs:Math.abs};
function evaluate(src,vars){
 const toks=[];const re=/\s*(\d+(?:\.\d+)?|[A-Za-z_]\w*|[-+*/(),])/y;let m,pos=0;src=String(src);
 while(pos<src.length){re.lastIndex=pos;m=re.exec(src);if(!m){if(/^\s*$/.test(src.slice(pos)))break;throw Error('Ký tự không hợp lệ');}toks.push(m[1]);pos=re.lastIndex;}
 let i=0;const peek=()=>toks[i],take=t=>{if(t&&toks[i]!==t)throw Error('Thiếu '+t);return toks[i++];};
 function expr(){let v=term();while(peek()==='+'||peek()==='-'){const o=take();const r=term();v=o==='+'?v+r:v-r;}return v;}
 function term(){let v=unary();while(peek()==='*'||peek()==='/'){const o=take();const r=unary();v=o==='*'?v*r:v/r;}return v;}
 function unary(){if(peek()==='-'){take();return -unary();}if(peek()==='+'){take();return unary();}return primary();}
 function primary(){const t=take();if(t===undefined)throw Error('Công thức chưa hết');if(/^\d/.test(t))return parseFloat(t);if(t==='('){const v=expr();take(')');return v;}
  if(/^[A-Za-z_]/.test(t)){if(peek()==='('){if(!FUNCS[t])throw Error('Hàm không hỗ trợ: '+t);take('(');const args=[expr()];while(peek()===','){take();args.push(expr());}take(')');return FUNCS[t](...args);}if(!(t in vars))throw Error('Không có ô nhập: '+t);return vars[t];}
  throw Error('Không hiểu: '+t);}
 const v=expr();if(i<toks.length)throw Error('Thừa: '+toks[i]);return v;
}
const fmtNum=n=>Number.isFinite(n)?new Intl.NumberFormat('vi-VN',{maximumFractionDigits:2}).format(n):'—';
function toolCard(t,i,ctx){
 const id=str(t.id)||'TOOL'+(i+1),inputs=arr(t.inputs).filter(x=>x&&typeof x==='object'),outputs=arr(t.outputs).filter(x=>x&&typeof x==='object');
 const h2ok=ctx.sections.some(s=>matchesH2(t,s.heading));
 const vars=Object.fromEntries(inputs.map(x=>[str(x.key),Number(x.default)||0]));
 const label=k=>str(inputs.find(x=>str(x.key)===k)?.label||k);
 const readable=f=>str(f).replace(/[A-Za-z_]\w*/g,k=>k in vars?`[${label(k)}]`:k);
 const out=outputs.map(o=>{let v,err='';try{v=evaluate(o.formula,vars);}catch(e){err=e.message;}return `<div class="ov-tool-out"><span>${esc(o.label)}</span><b data-formula="${esc(o.formula)}">${err?'⚠ '+esc(err):fmtNum(v)}</b><small>${esc(o.unit||'')}</small><code>= ${esc(readable(o.formula))}</code></div>`;}).join('');
 return `<article class="ov-tool" id="ov-tool-${esc(id)}"><header><span class="ov-vis-id">${esc(id)}</span><strong>${esc(t.name||'Tool')}</strong><small>${t.h2?'H2: '+esc(t.h2):''}</small>${noteButton(id+' · '+str(t.name).slice(0,40),ctx.canComment)}</header>
  ${!h2ok?`<div class="ov-vis-warn">H2 “${esc(t.h2||'trống')}” không khớp H2 nào</div>`:''}
  ${t.purpose?`<p class="ov-tool-purpose">${esc(t.purpose)}</p>`:''}
  <div class="ov-tool-box" data-tool><div class="ov-tool-in">${inputs.map(x=>`<label><span>${esc(x.label||x.key)}</span><span class="ov-tool-field"><input type="number" step="any" name="${esc(x.key)}" value="${esc(x.default??'')}"><em>${esc(x.unit||'')}</em></span></label>`).join('')}</div><div class="ov-tool-outs">${out||'<p class="muted small">Chưa có kết quả (outputs).</p>'}</div></div>
  <small class="ov-tool-hint">Bản chạy thử để hình dung — sửa số ở ô nhập để xem kết quả. Giao diện thật làm ở drafting.</small>
  <dl class="ov-vis-text">${t.note?`<div><dt>Lưu ý hiển thị</dt><dd>${esc(t.note)}</dd></div>`:''}<div><dt>Nếu CMS không nhúng được</dt><dd>${t.fallback?esc(t.fallback):'<i>chưa có phương án thay thế</i>'}</dd></div></dl></article>`;
}
// Live recalculation for tool previews (works in Studio and in the offline HTML export).
if(typeof document!=='undefined'&&!root.__ovToolListener){root.__ovToolListener=true;document.addEventListener('input',e=>{
 const box=e.target.closest?.('[data-tool]');if(!box)return;
 const vars={};box.querySelectorAll('input[name]').forEach(n=>{vars[n.name]=parseFloat(n.value)||0;});
 box.querySelectorAll('[data-formula]').forEach(b=>{try{b.textContent=fmtNum(evaluate(b.dataset.formula,vars));}catch(err){b.textContent='⚠ '+err.message;}});
});}

function noteButton(topic,canComment){return canComment?`<button class="ov-note" type="button" data-act="review-note" data-topic="${esc(topic)}" title="Góp ý về ${esc(topic)}">Góp ý</button>`:'';}
function block(title,body,topic,canComment,cls=''){return body?`<section class="ov-block ${cls}"><header><h4>${esc(title)}</h4>${noteButton(topic||title,canComment)}</header>${body}</section>`:'';}
function chips(list,cls=''){const items=arr(list).filter(x=>str(x).trim());return items.length?`<div class="ov-chips">${items.map(x=>`<span class="ov-chip ${cls}">${esc(str(x))}</span>`).join('')}</div>`:'';}

function outlineSummary(doc,{canComment=false,domain=''}={}){
 const fm=doc.frontmatter;if(!fm||typeof fm!=='object')return '';
 const sections=outlineSections(doc.content),ig=arr(fm.Information_Gain),eav=arr(fm.EAV);
 const ctx={sections,content:doc.content,canComment,domain};
 const total=sections.reduce((s,x)=>s+x.target,0),goal=num(fm.Word_Count_Target),max=Math.max(1,...sections.map(x=>x.target));
 const off=goal&&total?Math.abs(total-goal)/goal:0;
 const serp=fm.SERP_Format&&typeof fm.SERP_Format==='object'?fm.SERP_Format:null;
 const facts=[
  ['Keyword chính',fm.Target_Keyword],['Keyword phụ',arr(fm.Secondary_Keywords).join(' · ')],['Intent',fm.Search_Intent],['Loại bài',fm.Content_Type],
  ['Persona',fm.Persona],['Độ dài mục tiêu',goal?`${goal} từ${total?` · tổng H2 ${total}`:''}`:''],
  ['Khung SERP',serp?`${str(serp.verdict)}${serp.dominant?` · trội: ${str(serp.dominant)} ${str(serp.share)}%`:''}`:''],
  ['Featured snippet',fm.Featured_Snippet],['Cụm',[fm.Cluster,fm.Cluster_Role].filter(Boolean).join(' · ')],['Trạng thái',[fm.Status,fm.Updated&&('cập nhật '+fm.Updated)].filter(Boolean).join(' · ')]
 ].filter(([,v])=>str(v).trim());
 const warnings=[];
 if(off>.15)warnings.push(`Tổng Target các H2 (${total}) lệch ${Math.round(off*100)}% so với độ dài mục tiêu (${goal}).`);
 if(!str(fm.Thesis).trim())warnings.push('Chưa có Thesis.');
 if(!ig.length)warnings.push('Chưa có Information Gain.');
 const orphanIG=ig.filter(x=>!sections.some(s=>matchesH2(x,s.heading)));
 if(orphanIG.length&&sections.length)warnings.push(`${orphanIG.length} Information Gain không khớp H2 nào trong cấu trúc.`);
 const visuals=arr(fm.Visual_Plan).filter(x=>x&&typeof x==='object'),tools=arr(fm.Tool_Plan).filter(x=>x&&typeof x==='object');
 if(!visuals.length)warnings.push('Chưa có Visual_Plan — chưa mô tả ảnh nào trong bài.');
 const badNum=visuals.filter(v=>unknownNumbers(v,doc.content).length).length;
 if(badNum)warnings.push(`${badNum} ảnh có số chưa xuất hiện trong outline (xem cảnh báo trên từng ảnh).`);
 const noFallback=tools.filter(t=>!str(t.fallback).trim()).length;
 if(noFallback)warnings.push(`${noFallback} tool chưa có phương án thay thế khi CMS không nhúng được.`);
 const orphanEAV=eav.filter(x=>!sections.some(s=>matchesH2(x,s.heading)));
 if(orphanEAV.length&&sections.length)warnings.push(`${orphanEAV.length} EAV không khớp H2 nào trong cấu trúc.`);

 const map=sections.length?`<ol class="ov-map">${sections.map((s,i)=>{
  const gi=ig.filter(x=>matchesH2(x,s.heading)),ge=eav.filter(x=>matchesH2(x,s.heading));
  return `<li><button type="button" class="ov-map-head" data-act="review-jump" data-target="ov-h2-${i}"><span class="ov-map-no">${i+1}</span><span class="ov-map-title">${esc(s.heading)}</span><span class="ov-map-words">${s.target?s.target+' từ':'—'}</span></button><div class="ov-bar"><span style="width:${Math.round(s.target/max*100)}%"></span></div>${gi.map(x=>`<div class="ov-tag ov-ig"><b>Information Gain</b> ${esc(x.claim)}${x.proof?` <em>→ ${esc(x.proof)}</em>`:''}${x.type?` <small>${esc(x.type)}</small>`:''}</div>`).join('')}${ge.map(x=>{const src=str(x.source),link=/^https?:\/\//.test(src);return `<div class="ov-tag ov-eav"><b>EAV</b> ${esc(x.attribute)}: <strong>${esc(x.value)}</strong> <small>${link?`<a href="${esc(src)}" target="_blank" rel="noopener">nguồn</a>`:esc(src||'chưa có nguồn')}${x.type?' · '+esc(x.type):''}</small></div>`;}).join('')}${visuals.filter(v=>matchesH2(v,s.heading)).map(v=>`<button type="button" class="ov-tag ov-media" data-act="review-jump" data-target="ov-vis-${esc(str(v.id))}"><b>Ảnh ${esc(str(v.id))}</b> ${esc(v.title)}</button>`).join('')}${tools.filter(t=>matchesH2(t,s.heading)).map(t=>`<button type="button" class="ov-tag ov-media" data-act="review-jump" data-target="ov-tool-${esc(str(t.id))}"><b>Tool ${esc(str(t.id))}</b> ${esc(t.name)}</button>`).join('')}</li>`;}).join('')}</ol>`:'<p class="muted small">Không tìm thấy mục "### H2:" trong phần cấu trúc.</p>';

 const skipped=arr(fm.Entities_Skipped).map(x=>{const t=str(x),[name,...why]=t.split(/\s+—\s+/);return `<span class="ov-chip ov-skip" title="${esc(why.join(' — ')||t)}">${esc(name)}</span>`;}).join('');
 const paa=arr(fm.PAA_Questions).map(x=>typeof x==='object'?`<li>${esc(x.q)} <small class="ov-src ${x.source==='inferred'?'is-inferred':''}">${esc(x.source||'')}${x.placement?' · '+esc(x.placement):''}</small></li>`:`<li>${esc(x)}</li>`).join('');
 const links=arr(fm.Internal_Links).map(x=>{if(typeof x!=='object')return `<li>${esc(x)}</li>`;let path=str(x.url);try{path=new URL(path).pathname;}catch{}return `<li><strong>${esc(x.anchor)}</strong> → <code>${esc(path)}</code>${x.suggested_placement?`<br><small>${esc(x.suggested_placement)}</small>`:''}</li>`;}).join('');
 const products=arr(fm.Core_Products).map(x=>typeof x==='object'?`<li><strong>${esc(x.product)}</strong>${x.benefit?' — '+esc(x.benefit):''}</li>`:`<li>${esc(x)}</li>`).join('');
 const voice=[['Giọng',arr(fm.Tone).join(', ')],['Writer profile',fm.Writer_Profile],['Phương pháp',fm.Writing_Method]].filter(([,v])=>str(v).trim()).map(([k,v])=>`<div><dt>${esc(k)}</dt><dd>${esc(str(v))}</dd></div>`).join('');

 return `<div class="ov" data-view="outline">
  ${warnings.length?`<div class="ov-warn" role="note"><strong>Cần xem trước khi duyệt</strong><ul>${warnings.map(w=>`<li>${esc(w)}</li>`).join('')}</ul></div>`:''}
  <dl class="ov-facts">${facts.map(([k,v])=>`<div><dt>${esc(k)}</dt><dd>${esc(str(v))}</dd></div>`).join('')}</dl>
  ${str(fm.Thesis).trim()?`<section class="ov-thesis"><header><small>THESIS — luận điểm cả bài</small>${noteButton('Thesis',canComment)}</header><p>${esc(fm.Thesis)}</p></section>`:''}
  ${block('Bản đồ H2 · Information Gain · EAV',map,'Cấu trúc H2',canComment,'ov-wide')}
  ${visuals.length||tools.length?`<section class="ov-block ov-media-block"><header><h4>Ảnh &amp; tool trong bài (${visuals.length} ảnh · ${tools.length} tool)</h4></header>${visuals.map((v,i)=>visualCard(v,i,ctx)).join('')}${tools.map((t,i)=>toolCard(t,i,ctx)).join('')}</section>`:''}
  <div class="ov-grid">
   ${block('Entity',chips(fm.Entities)+(skipped?`<p class="ov-label">Đã bỏ (rê chuột xem lý do)</p><div class="ov-chips">${skipped}</div>`:'')+(arr(fm.LSI_Keywords).length?`<p class="ov-label">LSI</p>${chips(fm.LSI_Keywords,'ov-soft')}`:''),'Entity',canComment)}
   ${block('Câu hỏi FAQ / PAA',paa?`<ul class="ov-list">${paa}</ul>`:'','FAQ / PAA',canComment)}
   ${block('Internal link dự kiến',links?`<ul class="ov-list">${links}</ul>`:'','Internal link',canComment)}
   ${block('Sản phẩm / cầu nối brand',products?`<ul class="ov-list">${products}</ul>`:'','Sản phẩm',canComment)}
   ${block('Giọng viết',voice?`<dl class="ov-mini">${voice}</dl>`:'','Giọng viết',canComment)}
   ${block('Cờ chống văn AI',arr(fm.Anti_AI_Flags).length?`<ul class="ov-list">${arr(fm.Anti_AI_Flags).map(x=>`<li>${esc(str(x))}</li>`).join('')}</ul>`:'','Cờ chống văn AI',canComment)}
  </div>
  <p class="ov-foot">Tóm tắt dựng từ YAML đầu file của bản đã lưu. Bôi đen nội dung phía dưới để nhận xét theo đoạn; dùng nút “Góp ý” cho các mục trong tóm tắt.</p>
 </div>`;
}

// Generic front matter card for other Markdown documents (drafts, social, proposals) until they get their own view.
function genericSummary(doc){
 const fm=doc.frontmatter;if(!fm||typeof fm!=='object')return '';
 const rows=Object.entries(fm).filter(([,v])=>str(v).trim()&&str(v)!=='[]');if(!rows.length)return '';
 const show=v=>Array.isArray(v)&&v.every(x=>typeof x!=='object')?v.join(' · '):typeof v==='object'?`<pre>${esc(JSON.stringify(v,null,1))}</pre>`:esc(str(v));
 return `<details class="ov-generic"><summary>Thông tin đầu file (${rows.length} trường)</summary><dl class="ov-facts">${rows.map(([k,v])=>`<div><dt>${esc(k)}</dt><dd>${typeof v==='object'&&!Array.isArray(v)||Array.isArray(v)&&v.some(x=>typeof x==='object')?show(v):esc(Array.isArray(v)?v.join(' · '):str(v))}</dd></div>`).join('')}</dl></details>`;
}

function summary(doc,opts={}){
 // /optimize proposals carry the same Visual_Plan / Tool_Plan block as outlines → same sketch + tool preview.
 const planDoc=/\/Proposal-[^/]+\.md$/.test(doc?.path||'')&&doc?.frontmatter&&(doc.frontmatter.Visual_Plan||doc.frontmatter.Tool_Plan);
 try{return isOutline(doc?.path)||planDoc?outlineSummary(doc,opts):genericSummary(doc||{});}
 catch(e){return '<p class="muted small">Không dựng được tóm tắt cho file này; nội dung vẫn hiển thị đầy đủ bên dưới.</p>';}
}

// Group the outline body without touching its text: research sections fold, H2 plans become cards.
function decorate(reader,doc){
 if(!reader||!isOutline(doc?.path))return;
 try{
  const kids=[...reader.children],h2s=kids.filter(n=>n.tagName==='H2');if(!h2s.length)return;
  for(const h of h2s){
   const fold=!/cấu trúc nội dung/i.test(h.textContent),wrap=document.createElement('details');
   wrap.className='ov-section';wrap.open=!fold;const sum=document.createElement('summary');
   h.replaceWith(wrap);sum.append(h);wrap.append(sum);
   let n=wrap.nextElementSibling;while(n&&n.tagName!=='H2'&&!n.classList.contains('ov-section')){const next=n.nextElementSibling;wrap.append(n);n=next;}
  }
  const sections=outlineSections(doc.content),fm=doc.frontmatter||{},ig=arr(fm.Information_Gain),eav=arr(fm.EAV);
  let index=0;
  reader.querySelectorAll('h3').forEach(h=>{
   if(!/^H2\s*:/i.test(h.textContent.trim()))return;
   const card=document.createElement('section'),heading=h.textContent.replace(/^H2\s*:\s*/i,'').trim();
   card.className='ov-h2';card.id='ov-h2-'+index;
   const meta=sections[index]||{},gi=ig.filter(x=>matchesH2(x,heading)).length,ge=eav.filter(x=>matchesH2(x,heading)).length;
   const label=[`H2 ${index+1}`,meta.target?meta.target+' từ':'',gi?'★ Information Gain':'',ge?`EAV ×${ge}`:''].filter(Boolean).join('  ·  ');
   const badge=document.createElement('span');badge.className='ov-h2-badge';badge.dataset.label=label;badge.setAttribute('aria-hidden','true');
   h.replaceWith(card);card.append(badge,h);
   let n=card.nextElementSibling;while(n&&!/^H[1-3]$/.test(n.tagName)&&!n.classList.contains('ov-h2')){const next=n.nextElementSibling;card.append(n);n=next;}
   if(gi)card.classList.add('has-ig');index++;
  });
 }catch(e){/* leave the plain Markdown rendering in place */}
}

root.StudioReviewViews={summary,decorate,isOutline,outlineSections,evaluate,wireframe};
})(typeof window!=='undefined'?window:globalThis);
