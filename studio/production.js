/* Guided production and durable, project-scoped task feedback. */
(function(root){
'use strict';
const active=t=>['queued','running'].includes(t?.status);
function seoStep(article){
 if(['Finalized','Published','Live','Merged'].includes(article.status))return 4;
 if(article.docs.some(d=>d.stage==='draft'))return 3;
 if(article.status==='Outline-Approved')return 2;
 return article.docs.some(d=>d.stage==='outline')?1:0;
}
function videoStep(v){
 const w=v.workflow||{};
 if(w.video_approved)return 6;
 if(!w.script_approved)return 1;
 if(w.output)return 5;
 if(w.scene)return 4;
 if(w.prepared)return 3;
 if(w.script_approved)return 2;
 return 1;
}
function taskMatches(task,subject,requests){
 const c=task.context||{};
 if(subject.requestId&&task.request_id===subject.requestId)return true;
 if(!subject.id)return false;
 if(c.subject_kind===subject.kind&&c.subject_id===subject.id)return true;
 if(subject.kind==='video'&&c.ref===subject.id)return true;
 if(c.path&&subject.paths?.includes(c.path))return true;
 return requests.some(r=>r.id===task.request_id&&r.production?.kind===subject.kind&&r.production?.id===subject.id);
}
function blockedRequest(p){
 const latest=p.requests.find(r=>r.id===p.tasks[0]?.request_id)||p.requests[0]||p.req;
 return latest?.outcome?.state==='blocked'?latest:null;
}
function install(ctx){
 const {state,$,esc,button,pill,head,empty,field,area,select,api,perform,toast,close,fileURL,markdown}=ctx;
 let draft=null,submitting=false,previewKey='',previewGeneration=0;
 const readonly=()=>!!root.STUDIO_HTML;
 const go=(type,id)=>{close();location.hash=type+'/'+encodeURIComponent(id);};
 function parse(hash){const [type,id]=hash.replace(/^#/,'').split('/');return ['work','article','film','create'].includes(type)&&id?{type,id:decodeURIComponent(id)}:null;}
 function current(){return parse(location.hash);}
 function wizard(kind,options={}){
  draft={kind,title:options.title||'',brief:options.brief||'',audience:'',goal:'',duration:'45',platform:'tiktok',channel_id:options.channel||'',campaign_id:options.campaign||'',step:0};
  go('create',kind);
  if(state.view==='production')ctx.render();
 }
 function stepper(labels,currentStep){return '<ol class="production-steps">'+labels.map((l,i)=>`<li class="${i<currentStep?'complete':i===currentStep?'current':''}" ${i===currentStep?'aria-current="step"':''}><span>${i<currentStep?'✓':i+1}</span>${esc(l)}</li>`).join('')+'</ol>';}
 function createView(kind){
  if(readonly())return empty('Bản HTML chỉ xem','Mở Studio trên máy để tạo nội dung.');
  if(!draft||draft.kind!==kind)draft={kind,title:'',brief:'',audience:'',goal:'',duration:'45',platform:'tiktok',step:0};
  const d=draft,seo=kind==='seo';
  const labels=seo?['Thông tin bài viết','Kiểm tra & bắt đầu']:['Ý tưởng video','Kiểm tra & bắt đầu'];
  const overview=seo?'Agent nghiên cứu và tạo dàn ý → Bạn duyệt → Viết bản nháp → Bạn duyệt → Hoàn tất.':'Agent tạo kịch bản → Bạn duyệt → Chuẩn bị giọng & cảnh → Render & QA → Bạn duyệt video.';
  return head(seo?'Viết bài SEO mới':'Tạo video mới','Điền yêu cầu, xem lại và bắt đầu. Tiến độ và kết quả nằm trên cùng một trang.',button('Quay lại thư viện','production-library',`data-kind="${kind}"`))+stepper(labels,d.step)+
   `<form id="production-create" data-form="production-create" class="production-form panel">${d.step===0?
    field('title',seo?'Từ khóa chính':'Chủ đề video',d.title,'text',true)+
    field('audience','Nội dung dành cho ai?',d.audience)+field('goal','Người xem cần hiểu hoặc làm gì?',d.goal)+
    (seo?'':`<div class="form-grid">${select('platform','Nền tảng',[['tiktok','TikTok'],['youtube','YouTube Shorts'],['instagram','Instagram Reels'],['facebook','Facebook Reels']],d.platform)}${select('duration','Thời lượng mong muốn',[['30','30 giây'],['45','45 giây'],['60','60 giây']],d.duration)}</div>`)+
    area('brief','Yêu cầu thêm / Bài gốc / Nguồn tham khảo',d.brief)+
    '<p class="muted small">Có thể để trống các mục bổ sung. Agent sẽ dùng hồ sơ thương hiệu của project đang chọn.</p>':
    `<h2>${esc(d.title)}</h2><dl class="production-summary"><dt>Đối tượng</dt><dd>${esc(d.audience||'Theo hồ sơ thương hiệu')}</dd><dt>Mục tiêu</dt><dd>${esc(d.goal||'Theo chủ đề')}</dd>${seo?'':`<dt>Định dạng</dt><dd>${esc(d.platform)} · ${esc(d.duration)} giây · video dọc</dd>`}<dt>Yêu cầu thêm</dt><dd>${esc(d.brief||'Không có')}</dd></dl>`}
    <div class="production-explainer"><strong>Quy trình của nội dung này</strong><p>${overview}</p><p>Bước đầu sẽ dừng chờ bạn duyệt ${seo?'dàn ý':'kịch bản'}. Thời gian xử lý phụ thuộc dữ liệu và dịch vụ; tiến độ sẽ hiện ngay tại đây.</p>${!seo?'<p>Chuẩn bị giọng đọc và render là các bước riêng sau khi duyệt kịch bản, có thể dùng dịch vụ tính phí đã cấu hình.</p>':''}</div>
    ${!state.boot.capabilities?.codex?'<div class="notice">Máy chưa có Codex CLI. Bạn vẫn lưu được yêu cầu và copy sang agent; Studio sẽ giữ trang theo dõi kết quả.</div>':''}
    <div class="production-actions">${d.step?button('Sửa thông tin','production-back'):''}<button class="button primary" type="submit">${d.step?(state.boot.capabilities?.codex?'Bắt đầu '+(seo?'nghiên cứu & lên dàn ý':'viết kịch bản'):'Lưu yêu cầu'):'Tiếp tục'}</button></div></form>`;
 }
 function resolve(route=current()){
  if(!route||route.type==='create')return null;
  const req=route.type==='work'?state.data.requests.find(r=>r.id===route.id):null;
  const kind=req?.production?.kind||(route.type==='article'?'seo':route.type==='film'?'video':req?.kind);
  const id=req?.production?.id||(route.type==='work'?'':route.id);
  const item=(kind==='seo'?state.data.seo:state.data.video_jobs).find(r=>r.id===id);
  const paths=kind==='seo'?(item?.docs||[]).map(d=>d.path):item?[item.path+'/script.json',item.path+'/out.mp4',item.path+'/scene/index.html']:[];
  const subject={kind,id,requestId:req?.id,paths};
  const requests=state.data.requests.filter(r=>r.id===req?.id||r.production?.kind===kind&&r.production?.id===id);
  const tasks=state.tasks.filter(t=>taskMatches(t,subject,state.data.requests));
  return {req,item,kind,id,subject,requests,tasks,busy:tasks.some(active)};
 }
 function runButton(label,op,extra='',disabled=false){return button(label,'production-action',`data-op="${op}" ${extra}${disabled||readonly()||state.taskConnectionError?' disabled':''}`,'primary');}
 function nextStep(p){
  const {item:r,kind,busy,req}=p;
  if(busy){const t=p.tasks.find(active);return `<div class="production-status" role="status"><span class="spinner"></span><div><strong>${t.status==='queued'?'Đang chờ đến lượt':'Đang xử lý'}</strong><p>${esc(ctx.actionName(t.action))}. Bạn có thể rời trang; Studio lưu tiến độ và thông báo khi xong.</p></div>${button('Dừng','cancel-task',`data-id="${esc(t.id)}"`)}</div>`;}
  const waiting=blockedRequest(p);
  if(waiting){
   const report=waiting.outcome,missing=report.code==='serp_config_missing',configured=state.data.connections?.serp?.configured;
   if(report.code==='qa_failed')return `<section class="production-next production-blocked"><div><small>CẦN CHỈNH NỘI DUNG</small><h2>Bản này cần xử lý trước khi duyệt</h2><p>${esc(report.message)}</p><p>Bạn có thể nhận xét ngay tại đoạn cần sửa ở bên dưới. Studio sẽ tự kiểm tra lại sau lượt sửa.</p></div>${button('Đọc và nhận xét','production-review','','primary')}</section>`;
   const title=missing&&!configured?'Nghiên cứu đang chờ kết nối Google':'Nghiên cứu đang chờ bổ sung';
   const message=missing&&configured?'Đã có cấu hình DataForSEO. Tiếp tục để agent kiểm tra kết nối và các dữ liệu còn thiếu; chưa có dàn ý để duyệt.':report.message;
   return `<section class="production-next production-blocked" role="status"><div><small>CHƯA THỂ TIẾP TỤC</small><h2>${esc(title)}</h2><p>${esc(message)}</p><p>Lý do dừng và các câu hỏi cần bổ sung được hiển thị bên dưới.</p></div><div class="production-actions">${missing&&!configured?button('Kết nối DataForSEO','production-connection','','primary'):runButton('Tiếp tục nghiên cứu','request',`data-id="${esc(waiting.id)}"`)}${button('Bổ sung yêu cầu','edit-request',`data-id="${esc(waiting.id)}"`)}${missing&&configured?button('Đổi kết nối','production-connection'):''}</div></section>`;
  }
  let title,desc,action='';
  if(!r){title=req?.result_path||req?.status==='Hoàn tất lượt agent'?'Agent đã kết thúc lượt xử lý':'Sẵn sàng bắt đầu';desc=req?.result_path?'Đọc kết quả bên dưới để xem đầu ra hoặc thông tin cần bổ sung. Chưa xác định được bài/video để chuyển bước tự động.':'Chưa chạy sản xuất. Bấm bắt đầu để tạo '+(kind==='seo'?'dàn ý.':'kịch bản.');action=req?runButton(req.result_path?'Tiếp tục xử lý':'Bắt đầu', 'request',`data-id="${esc(req.id)}"`)+button('Bổ sung yêu cầu','edit-request',`data-id="${esc(req.id)}"`):'';}
  else if(kind==='seo'){
   const step=seoStep(r);
   if(step===4){title='Bài viết đã hoàn tất';desc='Bạn có thể xem bản cuối và lấy nội dung để bàn giao.';}
   else if(step===3){title='Đọc và duyệt bản nháp';desc='Đọc bản nháp, nhận xét ngay tại đoạn cần sửa hoặc duyệt khi phù hợp. Studio tự kiểm tra nội dung sau mỗi lượt sửa.';const d=r.docs.find(d=>d.stage==='draft');action=button('Đọc và nhận xét bản nháp','document',`data-path="${esc(d.path)}"`,'primary');}
   else if(step===2){title='Dàn ý đã được duyệt';desc='Bước tiếp theo: viết bản nháp từ dàn ý này và kiểm tra chất lượng.';action=runButton('Viết bản nháp','continue');}
   else if(step===1){title='Dàn ý sẵn sàng để xem';desc='Mở dàn ý, xem nội dung và nguồn; duyệt khi phù hợp. Sau khi duyệt, nút viết bản nháp sẽ xuất hiện tại đây.';action=button('Mở & duyệt dàn ý','document',`data-path="${esc(r.docs.find(d=>d.stage==='outline').path)}"`,'primary');}
   else{title='Chưa có dàn ý';desc='Nghiên cứu chủ đề và tạo dàn ý trước khi viết bài.';action=runButton('Nghiên cứu & lên dàn ý','continue');}
  }else{
   const w=r.workflow||{},step=videoStep(r);
   if(!r.version){title='Cần kiểm tra video';desc=r.status;}
   else if(step===6){title='Video đã hoàn tất và được duyệt';desc='Xem MP4 bên dưới hoặc tải file để bàn giao.';}
   else if(step===5){title=w.video_qa?'Video đã qua QA · Chờ bạn duyệt':'Đã render · Cần kiểm tra video';desc='Xem video bên dưới, chạy QA rồi duyệt đúng phiên bản.';action=w.video_qa?runButton('Duyệt video','approve-video','data-stage="video"'):runButton('Kiểm tra video','qa_video','data-stage="video"');}
   else if(step===4){title='Đã có cảnh · Sẵn sàng render';desc='Xuất video MP4 từ kịch bản, giọng và cảnh hiện tại.';action=runButton('Render video MP4','render_video','',!w.script_approved||!w.prepared);}
   else if(step===3){title='Đã chuẩn bị giọng đọc · Cần dựng cảnh';desc='Agent dựng cảnh theo kịch bản đã duyệt. Khi xong, nút render sẽ xuất hiện tại đây.';action=runButton('Dựng cảnh video','continue');}
   else if(step===2){title='Kịch bản đã được duyệt';desc='Chuẩn bị giọng đọc và đầu vào cho phiên bản này. Bước này có thể gọi dịch vụ tính phí đã cấu hình.';action=runButton('Chuẩn bị giọng & đầu vào','prepare_video');}
   else{title=w.script_qa?'Kịch bản đã qua QA · Chờ bạn duyệt':'Kịch bản cần kiểm tra';desc='Đọc kịch bản và storyboard bên dưới, kiểm tra rồi duyệt trước khi dựng video.';action=w.script_qa?runButton('Duyệt kịch bản','approve-video','data-stage="script"'):runButton('Kiểm tra kịch bản','qa_video','data-stage="script"');}
  }
  if(!r&&req&&(!state.boot.capabilities?.codex||p.tasks[0]?.result?.needs_agent)){title='Cần agent để tiếp tục';desc='Máy chưa có Codex CLI. Copy yêu cầu sang agent đã kết nối; khi có đầu ra, mở lại nội dung để xem và duyệt.';action=button('Copy yêu cầu cho agent','copy-request',`data-id="${esc(req.id)}"`,'primary')+button('Bổ sung yêu cầu','edit-request',`data-id="${esc(req.id)}"`);}
  if(!r&&req?.status==='Hoàn tất lượt agent'&&!req.result_path)desc='Lượt xử lý chưa trả file kết quả. Xem nhật ký bên dưới để kiểm tra hoặc bổ sung yêu cầu trước khi tiếp tục.';
  return `<section class="production-next"><div><small>BƯỚC TIẾP THEO</small><h2>${esc(title)}</h2><p>${esc(desc)}</p></div><div class="production-actions">${action}</div></section>`;
 }
 function taskHTML(t){
  const labels={queued:'Đang chờ',running:'Đang chạy',done:'Đã xong bước xử lý',blocked:'Chờ bổ sung · Chưa hoàn tất',failed:'Có lỗi',cancelled:'Đã dừng','qa-failed':'QA chưa đạt'};
  return `<article class="production-task ${t.status==='failed'||t.status==='qa-failed'?'task-error':''}"><strong>${esc(ctx.actionName(t.action))}</strong> ${pill(labels[t.status]||t.status)}<p>${esc(t.error||t.result?.message||'')}</p>${t.result?.needs_agent?'<p>Chưa chạy agent trên máy. Dùng nút Copy yêu cầu để giao cho agent đã kết nối.</p>':''}${t.result?.qa?.output||t.result?.output?'<details><summary>Kết quả kiểm tra</summary><pre class="code-log">'+esc(t.result.qa?.output||t.result.output)+'</pre></details>':''}<details><summary>Nhật ký chi tiết</summary><pre class="code-log">${esc(t.log||'Chưa có nhật ký')}</pre></details></article>`;
 }
 function preview(p){
  const {item:r,kind,req}=p;
  const waiting=blockedRequest(p);
  if(waiting?.result_path&&waiting.outcome.code!=='qa_failed')return `<section class="panel production-result"><h2>Vì sao xử lý dừng?</h2><div id="production-preview" data-path="${esc(waiting.result_path)}"></div></section>`;
  if(!r)return req?.result_path?`<section class="panel"><h2>Kết quả lượt xử lý</h2><div id="production-preview" data-path="${esc(req.result_path)}"></div></section>`:'';
  if(kind==='seo'){
   const docs=r.docs,preferred=docs.find(d=>d.stage===(seoStep(r)===4?'final':seoStep(r)===3?'draft':'outline'))||docs[0];
   return `<section class="panel production-result"><div class="section-title"><h2>Nội dung bài viết</h2><div class="quick-links">${docs.map(d=>button(d.stage==='outline'?'Dàn ý':d.stage==='draft'?'Bản nháp':'Bản cuối','production-preview',`data-path="${esc(d.path)}"`,'small-button')).join('')}</div></div>${preferred?`<div id="production-preview" data-path="${esc(state.productionPreview&&docs.some(d=>d.path===state.productionPreview)?state.productionPreview:preferred.path)}"></div>`:'<p>Đầu ra sẽ hiện ở đây sau khi nghiên cứu hoàn tất.</p>'}</section>`;
  }
  if(!r.version)return '';
  return `<section class="panel production-result"><div class="section-title"><h2>${r.workflow?.output?'Video MP4':'Kịch bản & storyboard'}</h2>${button('Mở / sửa kịch bản','document',`data-path="${esc(r.path+'/script.json')}"`,'small-button')}${!readonly()?button('Các bước & phiên bản','production-video-tools',`data-id="${esc(r.id)}"`,'small-button'):''}</div>${r.workflow?.output?`<video class="production-video" controls preload="metadata" src="${fileURL(r.path+'/out.mp4')}"></video><p><a class="button" href="${fileURL(r.path+'/out.mp4')}" download>Tải MP4</a></p>`:`<div id="production-preview" data-path="${esc(r.path+'/script.json')}"></div>`}${r.review?`<details><summary>Xem storyboard</summary><iframe class="preview-frame" sandbox="allow-scripts" title="Storyboard video" src="${fileURL(r.review)}"></iframe></details>`:''}</section>`;
 }
 function view(){
  const route=current();if(!route)return '';
  if(route.type==='create')return createView(route.id==='video'?'video':'seo');
  const p=resolve(route);if(!p?.req&&!p?.item)return empty('Không tìm thấy nội dung','Nội dung có thể đã được lưu trữ. Quay lại thư viện để chọn lại.','production-library','Về thư viện');
  const step=p.item?(p.kind==='seo'?seoStep(p.item):videoStep(p.item)):0;
  const labels=p.kind==='seo'?['Nghiên cứu','Duyệt dàn ý','Viết bản nháp','Duyệt bản nháp','Hoàn tất']:['Ý tưởng','Kiểm tra & duyệt kịch bản','Giọng đọc','Dựng cảnh','Render','QA & duyệt video','Hoàn tất'];
  return head(p.item?.title||p.req?.title,p.kind==='seo'?'Bài SEO · Theo dõi từ dàn ý đến bản cuối':'Video · Theo dõi từ kịch bản đến MP4',button('Về thư viện','production-library',`data-kind="${esc(p.kind)}"`))+stepper(labels,step)+
   '<div id="production-live">'+live(p)+'</div>'+preview(p)+
   `<section class="panel production-history"><h2>Lịch sử xử lý</h2><div id="production-tasks">${p.tasks.map(taskHTML).join('')||'<p>Chưa có lượt xử lý.</p>'}</div>${p.requests.map(r=>`<details><summary>${esc(r.title)} · ${esc(r.outcome?.state==='blocked'?'Chờ bổ sung':r.status)}</summary><p>${esc(r.brief)}</p>${button('Copy yêu cầu','copy-request',`data-id="${esc(r.id)}"`)}${r.result_path?button('Đọc kết quả lượt này','document',`data-path="${esc(r.result_path)}"`):''}</details>`).join('')}</section>`;
 }
 function live(p){const latest=p.tasks[0],error=latest&&!active(latest)&&['failed','qa-failed','cancelled'].includes(latest.status);return (state.taskConnectionError?'<div class="notice" role="alert">Mất kết nối cập nhật tiến độ. Studio đang thử kết nối lại; đừng bấm chạy thêm.</div>':'')+(error?`<div class="notice" role="alert"><div><strong>${latest.status==='cancelled'?'Lượt xử lý đã dừng':'Bước vừa chạy chưa hoàn tất'}</strong><p>${esc(latest.error||'Xem chi tiết QA và nhật ký bên dưới. Nội dung chưa được duyệt.')}</p></div></div>`:'')+nextStep(p);}
 async function loadPreview(){
  const node=$('#production-preview');if(!node)return;
  const path=node.dataset.path,project=state.project,key=project+':'+path;
  if(previewKey===key&&node.dataset.loaded)return;
  const generation=++previewGeneration;previewKey=key;
  node.innerHTML='<p class="muted">Đang mở nội dung…</p>';
  try{const r=await api(`/api/projects/${project}/document?path=${encodeURIComponent(path)}`);if(generation!==previewGeneration||project!==state.project||!node.isConnected)return;
   let content=path.endsWith('.md')?markdown(r.content,path):'<pre class="code-log">'+esc(r.content)+'</pre>';
   if(path.endsWith('script.json')){try{const script=JSON.parse(r.content);content='<h3>'+esc(script.title||'Kịch bản')+'</h3>'+ (script.scenes||[]).map((scene,i)=>'<section class="production-scene"><small>CẢNH '+(i+1)+' · '+esc(scene.duration)+' giây</small><h3>'+esc(scene.heading)+'</h3><p>'+esc(scene.text)+'</p><p><strong>Lời đọc:</strong> '+esc(scene.narration)+'</p><p class="muted small">Nguồn: '+esc(JSON.stringify(scene.sources||[]))+'</p></section>').join('');}catch{}}
   node.innerHTML='<div class="doc-reader">'+content+'</div>'+button(r.editable?'Mở để biên tập / duyệt':'Mở bản đầy đủ','document',`data-path="${esc(path)}"`);node.dataset.loaded='true';if(ctx.attachReview)ctx.attachReview(node,r);
  }catch(e){if(node.isConnected)node.innerHTML='<p role="alert">'+esc(e.message)+'</p>';}
 }
 function refresh(){if(state.view!=='production'||current()?.type==='create')return;const p=resolve();if(!p)return;const liveNode=$('#production-live');if(liveNode){const html=live(p);if(liveNode.dataset.rendered!==html){liveNode.innerHTML=html;liveNode.dataset.rendered=html;}}const tasks=$('#production-tasks');if(tasks&&!tasks.querySelector('details[open]')){const html=p.tasks.map(taskHTML).join('')||'<p>Chưa có lượt xử lý.</p>';if(tasks.dataset.rendered!==html){tasks.innerHTML=html;tasks.dataset.rendered=html;}}}
 async function continueItem(p){
  const {kind,item:r}=p;
  const brief=kind==='seo'?`Tiếp tục đúng bài ${r.slug}. Kiểm topic_status trước khi làm. Nếu Outline-Approved thì thực hiện drafting từ outline đã duyệt và QA, dừng chờ duyệt draft. Nếu chưa có outline thì nghiên cứu và lập outline, dừng chờ duyệt. Không tự duyệt hoặc publish.`:
   `Tiếp tục đúng job ${r.id}, phiên bản ${r.version}, thư mục ${r.path}. Không tạo job khác. Kiểm gate hiện tại; dựng scene/index.html từ kịch bản đã duyệt, giọng/prepared và brand manifest. Dừng sau dựng cảnh để user render; không tự duyệt, không publish.`;
  const created=await perform('create_request',{kind,title:((kind==='seo'?'Viết tiếp: ':'Dựng cảnh: ')+(r.keyword||r.title||r.id)).slice(0,180),brief,target:r.id});
  go('work',created.result.id);
  await perform('run_agent',{request_id:created.result.id,subject_kind:kind,subject_id:r.id});
 }
 async function handle(el){
  const a=el.dataset.act;
  if(a==='production-review'){$('#production-preview')?.scrollIntoView({block:'start',behavior:'smooth'});return true;}
  if(a==='production-connection'){
   if(readonly())return true;
   ctx.dialog('Kết nối nghiên cứu Google','DataForSEO · Chỉ lưu cho project đang chọn',`<form id="serp-connection" data-form="serp-connection" autocomplete="off"><p>Nhập API login và API password từ <a href="https://app.dataforseo.com/api-access" target="_blank" rel="noopener">trang API Access của DataForSEO</a>.</p>${field('login','API login','','text',true)}${field('password','API password','','password',true)}<p class="muted small">Thông tin được lưu trên máy trong cấu hình riêng của project, không đưa vào brief, nhật ký tác vụ hoặc bản HTML xuất. Lưu kết nối chưa gọi API; lần nghiên cứu tiếp theo có thể dùng phí của nhà cung cấp.</p></form>`, '<button class="button" data-act="close">Đóng</button><button class="button primary" type="submit" form="serp-connection">Lưu kết nối</button>');
   $('#serp-connection [name=password]').autocomplete='new-password';return true;
  }
  if(a==='production-library'){close();location.hash=el.dataset.kind==='video'?'video':'seo';return true;}
  if(a==='production-open'){go(el.dataset.type,el.dataset.id);return true;}
  if(a==='production-back'){draft.step=0;ctx.render();return true;}
  if(a==='production-video-tools'){ctx.videoTools(el.dataset.id);return true;}
  if(a==='production-preview'){state.productionPreview=el.dataset.path;ctx.render();return true;}
  if(a==='production-inbox'){inbox();return true;}
  if(a!=='production-action')return false;
  if(readonly()||submitting||state.taskConnectionError)return true;
  const p=resolve();if(!p||p.busy)return true;
  submitting=true;el.disabled=true;
  try{
   const op=el.dataset.op;
   if(op==='request')await perform('run_agent',{request_id:el.dataset.id});
   else if(op==='continue')await continueItem(p);
   else if(op==='approve-video')await ctx.approveVideo(p.item,el.dataset.stage);
   else await perform(op,{ref:p.id,stage:el.dataset.stage,subject_kind:p.kind,subject_id:p.id});
  }finally{submitting=false;if(el.isConnected)el.disabled=false;refresh();}
  return true;
 }
 async function submit(form){
  if(form.dataset.form==='serp-connection'){
   if(readonly()||submitting)return true;
   submitting=true;
   try{const f=new FormData(form);await perform('save_serp_connection',{login:f.get('login'),password:f.get('password')});form.reset();close();}finally{submitting=false;}
   return true;
  }
  if(form.dataset.form!=='production-create')return false;
  if(submitting||readonly())return true;
  const f=new FormData(form);
  if(draft.step===0){for(const k of ['title','brief','audience','goal','duration','platform'])if(f.has(k))draft[k]=String(f.get(k)).trim();if(!draft.title)return true;draft.step=1;ctx.render();return true;}
  submitting=true;form.querySelectorAll('button').forEach(b=>b.disabled=true);
  try{
   const d=draft,brief=[d.brief,d.audience?'Đối tượng: '+d.audience:'',d.goal?'Mục tiêu: '+d.goal:'',d.kind==='video'?`Video dọc ${d.duration} giây cho ${d.platform}. Tạo kịch bản và storyboard, chạy QA rồi dừng chờ duyệt kịch bản.`:'Nghiên cứu keyword và tạo outline, kiểm tra rồi dừng chờ user duyệt.'].filter(Boolean).join('\n\n');
   const r=await perform('create_request',{kind:d.kind,title:d.title,brief,channel_id:d.channel_id||'',campaign_id:d.campaign_id||'',platforms:d.kind==='video'?[d.platform]:['website']});
   go('work',r.result.id);draft=null;
   if(state.boot.capabilities?.codex)await perform('run_agent',{request_id:r.result.id});
  }finally{submitting=false;form.querySelectorAll('button').forEach(b=>b.disabled=false);refresh();}
  return true;
 }
 function taskTarget(t){
  const c=t.context||{},r=state.data.requests.find(r=>r.id===t.request_id);
  if(r&&['seo','video'].includes(r.kind))return {type:'work',id:r.id,title:r.title};
  if(c.subject_id)return {type:c.subject_kind==='video'?'film':'article',id:c.subject_id};
  const v=state.data.video_jobs.find(v=>v.id===c.ref);if(v)return {type:'film',id:v.id,title:v.title};
  const article=state.data.seo.find(a=>a.docs.some(d=>d.path===c.path));if(article)return {type:'article',id:article.id,title:article.title};
  return null;
 }
 function seen(){try{return JSON.parse(localStorage.getItem('studio-notifications:'+state.project)||'{}');}catch{return {};}}
 function notify(){
  const node=$('#production-notifications');if(!node)return;
  const read=seen(),unread=state.tasks.filter(t=>!active(t)&&read[t.id]!==t.status).length;
  const label='Thông báo'+(unread?' · '+unread:'');if(node.textContent!==label)node.textContent=label;node.setAttribute('aria-label','Thông báo · '+unread+' chưa đọc');
 }
 function inbox(){
  const read=seen();
  ctx.dialog('Thông báo & tiến độ','Kết quả được giữ lại theo project. Mỗi thông báo dẫn về nội dung liên quan.',state.tasks.map(t=>{const target=taskTarget(t);return `<div class="notification-item">${target?'<h3>'+esc(target.title||target.id)+'</h3>':''}${taskHTML(t)}${target?button(active(t)?'Theo dõi tiến độ':'Mở kết quả & bước tiếp theo','production-open',`data-type="${target.type}" data-id="${esc(target.id)}"`):button('Xem tác vụ','production-operations')}</div>`;}).join('')||'<p>Chưa có thông báo.</p>','',true);
  for(const t of state.tasks)if(!active(t))read[t.id]=t.status;
  try{localStorage.setItem('studio-notifications:'+state.project,JSON.stringify(read));}catch{}
  notify();
 }
 function afterRender(){if(state.view==='production')loadPreview();notify();}
 function requestCards(kind){const rows=state.data.requests.filter(r=>r.kind===kind&&!r.production);return rows.length?`<section class="panel production-requests"><h2>${kind==='seo'?'Bài':'Video'} đang khởi tạo</h2>${rows.map(r=>`<div class="review-row"><div class="row-main"><strong>${esc(r.title)}</strong><small>${esc(r.outcome?.state==='blocked'?'Chờ bổ sung':r.status)}</small></div>${button('Mở tiến độ','production-open',`data-type="work" data-id="${esc(r.id)}"`)}</div>`).join('')}</section>`:'';}
 return {parse,wizard,go,view,handle,submit,refresh,notify,afterRender,requestCards};
}
root.StudioProduction={install,seoStep,videoStep,taskMatches,blockedRequest};
})(typeof window!=='undefined'?window:globalThis);
