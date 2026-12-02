// DSC creative demo — shared drawing + timeline helpers (deterministic: render(t) only, no CSS animation)
const GUN = '#272D2B', PINE = '#1D4130', LIME = '#2AD03D', EMER = '#1BBE72', MINT = '#8CFFCC';
// Illustration-only tones (skin) — not brand accents; documented in handoff.
const SKIN = '#F1C7A1', SKIN_SH = '#E2AF86';

/* ---------- timeline ---------- */
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const EASE = {
  lin: t => t,
  out: t => 1 - Math.pow(1 - t, 3),
  inOut: t => (t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2),
  back: t => { const c1 = 1.9, c3 = c1 + 1; return 1 + c3 * Math.pow(t - 1, 3) + c1 * Math.pow(t - 1, 2); },
};
function P(t, t0, t1, e = 'out') { return EASE[e](clamp((t - t0) / (t1 - t0))); }
const L = (a, b, p) => a + (b - a) * p;
const $ = id => document.getElementById(id);
// set transform/opacity on element by id
function S(id, { o = 1, x = 0, y = 0, s = 1, r = 0, sx = null, sy = null } = {}) {
  const el = typeof id === 'string' ? $(id) : id;
  if (!el) return;
  el.style.opacity = o;
  const scx = sx == null ? s : sx, scy = sy == null ? s : sy;
  el.style.transform = `translate(${x}px, ${y}px) rotate(${r}deg) scale(${scx}, ${scy})`;
  el.style.visibility = o <= 0.001 ? 'hidden' : 'visible';
}
// pop in at tIn (dur), optional out at tOut
function pop(t, tIn, dur = .45, tOut = 1e9, outDur = .35) {
  const a = P(t, tIn, tIn + dur, 'back'), b = P(t, tOut, tOut + outDur, 'inOut');
  return { o: clamp(P(t, tIn, tIn + dur * .6) - b), s: L(.6, 1, a) * L(1, .9, b) };
}
function typeText(full, t, t0, cps = 16) {
  const n = Math.max(0, Math.floor((t - t0) * cps));
  return full.slice(0, Math.min(full.length, n));
}

/* ---------- character (original flat illustration, young Vietnamese person) ---------- */
// pose: 'think' (hand on chin) | 'phone' (holds phone) | 'point' (open hand presenting)
// mood: 'confused' | 'neutral' | 'smile' | 'hesitant'
function character({ pose = 'think', mood = 'neutral', shirt = MINT, id = 'ch', hair = 'short', desk = true } = {}) {
  const st = `stroke="${GUN}" stroke-width="5" stroke-linejoin="round" stroke-linecap="round"`;
  const brows = {
    confused: `<path d="M158 140 Q172 128 186 136" ${st} fill="none"/><path d="M214 142 Q228 140 242 146" ${st} fill="none"/>`,
    neutral: `<path d="M158 140 Q172 134 186 140" ${st} fill="none"/><path d="M214 140 Q228 134 242 140" ${st} fill="none"/>`,
    smile: `<path d="M158 138 Q172 130 186 138" ${st} fill="none"/><path d="M214 138 Q228 130 242 138" ${st} fill="none"/>`,
    hesitant: `<path d="M158 144 Q172 136 186 140" ${st} fill="none"/><path d="M214 140 Q228 136 242 144" ${st} fill="none"/>`,
  }[mood];
  const mouth = {
    confused: `<path d="M184 214 q8 -7 16 0 q8 7 16 0" ${st} fill="none"/>`,
    neutral: `<path d="M188 212 L212 212" ${st} fill="none"/>`,
    smile: `<path d="M180 206 Q200 228 220 206" ${st} fill="#fff"/>`,
    hesitant: `<path d="M186 214 Q200 208 214 214" ${st} fill="none"/>`,
  }[mood];
  const look = pose === 'phone' ? 6 : 0;
  const hairPath = hair === 'long'
    ? `<path d="M124 168 C112 84 166 62 204 62 C252 62 292 92 278 176 C284 226 280 262 268 280 L248 268 C262 220 262 170 258 140 C236 128 214 110 200 98 C184 118 160 132 140 138 C138 170 140 220 152 268 L132 280 C118 250 116 206 124 168 Z" fill="${GUN}"/>`
    : `<path d="M126 158 C116 86 166 58 206 60 C256 62 290 96 276 158 C266 128 244 112 214 106 C198 122 166 136 130 160 Z" fill="${GUN}"/>`;
  let arms = '', front = '';
  const sleeve = (d) => `<path d="${d}" fill="none" stroke="${GUN}" stroke-width="50" stroke-linecap="round" stroke-linejoin="round"/>
                         <path d="${d}" fill="none" stroke="${shirt}" stroke-width="40" stroke-linecap="round" stroke-linejoin="round"/>`;
  const hand = (x, y, r = 21) => `<circle cx="${x}" cy="${y}" r="${r}" fill="${SKIN}" ${st}/>`;
  if (pose === 'think') {
    arms = sleeve('M286 330 L304 404 L236 412');
    front = sleeve('M118 330 L136 404 L172 262') + hand(176, 246) + hand(232, 414, 19);
  } else if (pose === 'phone') {
    arms = '';
    front = sleeve('M118 330 L150 400 L176 372') + sleeve('M282 330 L250 400 L224 372')
      + `<rect x="160" y="300" width="80" height="112" rx="14" fill="${GUN}"/><rect x="170" y="310" width="60" height="8" rx="4" fill="${PINE}"/>`
      + hand(174, 372, 19) + hand(226, 372, 19);
  } else if (pose === 'point') {
    arms = sleeve('M118 330 L130 404 L170 412');
    front = sleeve('M282 330 L330 300 L366 262') + hand(372, 254, 22) + hand(176, 414, 19);
  }
  return `<svg id="${id}" viewBox="0 0 400 470" xmlns="http://www.w3.org/2000/svg" style="overflow:visible">
    ${pose === 'point' ? '' : ''}
    ${arms}
    <path d="M92 434 C92 340 128 286 200 286 C272 286 308 340 308 434 Z" fill="${shirt}" ${st}/>
    <path d="M168 290 L200 324 L232 290" fill="none" ${st}/>
    <rect x="182" y="236" width="36" height="56" rx="12" fill="${SKIN}" ${st}/>
    <g id="${id}-head" style="transform-box: view-box; transform-origin: 200px 250px">
      <ellipse cx="128" cy="168" rx="14" ry="20" fill="${SKIN}" ${st}/>
      <ellipse cx="272" cy="168" rx="14" ry="20" fill="${SKIN}" ${st}/>
      <ellipse cx="200" cy="164" rx="72" ry="82" fill="${SKIN}" ${st}/>
      ${hairPath}
      ${brows}
      <g id="${id}-eyes" style="transform-box: view-box; transform-origin: 200px ${172 + look}px">
        <ellipse cx="172" cy="${172 + look}" rx="7.5" ry="9.5" fill="${GUN}"/>
        <ellipse cx="228" cy="${172 + look}" rx="7.5" ry="9.5" fill="${GUN}"/>
      </g>
      <path d="M198 184 Q194 196 204 196" fill="none" stroke="${SKIN_SH}" stroke-width="4" stroke-linecap="round"/>
      ${mouth}
    </g>
    ${desk ? `<rect x="8" y="418" width="384" height="22" rx="8" fill="${PINE}" ${st}/>` : ''}
    ${front}
  </svg>`;
}
function blink(id, t, period = 3.1, offset = 0.7) {
  const ph = ((t + offset) % period);
  const k = ph < .14 ? Math.abs(ph - .07) / .07 : 1;
  const el = $(id + '-eyes'); if (el) el.style.transform = `scaleY(${Math.max(.1, k)})`;
}

/* ---------- icons & mini UIs ---------- */
const ICON = {
  arrow: (c = MINT, w = 26) => `<svg width="${w}" height="${w}" viewBox="0 0 24 24"><path d="M5 12h13M13 6l6 6-6 6" fill="none" stroke="${c}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/></svg>`,
  check: (c = GUN, w = 22) => `<svg width="${w}" height="${w}" viewBox="0 0 24 24"><path d="M5 12.5l4.5 4.5L19 7.5" fill="none" stroke="${c}" stroke-width="3.4" stroke-linecap="round" stroke-linejoin="round"/></svg>`,
  chat: (fill = MINT, w = 40) => `<svg width="${w}" height="${w}" viewBox="0 0 40 40"><path d="M6 8h28a3 3 0 013 3v15a3 3 0 01-3 3H17l-7 6v-6H6a3 3 0 01-3-3V11a3 3 0 013-3z" fill="${fill}" stroke="${GUN}" stroke-width="3" stroke-linejoin="round"/><circle cx="13" cy="18.5" r="2.2" fill="${GUN}"/><circle cx="20" cy="18.5" r="2.2" fill="${GUN}"/><circle cx="27" cy="18.5" r="2.2" fill="${GUN}"/></svg>`,
  forum: (fill = '#fff', w = 40) => `<svg width="${w}" height="${w}" viewBox="0 0 40 40"><rect x="3" y="5" width="34" height="30" rx="5" fill="${fill}" stroke="${GUN}" stroke-width="3"/><path d="M3 13h34" stroke="${GUN}" stroke-width="3"/><path d="M9 20h16M9 26h22" stroke="${GUN}" stroke-width="3" stroke-linecap="round"/></svg>`,
  play: (w = 40) => `<svg width="${w}" height="${w}" viewBox="0 0 40 40"><circle cx="20" cy="20" r="17" fill="${LIME}" stroke="${GUN}" stroke-width="3"/><path d="M16 12.5l11 7.5-11 7.5z" fill="${GUN}"/></svg>`,
};

// "Học" mini UI: livestream screen
function uiLearn(w = 280, h = 150) {
  return `<div class="ui" style="width:${w}px;height:${h}px">
    <div style="position:absolute;left:12px;top:10px" class="chip dark" ><span style="width:10px;height:10px;border-radius:50%;background:${LIME};display:inline-block"></span><span style="font-size:14px">LIVESTREAM</span></div>
    <div style="position:absolute;left:50%;top:54%;transform:translate(-50%,-50%)">${ICON.play(Math.round(h * .38))}</div>
    <div style="position:absolute;left:12px;right:12px;bottom:12px;height:8px;border-radius:4px;background:${'#DCE5E0'}"><div style="width:42%;height:100%;border-radius:4px;background:${EMER}"></div></div>
  </div>`;
}
// "Tập" mini UI: simulated order panel
function uiPractice(w = 280, h = 150) {
  return `<div class="ui" style="width:${w}px;height:${h}px;background:#fff;display:flex;flex-direction:column;justify-content:space-between;padding:10px 12px">
    <div style="display:flex;justify-content:space-between;align-items:center"><span class="sim">TIỀN MÔ PHỎNG</span><span style="font-weight:700;font-size:14px;color:#666F6C">Demo</span></div>
    <svg width="${w - 30}" height="${Math.max(18, h - 104)}" viewBox="0 0 200 40" preserveAspectRatio="none" style="display:block">
      <polyline points="0,30 25,24 50,27 75,16 100,21 125,12 150,18 175,9 200,14" fill="none" stroke="${EMER}" stroke-width="3.5" stroke-linejoin="round" vector-effect="non-scaling-stroke"/></svg>
    <div style="text-align:center;font-weight:800;font-size:16px;border:3px solid ${GUN};border-radius:10px;padding:4px 0;background:${LIME}">Đặt lệnh thử</div>
  </div>`;
}
// "Trao đổi" mini UI: channel chips + neutral topic thread (no fabricated messages)
function uiTalk(w = 280, h = 150) {
  const row = (c, wd) => `<div style="display:flex;gap:8px;align-items:center"><div style="width:16px;height:16px;border-radius:50%;background:${c};border:2px solid ${GUN};flex:none"></div><div style="height:8px;border-radius:4px;background:#DCE5E0;width:${wd}%"></div></div>`;
  return `<div class="ui" style="width:${w}px;height:${h}px;background:#fff;display:flex;flex-direction:column;justify-content:space-between;padding:10px 12px">
    <div style="display:flex;gap:8px"><span class="chip mint" style="font-size:14px;padding:3px 10px">DSC Forum</span><span class="chip" style="font-size:14px;padding:3px 10px">Zalo</span></div>
    <div style="font-weight:800;font-size:15px;color:${PINE}"># Trao đổi về thị trường</div>
    ${row(MINT, 72)}${h > 125 ? row('#B9C3BF', 50) : ''}
  </div>`;
}

function benefitCard(id, n, tag, title, desc, ui, { x, y, w }) {
  return `<div class="card" id="${id}" style="left:${x}px;top:${y}px;width:${w}px">
    <div class="top"><span class="num">${n}</span><span class="tag">${tag}</span></div>
    <div class="body">${ui}<div class="ttl">${title}</div><div class="dsc">${desc}</div></div></div>`;
}

function ctaBtn(id, text, { x, y, w, h, fs }) {
  return `<div class="cta" id="${id}" style="left:${x}px;top:${y}px;width:${w}px;height:${h}px;font-size:${fs}px">
    <span>${text}</span><span class="arrow">${ICON.arrow(MINT, Math.round(h * .32))}</span></div>`;
}

/* ---------- keyframes ---------- */
// frames: [[time, {x, y, s, o, r}], ...] → interpolated props (eased per segment)
function kf(t, frames, e = 'inOut') {
  if (t <= frames[0][0]) return { ...frames[0][1] };
  for (let i = 0; i < frames.length - 1; i++) {
    const [t0, a] = frames[i], [t1, b] = frames[i + 1];
    if (t <= t1) {
      const p = EASE[(b._e) || e](clamp((t - t0) / Math.max(1e-6, t1 - t0)));
      const o = {};
      for (const k of new Set([...Object.keys(a), ...Object.keys(b)])) {
        if (k === '_e') continue;
        const va = a[k] ?? b[k], vb = b[k] ?? a[k];
        o[k] = L(va, vb, p);
      }
      return o;
    }
  }
  return { ...frames[frames.length - 1][1] };
}
// place element (absolute at left/top 0) so its scaled box's top-left lands on (x, y)
function place(id, p) {
  const el = $(id); if (!el) return;
  const w = el.offsetWidth, h = el.offsetHeight, s = p.s ?? 1;
  S(el, { o: p.o ?? 1, x: (p.x ?? 0) - w * (1 - s) / 2, y: (p.y ?? 0) - h * (1 - s) / 2, s, r: p.r ?? 0, sx: p.sx != null ? p.sx * s : null, sy: p.sx != null ? s : null });
}

/* ---------- A04 components ---------- */
function notepad(id, { w, fs = 30, newText = 'Bắt đầu từ bước đầu tiên' }) {
  const line = (k) => `<div class="pl" id="${id}-l${k}" style="font-size:${fs}px"><span>Để mai tìm hiểu…</span><div class="strike" id="${id}-x${k}"></div></div>`;
  return `<div class="pad" id="${id}" style="width:${w}px">
    <div class="ph"><span>Ghi chú</span><span><i></i><i></i><i></i></span></div>
    ${line(1)}${line(2)}${line(3)}
    <div class="pl new" id="${id}-n" style="font-size:${fs}px">${ICON.check(GUN, fs)}<span>${newText}</span></div></div>`;
}
function routePanel(id, { w, scale = 1 }) {
  const arrow = `<div class="sarrow">${ICON.arrow(GUN, 30)}</div>`;
  return `<div class="route" id="${id}" style="width:${w}px;zoom:${scale}">
    <div class="rh"><span>Lộ trình làm quen</span><span>Giao diện minh họa</span></div>
    <div class="steps">
      <div class="step on" id="${id}-s1"><div class="sn">BƯỚC 1</div><div class="st">Đăng ký</div><div class="sd">Điền thông tin, nhận OTP</div></div>${arrow}
      <div class="step" id="${id}-s2"><div class="sn">TIẾP THEO</div><div class="st">Xác thực</div><div class="sd">Theo điều kiện, trước khi giao dịch</div></div>${arrow}
      <div class="step" id="${id}-s3"><div class="sn">LÀM QUEN</div><div class="st">Học · Tập · Trao đổi</div><div class="sd">Khóa tân thủ, Demo, DSC Forum + Zalo</div></div>
    </div></div>`;
}
