/* CWG frame: header, live temperature line, short captions. ?t=SECONDS freezes a moment, window.seek(t) films it. */
const $ = id => document.getElementById(id);
const PW = 330, PH = 838, X = f => 34 + (f - 14) / 24 * (PW - 68), Y = h => 792 - h / Precip.TOP * 680, LEN = Precip.DYN;
const CAPS = [[.5, 4.3, 'w', 'JUST ABOVE FREEZING: RAIN'], [4.5, 8, 'c', 'STRONG STORM LIFTS AIR'], [8.2, 11.9, 'c', 'RISING AIR COOLS'], [12.1, 19.4, 'c', 'RAIN FLIPS TO SNOW']];
let t = 0, last = null, yaw = 0, hold = false;
function line(tt) { const p = []; for (let h = 0; h <= Precip.TOP + .01; h += .25) p.push(`${X(Precip.dynTemp(h, tt)).toFixed(1)} ${Y(h).toFixed(1)}`); return 'M' + p.join('L'); }
function panel(L) {
  const x = X(32), y = Y(Math.max(0, L)), c = `<path d="${line(t)}" fill="none" stroke-width="15" stroke-linecap="round"`;
  $('panel').innerHTML = `<clipPath id="k1"><path d="M0 0H${x}V${PH}H0Z"/></clipPath><clipPath id="k2"><path d="M${x} 0H${PW}V${PH}H${x}Z"/></clipPath><clipPath id="k3"><rect width="${PW}" height="${PH}" rx="20"/></clipPath>
<g clip-path="url(#k3)"><rect width="${PW}" height="${PH}" fill="#fff"/><rect y="${Y(Precip.TOP)}" width="${PW}" height="${y - Y(Precip.TOP)}" fill="#cfe2ff"/><rect y="${y}" width="${PW}" height="${792 - y}" fill="#ffd3c7"/><rect y="792" width="${PW}" height="50" fill="#6b533b"/></g>
<path d="${line(0)}" fill="none" stroke="#0b2550" stroke-opacity="${.28 * Math.min(1, Math.max(0, (t - 6.5) / 1.5))}" stroke-width="9" stroke-linecap="round"/>
<path d="M${x} 92V792" stroke="#0b2550" stroke-width="5" stroke-dasharray="14 11"/><text x="${x}" y="74" text-anchor="middle" font-size="72" font-weight="800" fill="#0b2550">32°F</text>
${c} stroke="#1565e6" clip-path="url(#k1)"/>${c} stroke="#e03a16" clip-path="url(#k2)"/>`;
}
function paint() {
  panel(Precip.dynDraw(t, yaw)); $('fade').style.opacity = Math.max(0, 1 - t / .5, 1 - (LEN - t) / .5);
  const q = CAPS.find(c => t >= c[0] && t < c[1]), e = $('cap');
  if (q) { e.textContent = q[3]; e.className = 'on ' + q[2]; e.style.opacity = Math.min(1, (t - q[0]) / .25, (q[1] - t) / .2); } else e.style.opacity = 0;
}
function fit() {
  const b = $('fit').getBoundingClientRect(), s = Math.min(b.width / 1920, b.height / 1080) || 1;
  $('stage').style.transform = `translate(${(b.width - 1920 * s) / 2}px,${(b.height - 1080 * s) / 2}px) scale(${s})`;
  Precip.size(Math.min(1920, Math.max(640, 1920 * s * (devicePixelRatio || 1)))); paint();
}
function tick(now) { if (hold) return; requestAnimationFrame(tick); if (last != null) t = (t + Math.min(.1, (now - last) / 1000)) % LEN; last = now; paint(); }
window.seek = x => { hold = true; t = x; paint(); };
(async () => {
  try { Precip.init($('gl')); } catch (e) { $('title').textContent = 'THIS BROWSER CANNOT SHOW 3D'; return; }
  try { await Promise.all([600, 700, 800].map(w => document.fonts.load(w + " 60px 'Barlow CWG'"))); } catch (e) {}
  $('title').textContent = Precip.TYPES.dyn.title; $('key').style.display = 'none'; Precip.dynLoad();
  const q = new URLSearchParams(location.search); if (q.has('t')) { hold = true; t = +q.get('t'); }
  fit(); new ResizeObserver(fit).observe($('fit')); requestAnimationFrame(tick); window.ready = true;
})();
