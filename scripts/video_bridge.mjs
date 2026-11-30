// Pinned LumReels adapter. Stdout/stderr are logs; action results are atomic JSON files.
import fs from 'node:fs';
import path from 'node:path';
import { pathToFileURL } from 'node:url';
import { spawn } from 'node:child_process';
import crypto from 'node:crypto';
import { createRequire } from 'node:module';

const req = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const v = path.resolve(req.version_dir), scene = path.join(v, 'scene');
const load = p => JSON.parse(fs.readFileSync(path.join(v, p), 'utf8'));
const moduleAt = p => import(pathToFileURL(path.join(req.engine, p)).href);
process.env.MKT_VIDEO_FONT_MANIFEST = path.join(v, 'font-manifest.json');
process.env.LUMREELS_HF_SLOTS = '1';

function local(p) {
  const f = fs.realpathSync(path.resolve(v, p));
  if (!f.startsWith(v + path.sep)) throw new Error('Asset nằm ngoài version: ' + p);
  return f;
}
async function ff(args) {
  return await new Promise((resolve, reject) => {
    const p = spawn('ffmpeg', ['-y', '-hide_banner', '-nostats', '-nostdin', '-filter_complex_threads', '1', ...args]);
    let out=''; p.stdout.on('data', d => out+=d); p.stderr.on('data', d => out+=d);
    const timer=setTimeout(()=>{p.kill();},180_000);
    p.on('error',e=>{clearTimeout(timer);reject(e);});
    p.on('close',code=>{clearTimeout(timer);code===0?resolve(out):reject(new Error(out.slice(-1500)));});
  });
}
function audioSpec() {
  const file = path.join(scene, 'audio.json');
  const spec = fs.existsSync(file) ? JSON.parse(fs.readFileSync(file,'utf8')) : {music:{style:'chill',gain:-18},sfx:[]};
  if (spec.voice) throw new Error('voice do TTS adapter quản lý; bỏ voice trong audio.json');
  return spec;
}
async function fullProbe(file){
  const {run}=await moduleAt('engine/lib.mjs');
  const r=await run('ffprobe',['-v','error','-show_entries','stream=codec_type,codec_name,width,height,r_frame_rate:format=duration','-of','json',file]);
  if(r.code!==0)throw new Error('ffprobe lỗi: '+r.out.slice(-500));
  return JSON.parse(r.out);
}
async function mixAudio(silent) {
  const p=load('prepared.json'), work=path.join(v,'.audio');fs.mkdirSync(work,{recursive:true});
  const {buildMix,muxAudio,measureLoudness}=await moduleAt('engine/audio/mix.mjs');
  const spec=audioSpec(), args=[], chains=[], labels=[];
  const fmt='aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo';
  p.segments.forEach((s,i)=>{
    local(s.file); if(s.t+s.duration>p.duration+.01)throw new Error('Lời vượt cuối video');
    args.push('-i',local(s.file));chains.push(`[${i}:a]${fmt},adelay=${Math.round(s.t*1000)}:all=1[a${i}]`);labels.push(`[a${i}]`);
  });
  if(!labels.length)throw new Error('Thiếu giọng đọc đã chuẩn bị');
  chains.push(`${labels.join('')}amix=inputs=${labels.length}:normalize=0:duration=longest,apad,atrim=0:${p.duration}[voice]`);
  const narration=path.join(work,'narration.wav');
  await ff([...args,'-filter_complex',chains.join(';'),'-map','[voice]','-ar','48000','-ac','2',narration]);
  let premix=narration, warnings=[];
  if(spec.music||(spec.sfx||[]).length){
    const bg=await buildMix(scene,{duration:p.duration,workDir:path.join(work,'background'),spec,seedKey:'marketing-video'});
    warnings=bg.warnings;
    if(warnings.length)throw new Error(warnings.join('; '));
    premix=path.join(work,'premix.wav');
    await ff(['-i',narration,'-i',bg.wav,'-filter_complex',
      '[0:a]asplit=2[voice][key];[1:a]volume=-18dB[music];[music][key]sidechaincompress=threshold=0.025:ratio=4:attack=20:release=350[duck];[voice][duck]amix=inputs=2:normalize=0[out]',
      '-map','[out]','-t',String(p.duration),premix]);
  }
  const measured=await ff(['-i',premix,'-af','loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json','-f','null','-']);
  const stats=JSON.parse(measured.match(/\{[^{}]*"input_i"[^{}]*\}/)[0]);
  const wav=path.join(work,'mix.wav');
  await ff(['-i',premix,'-af',`loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=${stats.input_i}:measured_TP=${stats.input_tp}:measured_LRA=${stats.input_lra}:measured_thresh=${stats.input_thresh}:offset=${stats.target_offset}:linear=true`,
    '-ar','48000','-ac','2',wav]);
  await muxAudio(silent,wav,path.join(v,'out.mp4'),p.duration);
  return {ok:true,...await measureLoudness(path.join(v,'out.mp4')),warnings};
}

async function inspectScene() {
  const {fontCheck,findChrome}=await moduleAt('engine/fontcheck.mjs');
  const {syncLib}=await moduleAt('engine/lib.mjs');syncLib(scene);
  const p=load('prepared.json'), s=load('script.json'), brand=load('brand.json');
  let t=0;const times=[];
  for(const c of s.scenes){times.push(t+.6,t+c.duration/2,Math.max(t+.6,t+c.duration-.1));t+=c.duration;}
  for(const line of p.segments)times.push(line.t+.2,Math.min(line.end-.05,line.t+.7));
  const fonts=await fontCheck(scene,{times});
  const issues=(fonts.issues||[]).map(x=>JSON.stringify(x));
  if(fonts.skipped)issues.push('Font QA bị bỏ qua: '+fonts.skipped);
  // Request interception enforces offline scene assets in addition to upstream static lint.
  const engineRequire=createRequire(path.join(req.engine,'package.json'));
  const pkg=engineRequire('puppeteer-core'), puppeteer=pkg.default||pkg;
  const http=await import('node:http');
  const mime={'.html':'text/html','.js':'text/javascript','.css':'text/css','.ttf':'font/ttf','.woff2':'font/woff2','.png':'image/png','.svg':'image/svg+xml'};
  const server=http.createServer((req,res)=>{
    try{
      const rel=decodeURIComponent(new URL(req.url,'http://x').pathname).replace(/^\/+/, '')||'index.html';
      const f=fs.realpathSync(path.join(scene,rel));
      if(!f.startsWith(scene+path.sep)||!fs.statSync(f).isFile()){res.writeHead(404).end();return;}
      res.setHeader('Content-Type',mime[path.extname(f)]||'application/octet-stream');fs.createReadStream(f).pipe(res);
    }catch{res.writeHead(404).end();}
  });
  await new Promise(resolve=>server.listen(0,'127.0.0.1',resolve));
  let browser;
  const samples=[];
  try{
    browser=await puppeteer.launch({executablePath:findChrome(),headless:true});const page=await browser.newPage();
    await page.setViewport({width:1080,height:1920});await page.setRequestInterception(true);
    const origin=`http://127.0.0.1:${server.address().port}`;
    page.on('request',r=>{const u=r.url();if(u.startsWith(origin+'/')||u.startsWith('data:'))r.continue();else{issues.push('Network ngoài scene: '+u);r.abort();}});
    page.on('pageerror',e=>issues.push(String(e)));
    await page.goto(origin,{waitUntil:'networkidle0'});await page.evaluate(()=>window.__scene.ready);
    for(const time of [...new Set(times)]){
      await page.evaluate(t=>window.__scene.seek(t),time);
      const sample=await page.evaluate((allowedColors)=>{
        const visible=e=>{const s=getComputedStyle(e),r=e.getBoundingClientRect();return s.display!=='none'&&s.visibility!=='hidden'&&+s.opacity>.05&&r.width>0&&r.height>0&&e.checkVisibility({checkOpacity:true,checkVisibilityCSS:true});};
        const colors=new Set(allowedColors.map(hex=>{const e=document.createElement('span');e.style.color=hex;document.body.append(e);const c=getComputedStyle(e).color;e.remove();return c;}));
        const badColors=[],unmarked=[];
        for(const e of document.querySelectorAll('body *')){
          if(!visible(e)||['SCRIPT','STYLE','LINK'].includes(e.tagName))continue;
          const own=[...e.childNodes].filter(n=>n.nodeType===3).map(n=>n.textContent).join('').trim();
          if(own&&!e.hasAttribute('data-video-text')&&!e.classList.contains('index'))unmarked.push(own);
          const c=getComputedStyle(e);
          for(const prop of ['color','backgroundColor','borderTopColor','borderLeftColor']){
            const color=c[prop];if(!color||color==='rgba(0, 0, 0, 0)'||color==='transparent')continue;
            if(!colors.has(color))badColors.push(prop+': '+color);
          }
          const bg=c.backgroundImage;
          if(bg&&bg!=='none')for(const color of bg.match(/rgba?\([^)]+\)/g)||[]){if(!colors.has(color)&&color!=='rgba(0, 0, 0, 0)')badColors.push('gradient: '+color);}
        }
        const text=[...document.querySelectorAll('[data-video-text]')].filter(visible).map(e=>{
          const r=e.getBoundingClientRect(),c=getComputedStyle(e);
          return {text:e.textContent,kind:e.dataset.videoText,caption:e.hasAttribute('data-video-caption'),left:r.left,right:r.right,top:r.top,bottom:r.bottom,
            font:c.fontFamily,size:parseFloat(c.fontSize),overflow:e.scrollHeight>e.clientHeight+2||e.scrollWidth>e.clientWidth+2,color:c.color};});
        const logo=[...document.querySelectorAll('[data-video-logo]')].some(e=>visible(e)&&e.complete&&e.naturalWidth>0);
        return {text,logo,badColors:[...new Set(badColors)],unmarked};
      }, (()=>{const out=[];function collect(x){if(typeof x==='string'&&/^#[0-9a-f]{6}$/i.test(x))out.push(x);else if(x&&typeof x==='object')for(const [k,y]of Object.entries(x))if(!['legacy','seasonal'].includes(k))collect(y);}collect(brand.colors);return out;})());
      samples.push({time,...sample});
      issues.push(...sample.badColors.map(x=>'Màu ngoài brand tại '+time+'s: '+x));
      issues.push(...sample.unmarked.map(x=>'Chữ chưa gắn data-video-text: '+x));
      if(!sample.logo)issues.push(`Không thấy logo tại ${time}s`);
      let start=0, current=s.scenes.at(-1);
      for(const c of s.scenes){if(time>=start&&time<start+c.duration){current=c;break;}start+=c.duration;}
      for(const expected of [current.heading,current.text].filter(Boolean)){
        if(!sample.text.some(x=>x.text===expected))issues.push(`Thiếu chữ đã duyệt tại ${time}s: ${expected}`);
      }
      const line=p.segments.find(x=>time>=x.t&&time<=x.end);
      const caption=sample.text.filter(x=>x.caption).map(x=>x.text).join('');
      if((line?.text||'')!==caption)issues.push(`Caption lệch tại ${time}s`);
      for(const x of sample.text){
        if(!x.text)continue;
        if(x.left<79||x.right>901||x.top<179||x.bottom>1621||x.overflow)issues.push(`Chữ tràn vùng an toàn tại ${time}s: ${x.text}`);
        if(x.size<28)issues.push('Chữ <28px: '+x.text);
        if(!x.font.includes(brand.fonts.family))issues.push('Font ngoài brand: '+x.font);
        const allowed=s.scenes.flatMap(c=>[c.heading,c.text,c.narration]).concat(s.cta_url);
        if(!allowed.includes(x.text))issues.push('Chữ ngoài kịch bản: '+x.text);
      }
    }
    if(!samples.some(x=>x.text.some(y=>y.text===s.cta_url)))issues.push('Thiếu CTA URL ở cảnh cuối');
    // Same timestamp after a reverse seek must produce the same pixels.
    const frameHashes=[];
    for(const time of [1,p.duration-1,1]){
      await page.evaluate(t=>window.__scene.seek(t),time);
      frameHashes.push(crypto.createHash('sha256').update(await page.screenshot()).digest('hex'));
    }
    if(frameHashes[0]!==frameHashes[2])issues.push('Cảnh không tất định khi seek lùi');
  }finally{if(browser)await browser.close();await new Promise(resolve=>server.close(resolve));}
  return {issues:[...new Set(issues)],samples,fonts};
}

async function main(){
  if(!fs.existsSync(path.join(req.engine,'engine/lib.mjs')))throw new Error('Chưa cài engine: video.py setup');
  const {lintScene,runHF}=await moduleAt('engine/lib.mjs');
  const lint=lintScene(scene);if(lint.errors.length)throw new Error(lint.errors.join('; '));
  const p=load('prepared.json');
  if(lint.meta.width!==1080||lint.meta.height!==1920||lint.meta.fps!==30||Math.abs(lint.meta.duration-p.duration)>.01)throw new Error('Thông số scene khác brief');
  if(req.action==='preview'){
    const {preview}=await moduleAt('engine/preview.mjs');return await preview(scene,path.join(v,'preview.jpg'));
  }
  if(req.action==='render'){
    const {render}=await moduleAt('engine/render.mjs');
    const {preview}=await moduleAt('engine/preview.mjs');
    const pv=await preview(scene,path.join(v,'preview.jpg'));if(!pv.ok)throw new Error('Preview FAIL');
    const silent=path.join(v,'silent.mp4');
    const pictureFiles=[];
    function scan(dir){for(const d of fs.readdirSync(dir,{withFileTypes:true})){if(['lib','.hyperframes'].includes(d.name))continue;const f=path.join(dir,d.name);if(d.isDirectory())scan(f);else if(!/audio\.json$|voice-\d+\.mp3$/.test(f))pictureFiles.push(f);}}
    scan(scene);const h=crypto.createHash('sha256');for(const f of pictureFiles.sort())h.update(fs.readFileSync(f));
    const hash=h.digest('hex'), cache=path.join(v,'silent-cache.json');
    if(!fs.existsSync(silent)||!fs.existsSync(cache)||JSON.parse(fs.readFileSync(cache)).hash!==hash){
      // Explicit silent input avoids LumReels' success-with-silent-audio fallback.
      const r=await render(scene,silent,{audioPrefs:{music:'none',voice:'none',sfx:false},quality:'delivery'});
      if(!r.ok)throw new Error(JSON.stringify(r));fs.writeFileSync(cache,JSON.stringify({hash}));
    }
    const audio=await mixAudio(silent);return {ok:true,file:path.join(v,'out.mp4'),probe:await fullProbe(path.join(v,'out.mp4')),audio};
  }
  if(req.action==='inspect'){
    const sceneResult=await inspectScene();const issues=sceneResult.issues;
    const rawLint=await runHF(['lint',scene,'--json'],{cwd:scene});
    const jsonStart=rawLint.out.indexOf('{');
    const upstreamLint=JSON.parse(rawLint.out.slice(jsonStart));
    const advisories=[];
    for(const finding of upstreamLint.findings||[]){
      const ownTimeline=/__timelines/.test(fs.readFileSync(path.join(scene,'index.html'),'utf8'));
      if(finding.code==='gsap_timeline_registered_before_async_build'&&!ownTimeline){
        // 0.9.102 scans external scene.js: Array.from() after document.fonts.ready
        // matches its .from() heuristic. The actual GSAP tween is built synchronously.
        advisories.push({code:finding.code,note:'Known false positive in pinned LumReels runtime; tween is built synchronously before registration, seek parity checked.'});
      }else if(finding.severity==='error')issues.push('HyperFrames lint: '+finding.code+' '+finding.message);
    }
    const info=await fullProbe(path.join(v,'out.mp4')),video=info?.streams?.find(x=>x.codec_type==='video'),audio=info?.streams?.find(x=>x.codec_type==='audio');
    if(video?.codec_name!=='h264'||video.width!==1080||video.height!==1920||video.r_frame_rate!=='30/1')issues.push('Sai codec/khổ/fps');
    if(Math.abs(Number(info?.format?.duration)-p.duration)>.1)issues.push('Sai thời lượng >0.1s');
    if(!audio)issues.push('Thiếu audio stream');
    const {measureLoudness}=await moduleAt('engine/audio/mix.mjs');
    const loudness=audio?await measureLoudness(path.join(v,'out.mp4')):null;
    if(loudness&&(!Number.isFinite(loudness.lufs)||Math.abs(loudness.lufs+14)>1.5||loudness.truePeak> -1))issues.push('Âm lượng ngoài -14 LUFS ±1.5 / peak -1dBTP');
    return {ok:true,issues:[...new Set(issues)],probe:info,loudness,samples:sceneResult.samples,fonts:sceneResult.fonts,upstreamLint,advisories};
  }
  throw new Error('Action không hỗ trợ: '+req.action);
}
try{
  const result=await main();const dest=path.join(v,req.action+'.json');fs.writeFileSync(dest+'.tmp',JSON.stringify(result,null,2));fs.renameSync(dest+'.tmp',dest);
  if(!result.ok)process.exitCode=1;
}catch(e){console.error(e.stack);process.exitCode=1;}
