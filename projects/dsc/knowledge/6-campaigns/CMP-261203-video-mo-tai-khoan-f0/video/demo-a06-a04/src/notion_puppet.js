// Notionists puppet (rig from notion_rig.py → window.RIG). Deterministic: everything is set from renderAt(t).
// Layers: head-under (face/neck) · body · head-over (hair, nose, glasses, eyes, lips, brows) · drawn arms.
// Head rotates around the neck; body squashes from the bottom; arms bend shoulder->elbow->wrist; eyes blink; lips/brows/eyes swap.
const PZ_INK = '#272D2B';
// colour theme (brand palette + one illustration skin tone from lib.js)
const PZ_COLOR = {
  mai: { skin: '#F1C7A1', dark: '#1BBE72', light: '#FFFFFF' },
  nam: { skin: '#E9B98F', dark: '#1D4130', light: '#8CFFCC' },
  lan: { skin: '#F3CDAA', dark: '#272D2B', light: '#8CFFCC' },
};
function pzRecolor(svg, key, part, color) {
  if (!color) return svg.replaceAll('#000', PZ_INK);
  const c = PZ_COLOR[key];
  let s = svg.replaceAll('mix-blend-mode:difference', '');
  if (part === 'skin') s = s.replaceAll('fill="#fff"', `fill="${c.skin}"`);
  if (part === 'body') return s.replaceAll('#000', '@D').replaceAll('#fff', c.light).replaceAll('@D', c.dark);
  return s.replaceAll('#000', PZ_INK);
}
function puppet(id, key, { color = false } = {}) {
  const R = RIG[key];
  const sw = (name, dict, skin) => Object.entries(dict).map(([v, svg]) =>
    `<g data-v="${v}" class="${id}-${name}" style="display:none">${pzRecolor(svg, key, skin ? 'skin' : 'x', color)}</g>`).join('');
  return `<svg id="${id}" class="pz" viewBox="0 0 1744 1744" style="overflow:visible">
    <g id="${id}-all" style="transform-box:view-box;transform-origin:872px 1744px">
      <g id="${id}-hu" style="transform-box:view-box;transform-origin:880px 1150px">${pzRecolor(R.base, key, 'skin', color)}</g>
      <g id="${id}-body">${pzRecolor(R.body, key, 'body', color)}</g>
      <g id="${id}-ho" style="transform-box:view-box;transform-origin:880px 1150px">
        ${pzRecolor(R.hair, key, 'x', color)}${pzRecolor(R.nose, key, 'x', color)}
        <g id="${id}-eyesW" style="transform-box:view-box;transform-origin:760px 760px">${sw('eyes', R.eyes, true)}</g>
        ${pzRecolor(R.glasses, key, 'x', color)}
        <g id="${id}-lipsW">${sw('lips', R.lips, true)}</g>${sw('brows', R.brows)}
      </g>
      <g id="${id}-armL">${pzArmSVG(id + '-aL', key, color)}</g><g id="${id}-armR">${pzArmSVG(id + '-aR', key, color)}</g>
    </g></svg>`;
}
// ---- drawn arms (user 03/12: Notionists gesture layers looked like a pasted-on arm) ----
// Sleeve = one stroked polyline shoulder -> elbow -> wrist in the shirt colour with the same ink outline as the body,
// so it grows out of the shoulder; hand = small ink doodle at the wrist, oriented along the forearm.
const PZ_SH = { mai: { R: [1235, 1215], L: [505, 1215], w: 150 }, nam: { R: [1400, 1300], L: [330, 1300], w: 160 }, lan: { R: [1300, 1225], L: [330, 1235], w: 160 } };
const PZ_SLEEVE = { mai: ['#272D2B', true], nam: ['#272D2B', true], lan: ['#FFFFFF', false] };   // [fill, dark?] in B/W
const HAND_INK = 'stroke="#272D2B" stroke-width="14" stroke-linejoin="round" stroke-linecap="round"';
function pzHands(skin) {
  const f = `fill="${skin}" ${HAND_INK}`;
  const finger = (x1, y1, x2, y2, w = 34) => `<path d="M${x1} ${y1}L${x2} ${y2}" stroke="#272D2B" stroke-width="${w + 14}" stroke-linecap="round"/><path d="M${x1} ${y1}L${x2} ${y2}" stroke="${skin}" stroke-width="${w}" stroke-linecap="round"/>`;
  const palm = `<rect x="-6" y="-62" width="128" height="124" rx="50" ${f}/>`;
  return {
    open: finger(95, -44, 190, -64) + finger(105, -14, 212, -20) + finger(105, 16, 208, 26) + finger(92, 44, 180, 62, 30) + finger(40, -50, 88, -128) + palm,
    point: finger(95, -36, 240, -44) + finger(40, -50, 84, -112) + palm + `<path d="M104 -2q16 4 16 22M100 30q14 4 14 18" fill="none" ${HAND_INK}/>`,
    fist: palm + `<path d="M104 -40q18 6 18 26M106 -6q18 6 18 26M104 28q16 6 16 22" fill="none" ${HAND_INK}/>`,
    thumb: finger(50, -56, 64, -150, 38) + palm + `<path d="M104 -24q18 6 18 26M104 12q16 6 16 24" fill="none" ${HAND_INK}/>`,
    phone: `<g transform="rotate(90 60 0)"><rect x="-10" y="-190" width="140" height="250" rx="26" fill="#272D2B"/><rect x="6" y="-170" width="108" height="200" rx="14" fill="#8CFFCC"/></g>` + palm
      + finger(100, -40, 130, -40, 30) + finger(100, 0, 132, 0, 30),
  };
}
function pzArmSVG(aid, key, color) {
  const c = color ? PZ_COLOR[key] : null, w = PZ_SH[key].w;
  const [fill, dark] = color ? [key === 'lan' ? c.light : c.dark, false] : PZ_SLEEVE[key];
  const skin = color ? c.skin : '#FFFFFF';
  const H = pzHands(skin);
  return `<g id="${aid}" style="display:none">
    <path class="sl" stroke="#272D2B" stroke-width="${w + 28}" fill="none" stroke-linecap="round" stroke-linejoin="round"/>
    ${dark ? `<path class="sl" stroke="#FFFFFF" stroke-width="${w + 4}" fill="none" stroke-linecap="round" stroke-linejoin="round"/>
    <path class="sl" stroke="${fill}" stroke-width="${w - 16}" fill="none" stroke-linecap="round" stroke-linejoin="round"/>`
    : `<path class="sl" stroke="${fill}" stroke-width="${w}" fill="none" stroke-linecap="round" stroke-linejoin="round"/>`}
    <g class="hd">${Object.entries(H).map(([k, v]) => `<g data-h="${k}" style="display:none">${v}</g>`).join('')}</g></g>`;
}
// arm presets: elbow + wrist offsets from the RIGHT shoulder (viewBox units; mirrored for the left arm), hand shape, extra hand turn
const ARM = {
  phone: { e: [80, 450], w: [-40, 150], h: 'phone', hr: 20 },
  point: { e: [230, -220], w: [270, -560], h: 'point', hr: 0 },
  wave: { e: [240, -190], w: [320, -500], h: 'open', hr: 0 },
  thumb: { e: [40, 460], w: [-110, 100], h: 'thumb', hr: 90 },
  cheek: { e: [160, 430], w: [-20, -10], h: 'open', hr: -15 },
  chin: { e: [60, 470], w: [-250, 0], h: 'fist', hr: -40 },
  present: { e: [260, 120], w: [520, -60], h: 'open', hr: -10 },
  tap: { e: [120, 420], w: [-60, 0], h: 'point', hr: -30 },
  reach: { e: [300, -40], w: [560, -420], h: 'point', hr: 0 },
  reach2: { e: [320, 120], w: [560, -40], h: 'point', hr: -35 },
};
function setArm(id, side, key, a, wig = [0, 0], hrot = 0) {
  const g = $(`${id}-a${side}`);
  if (!a) { g.style.display = 'none'; return; }
  g.style.display = '';
  const [sx, sy] = PZ_SH[key][side], m = side === 'R' ? 1 : -1;
  const E = [sx + m * a.e[0], sy + a.e[1]], W = [sx + m * (a.w[0] + wig[0]), sy + a.w[1] + wig[1]];
  const d = `M${sx} ${sy}L${E[0]} ${E[1]}L${W[0]} ${W[1]}`;
  g.querySelectorAll('.sl').forEach(p => p.setAttribute('d', d));
  const ang = Math.atan2(W[1] - E[1], W[0] - E[0]) * 180 / Math.PI;
  const hd = g.querySelector('.hd');
  hd.setAttribute('transform', `translate(${W[0]} ${W[1]}) rotate(${ang + m * ((a.hr ?? 0) + hrot)}) scale(1.6 ${m < 0 ? -1.6 : 1.6})`);
  hd.querySelectorAll('[data-h]').forEach(e => { e.style.display = e.dataset.h === a.h ? '' : 'none'; });
}
// blend two presets (same hand shape taken from the target once past halfway)
function armMix(a, b, p) {
  if (!a || !b) return p < .5 ? a : b;
  const l = (u, v) => [u[0] + (v[0] - u[0]) * p, u[1] + (v[1] - u[1]) * p];
  return { e: l(a.e, b.e), w: l(a.w, b.w), h: p < .5 ? a.h : b.h, hr: (a.hr ?? 0) + ((b.hr ?? 0) - (a.hr ?? 0)) * p };
}
// state: { key, R/L: arm preset objects (or null), wR/wL: wrist wiggle [dx,dy], hR/hL: extra hand turn, lips, brows, eyes, rot (deg), nod (px), sq (squash 0..), arm (deg), blink (0..1 closed), look (px) }
function pose(id, st) {
  const pick = (name, v) => document.querySelectorAll(`.${id}-${name}`).forEach(e => { e.style.display = e.dataset.v === v ? '' : 'none'; });
  pick('lips', 'variant' + (st.lips ?? '25'));
  pick('brows', 'variant' + (st.brows ?? '01'));
  pick('eyes', 'variant' + (st.eyes ?? '01'));
  const head = `translate(${st.look ?? 0}px, ${st.nod ?? 0}px) rotate(${st.rot ?? 0}deg)`;
  $(id + '-hu').style.transform = head;
  $(id + '-ho').style.transform = head;
  const sq = st.sq ?? 0;
  $(id + '-all').style.transform = `scale(${1 + sq * .5}, ${1 - sq})`;
  setArm(id, 'R', st.key, st.R, st.wR, st.hR);
  setArm(id, 'L', st.key, st.L, st.wL, st.hL);
  $(id + '-eyesW').style.transform = `scaleY(${1 - .9 * (st.blink ?? 0)})`;
}
// helpers for lively idle motion
const blinkAt = (t, off = 0, period = 2.7) => { const ph = (t + off) % period; return ph < .13 ? 1 - Math.abs(ph - .065) / .065 : 0; };
// mouth flap while "talking": cycles open/closed lips ~8 Hz between ta and tb
const talk = (t, ta, tb, open = '15', closed = '25') => (t > ta && t < tb && Math.floor(t * 8) % 2 === 0) ? open : closed;
// hand-drawn boil: pick 1 of 3 displacement seeds at 8 fps
function boilInit() {
  const d = document.createElement('div');
  d.innerHTML = `<svg width="0" height="0" style="position:absolute"><defs>${[1, 2, 3].map(s =>
    `<filter id="boil${s}"><feTurbulence type="fractalNoise" baseFrequency=".022" numOctaves="2" seed="${s * 7}"/><feDisplacementMap in="SourceGraphic" scale="5"/></filter>`).join('')}</defs></svg>`;
  document.body.appendChild(d.firstChild);
}
const boil = t => `url(#boil${1 + Math.floor(t * 8) % 3})`;
