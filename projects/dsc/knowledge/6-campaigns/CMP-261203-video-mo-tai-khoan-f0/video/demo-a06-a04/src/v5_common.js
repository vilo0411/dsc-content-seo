// Shared by a11/a05/a02 V05 pages (user 03/12 round 2):
//  - background picked per video from the approved brand library (assets/bg/, copied from knowledge/1-brand/assets/library/bg)
//    ?bg=<name> overrides the concept default; a dark scrim keeps text contrast on bright/gold areas.
//  - end card: static, centred "Mở tài khoản DSC, bạn được…" list + CTA. No shrinking/docking of earlier content (looked off-centre).
const BGS = ['bg-em-candles-r', 'bg-em-lighttrail-r', 'bg-em-mountain-t', 'bg-em-bokeh-c', 'bg-em-podium-t', 'st-hanoi-dusk', 'ribbon'];
function applyBg(def) {
  const q = new URLSearchParams(location.search).get('bg') || def;
  const file = q === 'ribbon' ? 'ribbon.png' : q + '.jpg';
  const scrim = 'linear-gradient(180deg, rgba(39,45,43,.78) 0%, rgba(39,45,43,.45) 30%, rgba(39,45,43,.5) 65%, rgba(39,45,43,.88) 100%)';
  const pg = document.querySelector('.page');
  pg.style.background = `${scrim}, #272D2B url(../assets/bg/${file}) center / cover no-repeat`;
  return q;
}
// End card v2 (user 03/12 round 3: too much text, no clear primary/secondary): one headline, three benefits as
// icon + 1-3 words, CTA. No glass box, no descriptions, lots of air.
const BENEFITS = [{ ic: 'learn', t: 'Học', d: 'Khóa tân thủ' }, { ic: 'practice', t: 'Tập', d: 'Đầu tư mô phỏng' }, { ic: 'talk', t: 'Trao đổi', d: 'Chuyên viên phân tích' }];
function endCardHTML(IC) {
  return `
  <style>
    #ecT { width: 960px; text-align: center; font-size: 96px; line-height: 1.1; }
    .ecc { width: 300px; text-align: center; }
    .ecc .im { height: 170px; display: flex; align-items: flex-end; justify-content: center; }
    .ecc img { width: 150px; filter: drop-shadow(0 16px 24px rgba(0,0,0,.45)); }
    .ecc .t { font-size: 50px; font-weight: 800; margin-top: 22px; }
    .ecc .d { font-size: 26px; font-weight: 600; color: var(--sub); margin-top: 6px; }
  </style>
  <div class="hl el" id="ecT">Mở tài khoản DSC<br><span class="ac">miễn phí</span></div>
  ${BENEFITS.map((b, i) => `<div class="ecc el" id="ecr${i}"><div class="im"><img src="${IC}mo-ic3d-${b.ic}.png" ${b.ic === 'practice' ? 'style="width:92px"' : ''}></div>
    <div class="t">${b.t}</div><div class="d">${b.d}</div></div>`).join('')}`;
}
// Centred end card from tIn; CTA (#cta) + #note are laid out by the page.
function endCardAt(t, tIn) {
  const o = P(t, tIn, tIn + .35);
  place('ecT', { x: 60, y: 400 + 30 * (1 - o), o });
  [0, 1, 2].forEach(i => {
    const p = P(t, tIn + .3 + i * .12, tIn + .65 + i * .12, 'back');
    place('ecr' + i, { x: 90 + i * 300, y: 740 + 40 * (1 - p), o: P(t, tIn + .3 + i * .12, tIn + .5 + i * .12) });
  });
}
