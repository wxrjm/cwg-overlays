/* CWG frame around the 3D scene: header, temperature panel, captions, looping. */
const $ = id => document.getElementById(id), HERE = new URLSearchParams(location.search);
const Stage = (() => {
  const PW = 330, PH = 838, X = f => 34 + (f - 5) / 47 * (PW - 68), Y = h => 792 - h / Precip.TOP * 680;
  let t = 0, last = null, playing = true, yaw = 0, list, idx = 0, prev = -2, onload = () => {};
  function panel(d) {
    const p = d.prof, n = p.length, path = [];                       /* smooth curve that never overshoots a corner */
    const m = p.map((_, i) => { if (!i || i === n - 1) { const [a, b] = i ? [p[n - 2], p[n - 1]] : [p[0], p[1]]; return (b[1] - a[1]) / (b[0] - a[0]); } const a = (p[i][1] - p[i - 1][1]) / (p[i][0] - p[i - 1][0]), b = (p[i + 1][1] - p[i][1]) / (p[i + 1][0] - p[i][0]); return a * b <= 0 ? 0 : 2 * a * b / (a + b); });
    d.temp = h => { let i = 0; while (i < n - 2 && h > p[i + 1][0]) i++; const w = p[i + 1][0] - p[i][0], k = (h - p[i][0]) / w, k2 = k * k, k3 = k2 * k; return (2 * k3 - 3 * k2 + 1) * p[i][1] + (k3 - 2 * k2 + k) * w * m[i] + (3 * k2 - 2 * k3) * p[i + 1][1] + (k3 - k2) * w * m[i + 1]; };
    for (let h = 0; h <= Precip.TOP + .001; h += .1) path.push(`${X(d.temp(h)).toFixed(1)} ${Y(h).toFixed(1)}`);
    const c = `<path d="M${path.join('L')}" fill="none" stroke-width="15" stroke-linecap="round" stroke-linejoin="round"`, x = X(32);
    $('panel').innerHTML = `<clipPath id="k1"><path d="M0 0H${x}V${PH}H0Z"/></clipPath><clipPath id="k2"><path d="M${x} 0H${PW}V${PH}H${x}Z"/></clipPath><clipPath id="k3"><rect width="${PW}" height="${PH}" rx="20"/></clipPath>
<g clip-path="url(#k3)"><rect width="${PW}" height="${PH}" fill="#fff"/>${d.layers.map(([a, b, w]) => `<rect x="0" width="${PW}" y="${Y(b)}" height="${Y(a) - Y(b)}" fill="${w ? '#ffd3c7' : '#cfe2ff'}"/>`).join('')}
<rect width="${PW}" height="${Y(Precip.TOP)}" fill="#fff"/><rect y="792" width="${PW}" height="50" fill="#6b533b"/></g>
<path d="M${x} 92V792" stroke="#0b2550" stroke-width="5" stroke-dasharray="14 11"/><text x="${x}" y="74" text-anchor="middle" font-size="72" font-weight="800" fill="#0b2550">32°F</text>
${c} stroke="#1565e6" clip-path="url(#k1)"/>${c} stroke="#e03a16" clip-path="url(#k2)"/>
<circle id="dot" r="21" fill="#fff" stroke="#0b2550" stroke-width="8"/>`;
  }
  function load(key) {
    const all = key === 'all', d = Precip.TYPES[key];
    Precip.load(key); $('title').textContent = all ? 'WINTER PRECIP TYPES' : d.title;
    $('panel').style.display = all ? 'none' : ''; $('key').style.display = all ? '' : 'none'; $('cap').className = ''; prev = -2;
    if (!all) panel(d); t = 0; onload(key);
  }
  function paint() {
    const L = Precip.len(), s = Precip.draw(t, yaw), d = Precip.TYPES[Precip.key];
    $('fade').style.opacity = Precip.key === 'all' && list.length < 2 ? 0 : Math.max(0, 1 - t / .5, 1 - (L - t) / .5);
    if (!d) return;
    const dot = $('dot'); dot.style.opacity = s.y == null ? 0 : 1; if (s.y != null) { const y = Math.max(0, s.y); dot.setAttribute('cx', X(d.temp(Math.min(y, Precip.TOP)))); dot.setAttribute('cy', Y(y)); }
    if (s.stage !== prev) { prev = s.stage; if (s.stage >= 0) { const [k, txt] = d.caps[s.stage]; $('cap').textContent = txt; $('cap').className = 'on ' + k; } else $('cap').className = ''; }
  }
  function fit() {
    const b = $('fit').getBoundingClientRect(), s = Math.min(b.width / 1920, b.height / 1080) || 1;
    $('stage').style.transform = `translate(${(b.width - 1920 * s) / 2}px,${(b.height - 1080 * s) / 2}px) scale(${s})`;
    Precip.size(Math.min(1920, Math.max(640, 1920 * s * (devicePixelRatio || 1)))); if (Precip.key) paint();
  }
  function tick(now) {
    requestAnimationFrame(tick); if (HERE.has('hold')) return;
    const dt = last == null ? 0 : Math.min(.1, (now - last) / 1000); last = now;
    if (!playing && !dirty) return; dirty = false;
    if (playing) t += dt;
    if (t >= Precip.len()) { if (list.length > 1) { idx = (idx + 1) % list.length; load(list[idx]); } else t %= Precip.len(); }
    paint();
  }
  let dirty = false;
  async function start(keys, cb) {
    list = keys; if (cb) onload = cb;
    try { Precip.init($('gl')); } catch (e) { $('title').textContent = 'THIS BROWSER CANNOT SHOW 3D'; return; }
    try { await Promise.all([600, 700, 800].map(w => document.fonts.load(w + " 60px 'Barlow CWG'"))); } catch (e) {}
    load(list[0]); new ResizeObserver(fit).observe($('fit')); fit();
    let px = null; const g = $('gl'); g.style.touchAction = 'pan-y';
    g.onpointerdown = e => { px = e.clientX; g.setPointerCapture(e.pointerId); }; g.onpointermove = e => { if (px == null) return; yaw = Math.max(-1.1, Math.min(1.1, yaw - (e.clientX - px) / 260)); px = e.clientX; dirty = true; }; g.onpointerup = g.onpointercancel = () => px = null;
    requestAnimationFrame(tick); window.ready = true;
  }
  return { start, load(k) { list = [k]; yaw = 0; load(k); paint(); }, toggle() { return playing = !playing; }, seek(x) { t = x; paint(); } };
})();
