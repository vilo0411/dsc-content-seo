// Brand v1.0 dark variant: mint line icons, dark mini UI, CTA
if (typeof window.$ !== "function") window.$ = id => document.getElementById(id);
const LI = {
  learn: `<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="#8CFFCC" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="5" width="18" height="12" rx="2"/><path d="M10 9l4 2-4 2z"/><path d="M8 21h8"/></svg>`,
  practice: `<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="#8CFFCC" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="6" y="2" width="12" height="20" rx="2.5"/><path d="M9 14l2-2 2 1.5 2-3"/></svg>`,
  talk: `<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="#8CFFCC" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 5h12a2 2 0 012 2v6a2 2 0 01-2 2H9l-4 3v-3H4a2 2 0 01-2-2V7a2 2 0 012-2z"/><path d="M20 9h1a1 1 0 011 1v6a1 1 0 01-1 1h-1v3l-3-3h-4"/></svg>`,
  arrow: (c = '#8CFFCC') => `<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="${c}" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12h13M13 6l6 6-6 6"/></svg>`,
  check: `<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="#272D2B" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>`,
};
function darkPractice() {
  return `<div style="position:absolute;inset:0;background:linear-gradient(160deg,#1D4130,#272D2B);padding:12px 14px;display:flex;flex-direction:column;justify-content:space-between">
    <div style="display:flex;justify-content:space-between;align-items:center"><span class="chip">TIỀN MÔ PHỎNG</span><span style="font-size:12px;color:#A3B0AA;font-weight:600">Giao diện minh họa</span></div>
    <svg width="100%" height="34" viewBox="0 0 200 34" preserveAspectRatio="none"><polyline points="0,26 25,21 50,24 75,13 100,18 125,9 150,14 175,6 200,10" fill="none" stroke="#2AD03D" stroke-width="2.5" vector-effect="non-scaling-stroke"/></svg>
    <div style="text-align:center;font-weight:800;font-size:14px;color:#272D2B;background:linear-gradient(90deg,#61CC6C,#14A46E);border-radius:999px;padding:6px 0">Đặt lệnh thử</div></div>`;
}
function cta(text, x, y, w, h, fs) {
  return `<div class="cta" style="left:${x}px;top:${y}px;width:${w}px;height:${h}px;font-size:${fs}px"><span>${text}</span><span class="ar">${LI.arrow()}</span></div>`;
}

/* ---------- karaoke captions (sound version) ---------- */
// Caption band sits above the platform UI and below all content (bottom edge at CAP_BOTTOM).
const CAP_BOTTOM = 1560;
function captionsInit() {
  const d = document.createElement('div');
  d.id = 'cap';
  d.style.cssText = 'position:absolute;left:70px;width:940px;display:flex;justify-content:center;pointer-events:none;';
  d.innerHTML = '<div id="capbox" style="max-width:940px;text-align:center;font-weight:800;font-size:40px;line-height:1.28;color:#fff;padding:14px 26px;border-radius:22px;background:rgba(39,45,43,.78);border:1px solid rgba(140,255,204,.25);backdrop-filter:blur(10px)"></div>';
  document.querySelector('.page').appendChild(d);
}
function captionsAt(t) {
  const VO = window.VO; if (!VO) return;
  const el = document.getElementById('cap'), box = document.getElementById('capbox');
  const ln = VO.lines.find(l => t >= l.start - .05 && t < l.start + l.dur + .3);
  if (!ln) { el.style.opacity = 0; return; }
  const fullWords = ln.text.split(/\s+/);
  const words = (ln.captionText ?? ln.text).split(/\s+/);
  const skipped = ln.captionText !== undefined ? fullWords.length - words.length : 0;
  // word timing proportional to characters (Chirp voices return no word marks)
  const tot = fullWords.reduce((s, w) => s + w.length + 1, 0);
  let acc = fullWords.slice(0, skipped).reduce((s,w) => s + w.length + 1, 0); const p = (t - ln.start) / ln.dur;
  box.innerHTML = words.map(w => {
    const a = acc / tot; acc += w.length + 1;
    const on = p >= a, cur = on && p < acc / tot;
    return `<span style="color:${on ? '#2AD03D' : '#fff'};${cur ? 'text-shadow:0 0 18px rgba(42,208,61,.55)' : ''}">${w}</span>`;
  }).join(' ');
  const fi = Math.min(1, (t - ln.start + .05) / .15), fo = Math.min(1, (ln.start + ln.dur + .3 - t) / .15);
  el.style.opacity = Math.max(0, Math.min(fi, fo));
  el.style.top = (CAP_BOTTOM - el.offsetHeight) + 'px';
}
