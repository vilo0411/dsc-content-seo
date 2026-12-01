/* Review a document in place: selections, comments, revisions and automatic checks. */
(function(root){
'use strict';
function selectionAnchor(reader,range){
 if(!range||range.collapsed||!reader.contains(range.commonAncestorContainer))return null;
 const before=range.cloneRange();before.selectNodeContents(reader);before.setEnd(range.startContainer,range.startOffset);
 const raw=range.toString(),exact=raw.trim();if(!exact||exact.length>4000)return null;
 const start=before.toString().length+(raw.length-raw.trimStart().length),end=start+exact.length,text=reader.textContent;
 return {exact,start,end,prefix:text.slice(Math.max(0,start-120),start),suffix:text.slice(end,end+120)};
}
function install(ctx){
 const {state,$,esc,button,api,toast,dialog,markdown}=ctx;
 const sessions=new Map(),pending=new Map();let sequence=0;
 const supported=path=>/^knowledge\/3-seo\/content\/(1-outlines|2-drafts)\/.+\.md$/.test(path);
 const channel=path=>path.includes('/landing/')?'landing':path.includes('/ads/')?'meta-ad':'facebook';
 const readonly=()=>!!root.STUDIO_HTML;
 const views=root.StudioReviewViews||{summary:()=>'',decorate:()=>{}};
 // Offline comments: the read-only HTML export keeps comments in this browser until they are downloaded as JSON.
 const offlineKey=()=>'mkt-offline-comments:'+state.project;
 const offlineAll=()=>{try{const v=JSON.parse(root.localStorage.getItem(offlineKey())||'[]');return Array.isArray(v)?v:[];}catch{return [];}};
 const offlineSave=rows=>{try{root.localStorage.setItem(offlineKey(),JSON.stringify(rows));return true;}catch{toast('Trình duyệt không cho lưu nhận xét (chế độ riêng tư?). Hãy tải file nhận xét ngay.',true);return false;}};
 const offlineFor=path=>offlineAll().filter(r=>r.path===path);
 const reviewerName=()=>{try{return root.localStorage.getItem('mkt-offline-reviewer')||'';}catch{return '';}};
 function downloadOffline(){
  const rows=offlineAll();if(!rows.length){toast('Chưa có nhận xét nào để tải.');return;}
  const payload={format:'studio-offline-comments',version:1,project:state.project,exported_from:root.STUDIO_HTML?.snapshot?.html_export?.created_at||'',downloaded_at:new Date().toISOString(),comments:rows};
  const url=URL.createObjectURL(new Blob([JSON.stringify(payload,null,2)],{type:'application/json'}));
  const a=document.createElement('a');a.href=url;a.download=`nhan-xet-${state.project}-${new Date().toISOString().slice(0,10)}.json`;document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),2000);
 }
 function paint(s,content){
  const reader=s.host.querySelector('.review-reader'),md=s.doc.path.endsWith('.md');
  reader.innerHTML=md?markdown(content,s.doc.path):'<pre>'+esc(content)+'</pre>';
  if(md)views.decorate(reader,{...s.doc,content});
 }
 function paintSummary(s){const node=s.host.querySelector('.review-summary');if(node){node.innerHTML=views.summary(s.doc,{canComment:s.canComment,domain:String(state.data?.project?.host||'').replace(/^https?:\/\//,'').replace(/^www\./,'')});node.classList.remove('is-stale');}}
 const alive=s=>s&&s.host.isConnected&&s.project===state.project&&(!s.host.closest('dialog')||s.host.closest('dialog').open);
 const sessionFor=el=>sessions.get(el.closest('[data-review-session]')?.dataset.reviewSession);
 const hasChecks=path=>path.endsWith('.md')&&/\/(1-outlines|2-drafts|social|ads|landing)\//.test(path)||path.endsWith('script.json');
 const hasUnsavedEdits=()=>[...sessions.values()].some(s=>alive(s)&&(s.dirty||!!s.host.querySelector('.review-composer [name=note]')?.value.trim()));
 const isInteracting=()=>hasUnsavedEdits()||[...sessions.values()].some(s=>alive(s)&&(!!s.anchor||s.host.querySelector('.review-composer')?.hidden===false));
 const mutate=(action,data)=>api(`/api/projects/${state.project}/actions`,{action,data});
 function watch(task,s,kind,content){
  if(!state.tasks.some(t=>t.id===task.id))state.tasks.unshift(task);
  const list=pending.get(task.id)||[];list.push({sid:s.id,project:s.project,path:s.doc.path,kind,content});pending.set(task.id,list);
 }
 function stageLabel(path){return path.includes('/1-outlines/')?'dàn ý':path.includes('/2-drafts/')?'bản nháp':'nội dung';}
 function mount(host,doc,{inline=false,readOnly=false}={}){
  for(const [id,s] of sessions)if(!s.host.isConnected)sessions.delete(id);
  const local=readonly()&&supported(doc.path);
  const s={id:'review-'+(++sequence),host,doc:{...doc,annotations:[...(doc.annotations||[]),...(local?offlineFor(doc.path):[])]},project:state.project,inline,readOnly:readOnly||!doc.editable||readonly(),local,dirty:false,anchor:null,checking:false};
  s.canComment=!s.readOnly||local;
  sessions.set(s.id,s);host.dataset.reviewSession=s.id;
  const comments=supported(doc.path),editable=!s.readOnly,commentable=comments&&s.canComment;
  const article=state.data.seo.find(a=>a.docs.some(d=>d.path===doc.path));
  host.innerHTML=`<div class="review-toolbar"><span>${commentable?(local?'Bản HTML: bôi đen để nhận xét · nhận xét lưu trên trình duyệt này':'Bôi đen câu hoặc đoạn văn để nhận xét'):'Đọc và chỉnh sửa nội dung'}</span><div class="quick-links">${editable?button('Sửa văn bản','review-edit')+button('Lưu thay đổi','review-save','disabled'):''}${commentable?button('Góp ý toàn bài','review-general'):''}</div></div><div class="review-quality" role="status"></div><div class="review-summary"></div><div class="review-layout ${comments?'':'without-comments'}"><section class="review-page"><div class="review-source" hidden><textarea class="review-textarea" aria-label="Biên tập nội dung" ${editable?'':'readonly'}>${esc(doc.content)}</textarea></div><div class="review-reader doc-reader">${doc.path.endsWith('.md')?markdown(doc.content,doc.path):'<pre>'+esc(doc.content)+'</pre>'}</div></section>${comments?`<aside class="review-sidebar" aria-label="Nhận xét"><div class="review-sidebar-head"><h3>Nhận xét</h3><span class="review-comment-count"></span></div>${commentable?`<form class="review-composer" data-form="annotation-create" hidden><strong class="review-composer-title">Nhận xét đoạn đã chọn</strong><blockquote class="review-quote"></blockquote>${local?`<label class="field"><span>Người nhận xét</span><input name="reviewer" maxlength="100" required value="${esc(reviewerName())}" placeholder="Tên bạn"></label>`:''}<label class="field"><span>Bạn muốn sửa thế nào?</span><textarea name="note" required maxlength="2000" rows="4" placeholder="Ví dụ: giải thích ngắn hơn, thêm ví dụ cụ thể…"></textarea></label><div class="quick-links"><button class="button primary" type="submit">Lưu nhận xét</button>${button('Hủy','review-cancel-comment')}</div></form>`:''}<div class="review-comment-list"></div>${editable?button('Gửi nhận xét để sửa','review-send','','primary'):''}${local?`<div class="review-offline">${button('Tải file nhận xét (.json)','review-download','','primary')}<small>Mang file về máy có Studio rồi chạy <code>python3 scripts/studio_annotations.py import &lt;file&gt;</code>. Nhận xét gắn với phiên bản trong bản HTML này.</small></div>`:''}</aside>`:''}</div>${commentable?button('＋ Nhận xét đoạn này','review-selection','','selection-comment'):' '}<div class="review-save-state" role="status"></div>${editable?`<div class="review-footer"><span>Kiểm tra nội dung tự chạy sau khi lưu hoặc agent sửa xong.</span>${comments?button('Duyệt '+stageLabel(doc.path),'approve-seo',`data-path="${esc(doc.path)}" disabled`,'primary'):''}</div>`:''}`;
  const floating=host.querySelector('.selection-comment');if(floating)floating.hidden=true;
  const more=document.createElement('details');more.className='review-more';more.innerHTML='<summary>Thao tác khác</summary><div class="quick-links">'+(editable?button('Xóa bản đang làm','delete-document',`data-path="${esc(doc.path)}"`):'')+(article&&!readonly()?button('Ẩn bài khỏi Studio','archive-topic',`data-id="${esc(article.id)}"`):'')+(editable&&!comments?button('Yêu cầu sửa','review-general-feedback'):'')+'</div>';if(editable||article&&!readonly())host.append(more);
  const input=host.querySelector('.review-textarea');
  input.addEventListener('input',()=>{s.dirty=input.value!==s.doc.content;s.anchor=null;paint(s,input.value);host.querySelector('.review-summary')?.classList.toggle('is-stale',s.dirty);setStatus(s,s.dirty?'Có thay đổi chưa lưu':'Đã lưu');quality(s);});
  input.addEventListener('keydown',e=>{if((e.ctrlKey||e.metaKey)&&e.key==='s'){e.preventDefault();save(s).catch(e=>toast(e.message,true));}});
  floating?.addEventListener('pointerdown',e=>e.preventDefault());
  views.decorate(host.querySelector('.review-reader'),s.doc);paintSummary(s);
  renderComments(s);quality(s);updateControls(s);
  if(editable&&hasChecks(doc.path)&&!doc.quality)ensureQuality(s).catch(e=>{if(alive(s)){s.checking=false;setStatus(s,e.message);updateControls(s);}});
  return s;
 }
 function setStatus(s,text){if(alive(s))s.host.querySelector('.review-save-state').textContent=text;}
 function quality(s){
  if(!alive(s))return;const node=s.host.querySelector('.review-quality'),q=s.doc.quality;
  node.hidden=!hasChecks(s.doc.path);if(node.hidden){updateControls(s);return;}
  node.innerHTML=s.saving?'<span class="spinner"></span> Đang lưu và tự kiểm tra…':s.dirty?'<span>Có thay đổi chưa lưu. Studio sẽ tự kiểm tra phiên bản mới khi bạn lưu.</span>':s.checking?'<span class="spinner"></span> Đang tự kiểm tra nội dung…':q?`<strong>${q.passed?'✓ Đã kiểm tra nội dung':'Cần xử lý nội dung trước khi duyệt'}</strong><span>${q.passed?'Bạn xem và góp ý hoặc duyệt khi phù hợp.':'Bạn có thể nhận xét để agent sửa hoặc chỉnh trực tiếp rồi lưu.'}</span><details><summary>Xem chi tiết kiểm tra</summary><pre class="code-log">${esc(q.output||'')}</pre></details>`:'<span>Chưa có kết quả kiểm tra cho phiên bản này.</span>';
  node.classList.toggle('has-issues',!!q&&!q.passed);updateControls(s);
 }
 function updateControls(s){
  if(!alive(s))return;const queued=s.doc.annotations.some(r=>r.state==='queued')||s.revising;
  const saveButton=s.host.querySelector('[data-act="review-save"]');if(saveButton)saveButton.disabled=!s.dirty||s.saving||queued;
  const approve=s.host.querySelector('[data-act="approve-seo"]');if(approve)approve.disabled=s.dirty||s.saving||s.checking||queued||!s.doc.quality?.passed;
  const send=s.host.querySelector('[data-act="review-send"]');if(send){const n=s.doc.annotations.filter(r=>r.state==='open'&&r.hash===s.doc.hash).length;send.textContent=queued?'Agent đang sửa theo nhận xét…':`Gửi ${n} nhận xét để sửa`;send.disabled=!n||s.dirty||queued||s.saving;}
  s.host.querySelector('.review-textarea').readOnly=s.readOnly||!!queued;
 }
 async function ensureQuality(s){
  if(!alive(s)||s.checking||s.readOnly)return;s.checking=true;quality(s);
  const r=await mutate('qa',{path:s.doc.path,channel:channel(s.doc.path)});watch(r.task,s,'qa');
 }
 function renderComments(s){
  if(!alive(s))return;const rows=s.doc.annotations.filter(r=>r.state!=='discarded'),list=s.host.querySelector('.review-comment-list');if(!list)return;
  s.host.querySelector('.review-comment-count').textContent=rows.filter(r=>r.state!=='resolved').length+' đang mở';
  const labels={open:'Chưa gửi sửa',queued:'Agent đang sửa',ready_for_review:'Đã có bản sửa · Bạn kiểm tra lại',resolved:'Đã xử lý'};
  list.innerHTML=rows.map(r=>`<article class="review-comment ${r.state==='resolved'?'resolved':''}" data-comment-id="${esc(r.id)}"><header><strong>${esc(r.reviewer)}</strong><small>${esc(labels[r.state]||r.state)}</small></header>${r.anchor?`<button class="review-comment-quote" data-act="review-focus" data-id="${esc(r.id)}">${esc(r.anchor.exact)}</button>`:'<small>Góp ý toàn bài</small>'}<p>${esc(r.note)}</p>${r.offline?'<small class="review-old-version">Chưa chuyển về Studio · lưu trên trình duyệt này</small>':''}${r.hash!==s.doc.hash?'<small class="review-old-version">Nhận xét ở bản trước · Nội dung có thể đã thay đổi</small>':''}${s.local&&r.offline?`<div class="quick-links">${button('Bỏ nhận xét','review-discard',`data-id="${esc(r.id)}"`,'small-button')}</div>`:''}${!s.readOnly&&r.state!=='queued'?`<div class="quick-links">${r.state!=='resolved'?button('Đã xử lý','review-resolve',`data-id="${esc(r.id)}"`,'small-button'):''}${r.hash!==s.doc.hash&&r.state==='open'?button('Gắn vào đoạn đang chọn','review-reanchor',`data-id="${esc(r.id)}"`,'small-button'):''}${button('Bỏ nhận xét','review-discard',`data-id="${esc(r.id)}"`,'small-button')}</div>`:''}</article>`).join('')||'<p class="muted small">Chưa có nhận xét. Bôi đen đoạn văn để thêm góp ý ngay tại đoạn đó.</p>';
  highlight(s);updateControls(s);
 }
 function highlight(s){
  const reader=s.host.querySelector('.review-reader');if(!reader||s.dirty)return;
  reader.querySelectorAll('mark[data-review-ids]').forEach(m=>m.replaceWith(...m.childNodes));reader.normalize();
  const text=reader.textContent,anchors=s.doc.annotations.filter(r=>r.hash===s.doc.hash&&r.anchor&&r.state!=='resolved'&&r.state!=='discarded'&&text.slice(r.anchor.start,r.anchor.end)===r.anchor.exact);
  if(!anchors.length)return;
  const walker=document.createTreeWalker(reader,NodeFilter.SHOW_TEXT),nodes=[];let node,offset=0;
  while((node=walker.nextNode())){nodes.push({node,start:offset,end:offset+node.textContent.length});offset+=node.textContent.length;}
  for(const {node,start,end} of nodes){const ranges=anchors.filter(r=>r.anchor.start<end&&r.anchor.end>start);if(!ranges.length)continue;const cuts=[...new Set([start,end,...ranges.flatMap(r=>[Math.max(start,r.anchor.start),Math.min(end,r.anchor.end)])])].sort((a,b)=>a-b),frag=document.createDocumentFragment();for(let i=0;i<cuts.length-1;i++){const a=cuts[i],b=cuts[i+1],ids=ranges.filter(r=>r.anchor.start<b&&r.anchor.end>a).map(r=>r.id),part=document.createTextNode(node.textContent.slice(a-start,b-start));if(ids.length){const mark=document.createElement('mark');mark.dataset.reviewIds=ids.join(' ');mark.dataset.act='review-focus';mark.dataset.id=ids[0];mark.append(part);frag.append(mark);}else frag.append(part);}node.replaceWith(frag);}
 }
 function compose(s,anchor,note){
  if(!s.canComment||s.dirty){toast('Lưu thay đổi văn bản trước khi thêm nhận xét.',true);return;}
  const form=s.host.querySelector('.review-composer');if(!form)return;
  if(!form.hidden&&form.elements.note.value.trim()){toast('Lưu hoặc hủy nhận xét đang viết trước khi chọn đoạn khác.');return;}
  s.composerAnchor=anchor;form.hidden=false;if(note!==undefined)form.elements.note.value=note;form.querySelector('.review-composer-title').textContent=anchor?'Nhận xét đoạn đã chọn':'Góp ý toàn bài';form.querySelector('.review-quote').textContent=anchor?.exact||'';form.querySelector('.review-quote').hidden=!anchor;form.elements.note.focus();
  s.host.querySelector('.selection-comment').hidden=true;
 }
 async function fresh(s,{replace=false}={}){
  const d=await api(`/api/projects/${s.project}/document?path=${encodeURIComponent(s.doc.path)}`);if(!alive(s))return;
  if(s.dirty&&!replace){setStatus(s,'Có bản mới trên máy; lưu bản đang sửa hoặc mở lại để đối chiếu.');return;}
  s.doc=d;s.dirty=false;s.anchor=null;s.composerAnchor=null;s.checking=false;s.revising=false;s.host.querySelector('.review-textarea').value=d.content;paint(s,d.content);paintSummary(s);renderComments(s);quality(s);updateControls(s);if(state.document?.path===d.path)state.document={...state.document,...d};
 }
 async function save(s){
  if(!alive(s)||s.readOnly||s.saving||!s.dirty)return;
  const content=s.host.querySelector('.review-textarea').value;s.saving=true;s.checking=true;quality(s);setStatus(s,'Đang lưu và tự kiểm tra…');
  try{const r=await mutate('save_document',{path:s.doc.path,expected_hash:s.doc.hash,content,note:'Chỉnh sửa trực tiếp trong trình biên tập Studio',channel:channel(s.doc.path)});watch(r.task,s,'save',content);}catch(e){s.saving=false;s.checking=false;quality(s);throw e;}
 }
 async function open(path,docs=[]){
  if([...sessions.values()].some(s=>alive(s)&&s.doc.path===path&&(s.dirty||!!s.host.querySelector('.review-composer [name=note]')?.value.trim()))){toast('Lưu thay đổi hoặc nhận xét đang viết trước khi mở lại tài liệu này.');return;}
  try{const r=await api(`/api/projects/${state.project}/document?path=${encodeURIComponent(path)}`);state.document={...r,docs};dialog(path.split('/').at(-1),readonly()?(supported(path)?'Bản HTML chỉ xem: đọc và bôi đen để nhận xét, rồi tải file nhận xét về Studio.':'Bản HTML chỉ xem.'):'Đọc, bôi đen để nhận xét, hoặc chỉnh văn bản trực tiếp.','<div id="review-editor-root"></div>','',true);mount($('#review-editor-root'),r);}catch(e){toast(e.message,true);}
 }
 function attach(host,doc){if(!supported(doc.path))return;mount(host,doc,{inline:true});}
 async function handle(el){
  const a=el.dataset.act;
  if(a==='close'&&[...sessions.values()].some(s=>alive(s)&&s.host.closest('dialog')&&(s.dirty||!!s.host.querySelector('.review-composer [name=note]')?.value.trim()))&&!root.confirm('Có thay đổi hoặc nhận xét chưa lưu. Đóng tài liệu và bỏ phần chưa lưu?'))return true;
  if(!a?.startsWith('review-')){const s=sessionFor(el);if(alive(s)&&['delete-document','archive-topic'].includes(a))state.document={...s.doc};return false;}
  const s=sessionFor(el);if(!alive(s))return true;
  if(a==='review-edit'){const pane=s.host.querySelector('.review-source');pane.hidden=!pane.hidden;el.textContent=pane.hidden?'Sửa văn bản':'Ẩn trình sửa';if(!pane.hidden)s.host.querySelector('.review-textarea').focus();return true;}
  if(a==='review-focus'){if(!root.getSelection()?.isCollapsed)return true;const card=s.host.querySelector(`[data-comment-id="${el.dataset.id}"]`);s.host.querySelectorAll('.review-comment.active').forEach(n=>n.classList.remove('active'));card?.classList.add('active');card?.scrollIntoView({block:'nearest',behavior:'smooth'});const mark=s.host.querySelector(`mark[data-review-ids~="${el.dataset.id}"]`);for(let d=mark?.closest('details');d;d=d.parentElement?.closest('details'))d.open=true;mark?.scrollIntoView({block:'center',behavior:'smooth'});return true;}
  if(a==='review-jump'){const target=s.host.querySelector('#'+CSS.escape(el.dataset.target||''));for(let d=target?.closest('details');d;d=d.parentElement?.closest('details'))d.open=true;target?.scrollIntoView({block:'start',behavior:'smooth'});target?.classList.add('is-flash');setTimeout(()=>target?.classList.remove('is-flash'),1600);return true;}
  if(s.canComment&&a==='review-note'){compose(s,null,`[${el.dataset.topic||'Tóm tắt'}] `);return true;}
  if(s.local){
   if(a==='review-selection'){compose(s,s.anchor);return true;}
   if(a==='review-general'){compose(s,null);return true;}
   if(a==='review-cancel-comment'){s.host.querySelector('.review-composer').reset();s.host.querySelector('.review-composer').hidden=true;return true;}
   if(a==='review-download'){downloadOffline();return true;}
   if(a==='review-discard'){if(offlineSave(offlineAll().filter(r=>r.id!==el.dataset.id))){s.doc.annotations=s.doc.annotations.filter(r=>r.id!==el.dataset.id);renderComments(s);}return true;}
  }
  if(s.readOnly)return true;
  if(a==='review-general-feedback'){state.document={...s.doc};dialog('Yêu cầu chỉnh sửa','Góp ý gắn với phiên bản đang xem.',`<form data-form="changes" id="changes-form"><input type="hidden" name="path" value="${esc(s.doc.path)}"><input type="hidden" name="expected_hash" value="${s.doc.hash}"><label class="field"><span>Người nhận xét</span><input name="reviewer" value="Người dùng Studio" required></label><label class="field"><span>Bạn muốn sửa thế nào?</span><textarea name="note" required></textarea></label></form>`,'<button class="button primary" form="changes-form">Lưu góp ý</button>');return true;}
  if(a==='review-selection'){compose(s,s.anchor);return true;}
  if(a==='review-general'){compose(s,null);return true;}
  if(a==='review-cancel-comment'){s.host.querySelector('.review-composer').reset();s.host.querySelector('.review-composer').hidden=true;return true;}
  if(a==='review-save'){await save(s);return true;}
  if(a==='review-send'){
   if(s.dirty||s.revising)return true;const ids=s.doc.annotations.filter(r=>r.state==='open'&&r.hash===s.doc.hash).map(r=>r.id);if(!ids.length)return true;
   el.disabled=true;
   try{const r=await mutate('revise_annotations',{path:s.doc.path,expected_hash:s.doc.hash,annotation_ids:ids});s.revising=true;s.doc.annotations.forEach(r=>{if(ids.includes(r.id))r.state='queued';});watch(r.task,s,'revision');renderComments(s);setStatus(s,'Đã gửi nhận xét. Agent sẽ sửa, tự kiểm tra rồi trả lại bản để bạn xem.');}catch(e){el.disabled=false;throw e;}return true;
  }
  if(['review-resolve','review-discard','review-reanchor'].includes(a)){
   if(a==='review-reanchor'&&!s.anchor){toast('Bôi đen đoạn trong bản mới trước khi gắn lại nhận xét.');return true;}
   el.disabled=true;
   try{const r=await mutate('update_annotation',{path:s.doc.path,expected_hash:s.doc.hash,id:el.dataset.id,operation:a==='review-resolve'?'resolve':a==='review-discard'?'discard':'reanchor',anchor:s.anchor});s.doc.annotations=s.doc.annotations.map(row=>row.id===r.result.id?r.result:row);renderComments(s);}catch(e){el.disabled=false;throw e;}return true;
  }
  return false;
 }
 async function submit(form){
  if(form.dataset.form!=='annotation-create')return false;const s=sessionFor(form);if(!alive(s)||!s.canComment)return true;
  if(s.local){
   const note=form.elements.note.value.trim(),reviewer=form.elements.reviewer?.value.trim()||'Người duyệt';if(!note)return true;
   try{root.localStorage.setItem('mkt-offline-reviewer',reviewer);}catch{}
   const row={id:'OFF-'+Date.now().toString(36)+Math.random().toString(36).slice(2,8),path:s.doc.path,hash:s.doc.hash,anchor:s.composerAnchor||null,note:note.slice(0,2000),reviewer:reviewer.slice(0,100),state:'open',created:new Date().toISOString(),offline:true};
   if(offlineSave([...offlineAll(),row])){s.doc.annotations.push(row);form.reset();if(form.elements.reviewer)form.elements.reviewer.value=reviewer;form.hidden=true;renderComments(s);setStatus(s,'Đã lưu nhận xét trên trình duyệt này. Nhớ tải file nhận xét để mang về Studio.');}
   return true;
  }
  const submit=form.querySelector('[type=submit]');submit.disabled=true;
  try{const r=await mutate('add_annotation',{path:s.doc.path,expected_hash:s.doc.hash,anchor:s.composerAnchor,note:form.elements.note.value,reviewer:'Người dùng Studio'});s.doc.annotations.push(r.result);form.reset();form.hidden=true;renderComments(s);setStatus(s,'Đã lưu nhận xét. Tiếp tục góp ý hoặc gửi nhận xét để agent sửa.');}finally{submit.disabled=false;}
  return true;
 }
 async function tasksChanged(){
  for(const [id,infos] of pending){const t=state.tasks.find(t=>t.id===id);if(!t||['queued','running'].includes(t.status))continue;pending.delete(id);
   for(const info of infos){const s=sessions.get(info.sid);if(!alive(s)||info.project!==state.project)continue;
    if(info.kind==='qa'){s.checking=false;const q=t.result;if(q?.hash===s.doc.hash)s.doc.quality=q;else if(q?.passed!==undefined&&!q.hash)s.doc.quality=q;else setStatus(s,t.error||'Chưa kiểm tra được phiên bản này. Mở lại tài liệu để thử lại.');quality(s);continue;}
    if(info.kind==='save'){
     s.saving=false;s.checking=false;
     if(t.result?.saved){const changedWhileSaving=s.host.querySelector('.review-textarea').value!==info.content;if(!changedWhileSaving){s.dirty=false;await fresh(s);setStatus(s,t.result.qa?.passed===false?'Đã lưu · Có nội dung cần xử lý trước khi duyệt.':t.result.qa?'Đã lưu và kiểm tra xong.':'Đã lưu thay đổi.');}else{const d=await api(`/api/projects/${s.project}/document?path=${encodeURIComponent(s.doc.path)}`);s.doc=d;s.dirty=true;setStatus(s,'Đã lưu lượt trước; thay đổi hiện tại chưa lưu.');quality(s);}}
     else{setStatus(s,t.error||'Chưa lưu được. Nội dung bạn sửa vẫn giữ trong trình biên tập.');quality(s);}
    }else if(info.kind==='revision'){s.revising=false;await fresh(s);setStatus(s,t.status==='done'&&t.result?.annotations_ready?'Đã có bản sửa và kiểm tra xong. Xem lại các nhận xét rồi đánh dấu đã xử lý.':t.error||t.result?.message||'Lượt sửa cần kiểm tra thêm.');}
   }
  }
 }
 document.addEventListener('selectionchange',()=>{
  const selection=root.getSelection();for(const s of sessions.values()){if(!alive(s))continue;const reader=s.host.querySelector('.review-reader'),floating=s.host.querySelector('.selection-comment');if(!floating||!s.canComment)continue;
   const anchor=selection?.rangeCount?selectionAnchor(reader,selection.getRangeAt(0)):null;
   if(anchor&&!s.dirty){s.anchor=anchor;const rect=selection.getRangeAt(0).getBoundingClientRect();floating.style.left=Math.max(8,Math.min(rect.left,innerWidth-220))+'px';floating.style.top=Math.max(8,Math.min(rect.bottom+8,innerHeight-60))+'px';floating.hidden=false;}else floating.hidden=true;
  }
 });
 root.addEventListener('beforeunload',e=>{if(hasUnsavedEdits()){e.preventDefault();e.returnValue='';}});
 return {open,attach,handle,submit,tasksChanged,hasUnsavedEdits,isInteracting};
}
root.StudioEditor={install,selectionAnchor};
})(typeof window!=='undefined'?window:globalThis);
