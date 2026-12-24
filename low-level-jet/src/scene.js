/* CWG low-level jet loop. draw(t) sets every moving part for time t (0-30 s), so the page and the filmed video match. */
const T = 30, NS = 'http://www.w3.org/2000/svg', $ = i => document.getElementById(i);
const S = (a, b, t) => { const x = Math.min(1, Math.max(0, (t - a) / (b - a))); return x * x * (3 - 2 * x); };
const L = (a, b, k) => a + (b - a) * k, W = (n, t) => Math.sin(2 * Math.PI * n * t / T); // whole cycles per loop
const hex = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16));
const mix = (a, b, k) => { a = hex(a); b = hex(b); return `rgb(${a.map((v, i) => Math.round(L(v, b[i], k)))})`; };
const rnd = n => { const x = Math.sin(n * 127.1 + 11.7) * 43758.5453; return x - Math.floor(x); };
const mk = (tag, at, par) => { const e = document.createElementNS(NS, tag); for (const k in at) e.setAttribute(k, at[k]); par.appendChild(e); return e; };
const set = (e, at) => { for (const k in at) e.setAttribute(k, at[k]); };

class Arrow { // a ribbon that grows along a path with its head at the tip
  constructor(d, w, head, color, layers, white) {
    this.p = mk('path', { d, fill: 'none' }, $('defsPaths')); this.len = this.p.getTotalLength(); this.parts = [];
    const [hl, hw] = head, tri = `M-3,${-hw}L${hl},0L-3,${hw}Z`;
    if (white) this.parts.push([mk('path', { d, fill: 'none', stroke: '#fff', 'stroke-width': w + 14 }, layers[0]), mk('path', { d: tri, fill: '#fff', stroke: '#fff', 'stroke-width': 14, 'stroke-linejoin': 'round' }, layers[0])]);
    this.parts.push([mk('path', { d, fill: 'none', stroke: color, 'stroke-width': w }, layers[1]), mk('path', { d: tri, fill: color }, layers[1])]);
  }
  set(k, op = 1) {
    const s = this.len * k, a = this.p.getPointAtLength(Math.max(0, s - 3)), b = this.p.getPointAtLength(Math.max(3, s)), an = Math.atan2(b.y - a.y, b.x - a.x) * 180 / Math.PI, hs = S(0, .55, k);
    for (const [q, h] of this.parts) {
      set(q, { 'stroke-dasharray': `${s} ${this.len + 99}`, opacity: k > .002 ? op : 0 });
      set(h, { transform: `translate(${b.x},${b.y}) rotate(${an}) scale(${hs})`, opacity: k > .002 ? op : 0 });
    }
  }
}
// streamline running beside a path
const beside = (p, off, a, b) => { const n = p.getTotalLength(); let d = ''; for (let i = 0; i <= 60; i++) { const s = n * L(a, b, i / 60), u = p.getPointAtLength(Math.max(0, s - 1)), v = p.getPointAtLength(Math.min(n, s + 1)), m = Math.hypot(v.x - u.x, v.y - u.y); d += `${i ? 'L' : 'M'}${((u.x + v.x) / 2 - (v.y - u.y) / m * off).toFixed(1)},${((u.y + v.y) / 2 + (v.x - u.x) / m * off).toFixed(1)}`; } return d; };

let jet, branch, flows = [], bflows = [], lids = [], downs = [], ups = [], cloud = [], drops = [], leaves = [], trees = [], stars = [];
function init() {
  const w = $('jw'), o = $('jo');
  jet = new Arrow('M-20,262C260,232 470,292 640,268C760,252 880,258 996,258', 128, [140, 108], '#f26a1b', [w, o], true);
  branch = new Arrow('M560,274C740,254 800,330 824,440C846,556 850,694 996,694', 128, [140, 108], '#f26a1b', [w, o], true);
  const line = (d, ph, arr) => arr.push([mk('path', { d, fill: 'none', stroke: '#ffd0a8', 'stroke-width': 7, 'stroke-linecap': 'round', 'stroke-dasharray': '80 180' }, $('flow')), ph]);
  line(beside(jet.p, 50, 0, 1), 0, flows); line(beside(jet.p, -52, .42, 1), 130, flows); line(beside(jet.p, 0, .75, 1), 70, flows); line(beside(jet.p, 24, .75, 1), 200, flows); line(beside(jet.p, -26, .75, 1), 10, flows);
  for (const [f, ph] of [[-42, 0], [-14, 150], [14, 60], [42, 210]]) line(beside(branch.p, f, .3, 1), ph, bflows);
  for (const x of [130, 360, 600, 830]) lids.push(new Arrow(`M${x},340C${x + 6},424 ${x + 30},474 ${x + 96},482H${x + 132}`, 18, [46, 26], '#f26a1b', [0, $('mid')]));
  for (const x of [70, 450, 800]) downs.push(new Arrow(`M${x},326C${x + 4},470 ${x + 14},640 ${x + 130},652`, 44, [66, 50], '#f26a1b', [$('mid'), $('mid')], true));
  for (const [x, y] of [[346, 700], [716, 700]]) ups.push(new Arrow(`M${x},${y}C${x - 22},${y - 90} ${x + 22},${y - 180} ${x},412`, 34, [54, 42], '#c4121f', [$('mid'), $('mid')], true));
  for (const [x, y, r, l] of [[668, 330, 82], [652, 350, 62], [760, 400, 96], [740, 320, 100], [900, 410, 120], [1050, 410, 130], [1165, 380, 120], [700, 215, 96], [850, 290, 140], [980, 270, 150], [1100, 290, 150], [790, 120, 112], [915, 70, 120], [1050, 80, 124], [1140, 190, 130], [768, 190, 74, 1], [862, 112, 88, 1], [985, 84, 92, 1], [1095, 120, 88, 1], [900, 190, 76, 1], [1010, 184, 82, 1], [1120, 190, 80, 1]])
    cloud.push([mk('circle', { cx: x, cy: y, fill: l ? '#6b7c9c' : '#51617f' }, $('cloud')), r, x, y]);
  for (let i = 0; i < 64; i++) drops.push(mk('path', { d: 'M0,0l20,56', stroke: '#3f78c9', 'stroke-width': 5, 'stroke-linecap': 'round' }, $('rain')));
  for (let i = 0; i < 16; i++) leaves.push(mk('ellipse', { rx: 10 + 5 * rnd(i), ry: 5, fill: '#2c6a35' }, $('leaves')));
  for (const a of [[70, 876, 116, 44, 62], [159, 880, 92, 34, 48], [690, 886, 132, 46, 62], [800, 892, 104, 36, 48]]) trees.push([...a, mk('path', { fill: 'none', stroke: '#6b4a2f', 'stroke-width': 15, 'stroke-linecap': 'round' }, $('trees')), mk('path', { fill: '#2c6a35' }, $('trees'))]);
  for (let i = 0; i < 26; i++) stars.push(mk('circle', { cx: 20 + 1120 * rnd(i + 50), cy: 14 + (i % 3 ? 160 : 460) * rnd(i + 90), r: 2 + 2 * rnd(i + 7), fill: '#fff' }, $('stars')));
}
function draw(t) {
  t = ((t % T) + T) % T;
  const back = S(27.6, 29.7, t), night = 1 - S(7.4, 9.4, t) + back;
  const storm = S(7.6, 10, t), gone = S(17.6, 20, t), sun = S(19, 20.8, t) * (1 - S(27, 28.3, t));
  const cut = S(8.6, 10.2, t) * (1 - back), burn = S(18.2, 20.2, t) * (1 - S(27.8, 29.8, t));
  const br = S(9.8, 11.8, t), brOp = 1 - S(17.4, 18.2, t), rain = S(8.9, 9.9, t) * (1 - S(17.4, 18.4, t));
  const gB = S(11.2, 12, t) * (1 - S(17.6, 19, t)), gC = S(20.8, 21.8, t) * (1 - S(26.8, 28.4, t));
  // sky
  $('sky').setAttribute('fill', mix('#c3d9f5', '#22386b', night)); $('stars').setAttribute('opacity', night);
  stars.forEach((s, i) => s.setAttribute('opacity', .75 + .25 * W(5 + i % 6, t + i)));
  set($('moon'), { opacity: S(.6, 1, night), transform: `translate(0,${-90 * (1 - night)})` });
  set($('sun'), { opacity: sun, transform: `translate(600,${L(190, 95, sun)})` }); $('rays').setAttribute('transform', `rotate(${t * 24})`);
  $('grass').setAttribute('fill', mix('#5d9451', '#3d6b40', night)); $('edge').setAttribute('fill', mix('#47783e', '#2d5333', night)); $('win').setAttribute('fill', mix('#cfe0f5', '#ffd23b', Math.max(night, storm * (1 - gone))));
  // stable layer
  const top = L(520, 830, burn), X = L(1240, 520, cut), k = (830 - top) / 310, e = `C${X + 46},${top} ${X + 70},${top + 40 * k} ${X + 76},${top + 100 * k}L${X + 92},830`;
  set($('layer'), { d: `M-10,${top}H${X}${e}H-10Z`, opacity: burn > .995 ? 0 : 1 }); set($('lid'), { d: `M-10,${top}H${X}${e}`, opacity: 1 - S(.9, 1, burn) }); $('lidclip').setAttribute('d', `M-10,${top}H${X}${e}H-10Z`);
  [...$('breeze').children].forEach((b, i) => b.setAttribute('stroke-dashoffset', -84 * t + i * 170)); $('breeze').setAttribute('opacity', .85 * (1 - S(17.8, 18.8, t) + S(29, 30, t)));
  for (const i of ['stable', 'ten']) $(i).style.opacity = 1 - S(17.8, 18.6, t) + S(29, 29.9, t);
  // jet
  jet.set(1); branch.set(br, brOp);
  for (const [f, ph] of flows) f.setAttribute('stroke-dashoffset', -520 * t - ph);
  for (const [f, ph] of bflows) set(f, { 'stroke-dashoffset': -520 * t - ph, opacity: S(11.3, 12, t) * brOp });
  lids.forEach((a, i) => { const u = ((t + 3 - i * .45) % 3) / 3, on = i < 2 ? 1 - S(17.4, 18, t) + S(29.3, 30, t) : 1 - S(7.8, 8.6, t) + S(29.3, 30, t); a.set(S(0, .34, u), on * (1 - S(.84, .98, u))); });
  downs.forEach((a, i) => a.set(S(20.2 + i * .25, 21.4 + i * .25, t) * L(.93, 1, .5 + .5 * W(15, t + i * .6)), 1 - S(27, 27.8, t)));
  ups.forEach((a, i) => a.set(S(19.8 + i * .25, 21 + i * .25, t) * L(.93, 1, .5 + .5 * W(15, t + 1 + i * .6)), 1 - S(27, 27.8, t)));
  // storm: grows in place, then moves off with the wind
  $('storm').setAttribute('transform', `translate(${gone * 900},0)`); $('storm').setAttribute('opacity', S(7.6, 8.9, t) * (gone > .99 ? 0 : 1));
  cloud.forEach(([c, r, x, y], i) => { const g = S(7.6 + i * .05, 9.2 + i * .05, t); set(c, { r: Math.max(0, r * L(.55, 1, g) + 3 * W(4 + i % 4, t + i)), cy: L(y + 60, y, g) }); });
  $('rainbg').setAttribute('opacity', rain); $('rain').setAttribute('opacity', rain);
  drops.forEach((d, i) => { const u = (rnd(i) + t * (52 + i % 9) / T) % 1; d.setAttribute('transform', `translate(${(628 + 560 * rnd(i + 200) + u * 170).toFixed(1)},${(360 + u * 480).toFixed(1)})`); });
  // trees, flag, leaves
  trees.forEach(([x, y, H, rx, ry, tr, cr], i) => {
    const right = i > 1, b = .025 * W(7, t + i) + (right ? gB : 0) * (.92 + .1 * W(23, t + i) + .06 * W(41, t)) + gC * (.5 + .1 * W(19, t + i) + .05 * W(37, t));
    const cx = x + H * .62 * b, cy = y - H * (1 - .34 * b); tr.setAttribute('d', `M${x},${y}Q${x + 2},${y - H * .62} ${cx},${cy}`);
    let d = ''; for (let j = 0; j < 44; j++) { const a = j / 44 * 2 * Math.PI, u = Math.cos(a), r = Math.max(0, u), fl = b * 4 * r * Math.sin(2 * Math.PI * (50 * t / T) + j * .9); d += `${j ? 'L' : 'M'}${(cx + 14 * b + rx * u * (1 + 1.0 * b * r)).toFixed(1)},${(cy + ry * Math.sin(a) * (1 - .4 * b) * (1 - .55 * b * r) - r * 10 * b + fl).toFixed(1)}`; } cr.setAttribute('d', d + 'Z');
  });
  const f = .06 + .9 * gC, an = L(74, 3, f) * Math.PI / 180; let up = '', dn = '';
  for (let j = 0; j <= 10; j++) { const s = j / 10, q = 7 * s * f * Math.sin(2 * Math.PI * (45 * t / T) - s * 6), x = 490 + 88 * s * Math.cos(an), y = 722 + 88 * s * Math.sin(an) * .62 + q; up += `${j ? 'L' : 'M'}${x.toFixed(1)},${y.toFixed(1)}`; dn = `L${x.toFixed(1)},${(y + 52).toFixed(1)}` + dn; } $('flag').setAttribute('d', up + dn + 'Z');
  leaves.forEach((l, i) => { const u = (rnd(i + 30) + t * (20 + i % 7) / T) % 1, x = L(730, 1200, u), y = 730 + 140 * rnd(i + 60) + 16 * Math.sin(u * 14 + i); set(l, { transform: `translate(${x.toFixed(1)},${y.toFixed(1)}) rotate(${(u * 720 + i * 50).toFixed(0)})`, opacity: Math.max(gB, gC * (i % 2)) * S(0, .1, u) }); });
  // labels
  $('aloft').style.opacity = 1 - S(17.6, 18.4, t) + S(28.8, 29.8, t); $('down').style.opacity = S(10.6, 11.2, t) * (1 - S(27.2, 28, t));
  const sB = S(10.9, 11.3, t) * (1 - S(17.4, 18, t)), sC = S(21, 21.4, t) * (1 - S(27, 27.6, t));
  $('gust').style.opacity = Math.max(sB, sC); $('gust').textContent = (t < 19 ? Math.round(L(10, 50, S(11, 12.2, t))) : Math.round(L(10, 40, S(21.1, 22.2, t)))) + ' MPH';
  // cards
  const on = [1 - S(7.4, 8, t) + S(28.6, 29.6, t), S(7.4, 8, t) * (1 - S(18, 18.8, t)), S(18, 18.8, t) * (1 - S(27.8, 28.8, t))];
  on.forEach((v, i) => { const c = $('c' + i); c.style.opacity = L(.5, 1, v); c.style.boxShadow = `0 0 0 ${(7 * v).toFixed(2)}px #f26a1b`; });
  $('call').style.transform = `scale(${1 + .025 * S(13, 13.4, t) * (1 - S(16, 16.6, t)) * (.6 + .4 * Math.cos((t - 13) * 2 * Math.PI))})`;
}
const fit = () => { const k = Math.min(innerWidth / 1920, innerHeight / 1080); $('stage').style.transform = `translate(${(innerWidth - 1920 * k) / 2}px,${(innerHeight - 1080 * k) / 2}px) scale(${k})`; };
init(); fit(); addEventListener('resize', fit);
if (location.hash === '#film') draw(0);
else { const calm = matchMedia('(prefers-reduced-motion: reduce)'); const go = n => { draw(calm.matches ? 15 : n / 1000); requestAnimationFrame(go); }; requestAnimationFrame(go); }
