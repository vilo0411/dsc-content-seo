"""Editable scene starters; all visual tokens come from the project brand snapshot."""
import json


def starter(script, prepared, brand, style):
    palette = brand["colors"]
    # Prefer explicit brand roles; otherwise preserve the project's palette order.
    base = [v for v in palette.values() if isinstance(v, str) and v.startswith("#")]
    if len(base) < 3:
        raise ValueError("Brand kit cần ít nhất ba màu")
    bg = palette.get("gunmetal", base[0])
    ink = palette.get("white", base[-1])
    accent = palette.get("lime", base[1])
    secondary = palette.get("pine_teal", bg)
    data = json.dumps(dict(script=script, prepared=prepared, style=style), ensure_ascii=False).replace("<", "\\u003c")
    return """<!doctype html><html lang="vi"><head><meta charset="utf-8">
<link rel="stylesheet" href="./assets/brand.css">
<style>
*{box-sizing:border-box}html,body{margin:0;width:1080px;height:1920px;overflow:hidden}
body{background:BG;color:INK;font-family:'FAMILY',sans-serif}
#root{position:relative;width:1080px;height:1920px;overflow:hidden}
.orb{position:absolute;width:1000px;height:1000px;border-radius:50%;background:radial-gradient(circle,ACCENT,SECONDARY 64%);opacity:.18;left:220px;top:80px}
#logo{position:absolute;left:80px;top:200px;width:260px;height:90px;object-fit:contain;object-position:left center}
.scene{position:absolute;left:80px;right:180px;top:380px;bottom:620px;display:flex;flex-direction:column;justify-content:center;gap:44px}
h1{font-size:78px;line-height:1.35;letter-spacing:-2px;margin:0;font-weight:800;white-space:pre-line}
.body{font-size:40px;line-height:1.4;margin:0;white-space:pre-line}
.index{font-size:46px;font-weight:700;color:ACCENT}
.product h1{font-size:84px}.list{border-left:6px solid ACCENT;padding-left:40px}.list h1{font-size:70px}
#caption{position:absolute;left:80px;right:180px;bottom:330px;font-size:36px;line-height:1.4;margin:0}
#cta{color:ACCENT;font-size:34px;line-height:1.4;margin:0;overflow-wrap:anywhere}
#progress{position:absolute;left:80px;bottom:300px;height:5px;width:820px;background:ACCENT;transform-origin:left}
</style></head><body><div id="root" data-composition-id="main" data-duration="DURATION" data-width="1080" data-height="1920" data-fps="30">
<div class="orb"></div><img id="logo" data-video-logo src="./assets/dark_bg.png" alt="">
<div id="scenes"></div><p id="caption" data-video-text data-video-caption></p><div id="progress"></div></div>
<script src="./lib/vendor/gsap.min.js"></script><script src="./lib/runtime/scene.js"></script>
<script>
const DATA=SCENEDATA, D=DATA.prepared.duration, nodes=[];let time=0;
for(let i=0;i<DATA.script.scenes.length;i++){
 const s=DATA.script.scenes[i], box=document.createElement('section');box.className='scene '+DATA.style;
 const index=document.createElement('div');index.className='index';index.textContent=String(i+1).padStart(2,'0');box.append(index);
 const h=document.createElement('h1');h.dataset.videoText='heading';h.textContent=s.heading;box.append(h);
 const text=document.createElement('p');text.className='body';text.dataset.videoText='body';text.textContent=s.text;box.append(text);
 if(i===DATA.script.scenes.length-1){const c=document.createElement('p');c.id='cta';c.dataset.videoText='cta';c.textContent=DATA.script.cta_url;box.append(c)}
 document.getElementById('scenes').append(box);nodes.push({box,from:time,to:time+s.duration});time+=s.duration;
}
VideoScene.define({duration:D,fps:30,width:1080,height:1920,render(t){
 document.querySelector('.orb').style.transform=`translate(${Math.sin(t*.2)*60}px,${Math.cos(t*.15)*80}px) rotate(${t*2}deg)`;
 for(const n of nodes){const active=t>=n.from&&t<n.to;n.box.style.display=active?'flex':'none';
  const p=Math.max(0,Math.min(1,(t-n.from)/.45));n.box.style.opacity=String(p);n.box.style.transform=`translateY(${(1-p)*35}px)`;}
 const line=DATA.prepared.segments.find(s=>t>=s.t&&t<=s.end);const cap=document.getElementById('caption');cap.textContent=line?line.text:'';
 document.getElementById('progress').style.transform=`scaleX(${Math.max(0,Math.min(1,t/D))})`;
}});
</script></body></html>""".replace("DURATION", str(prepared["duration"])).replace(
        "FAMILY", brand["fonts"]["family"]).replace("SECONDARY", secondary).replace("ACCENT", accent).replace(
        "INK", ink).replace("BG", bg).replace("dark_bg.png", "dark_bg" + __import__("pathlib").Path(brand["logo"]["dark_bg"]).suffix).replace("SCENEDATA", data)
