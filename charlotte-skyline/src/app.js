// ?obs bare graphic · ?day=0..6 (0 = today; default today, or tomorrow after 6 PM) · ?sec= seconds per day · ?hud=0 no text · ?example=storms · ?q=low|high
(() => {
  const $ = i => document.getElementById(i), Q = new URLSearchParams(location.search), OBS = Q.has('obs'), HUD = Q.get('hud') !== '0'; if (OBS) document.documentElement.classList.add('obs');
  const cv = $('gl'), ov = $('ov'), g = ov.getContext('2d'), cl = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), mix = (a, b, t) => a + (b - a) * t; ov.width = 1920; ov.height = 1080;
  const logo = new Image(); logo.src = LOGO; const FONT = "'Barlow CWG',Barlow,'Arial Narrow',sans-serif", F = (w, s) => g.font = `${w} ${s}px ${FONT}`;
  let S, W = null, hours = [], tag = null, dayI = 0, dayName = '', pos = 0, play = true, T = 0, last = 0, yaw = 0, tilt = 0, err = '';
  const SEC = cl(+Q.get('sec') || 54, 10, 600), HOLD = 2.5;
  try { S = Scene(cv) } catch (e) { $('msg').textContent = 'This browser can’t show 3D graphics.'; console.error(e); return }
  const LV = [[1920, 1080], [1600, 900], [1280, 720], [960, 540], [704, 396]]; let lv = Q.get('q') === 'low' ? 3 : Q.get('q') === 'high' ? 0 : matchMedia('(pointer:coarse)').matches ? 3 : OBS ? 0 : 1, slow = 0, fast = 0, tries = 3; const LV0 = lv;

  const NUM = ['tf', 'sky', 'rain', 'snow', 'sleet', 'ice', 'storm', 'fog', 'ws', 'gust', 'depth', 'glaze', 'wet'];
  function at(x) { // blend the two forecast hours around position x
    const i = Math.min(hours.length - 1, Math.floor(x)), a = hours[i], b = hours[Math.min(hours.length - 1, i + 1)], f = x - i, k = f * f * (3 - 2 * f), s = {}; for (const n of NUM) s[n] = mix(a[n] ?? 0, b[n] ?? 0, k);
    s.vis = Math.exp(mix(Math.log(Math.max(a.vis, .05)), Math.log(Math.max(b.vis, .05)), k)); const hi = 1300; s.ceil = a.ceil == null && b.ceil == null ? null : Math.exp(mix(Math.log(a.ceil ?? hi), Math.log(b.ceil ?? hi), k));
    let d = ((b.wd - a.wd + 540) % 360) - 180; s.wd = a.wd + d * k;
    for (const n of ['rain', 'snow', 'sleet', 'ice', 'storm']) if (!a[n] || !b[n]) s[n] = mix(a[n], b[n], k);
    let c = mix(a.cov, b.cov, k); if (c > .3 && c < .6) c = cl(.5 + 1.3 * Math.sin(x * 5.1 + 1) + .5 * Math.sin(x * 11.3)); else if (a.cov !== b.cov && Math.max(a.cov, b.cov) >= .6) c = cl(c / .75); else c = c < .3 ? 0 : 1; s.cov = c;
    s.t = a.t + (b.t - a.t) * f; s.h = f < .5 ? a : b; return s }

  const rr = (x, y, w, h, r, c) => { g.fillStyle = c; g.beginPath(); g.roundRect(x, y, w, h, r); g.fill() };
  const txt = (s, x, y, w, z, c, al = 'left') => { F(w, z); g.fillStyle = c; g.textAlign = al; g.fillText(s, x, y) };
  const visTxt = v => v >= 9.5 ? '10+ mi' : v < .18 ? '⅛ mi' : v < .38 ? '¼ mi' : v < .63 ? '½ mi' : v < .88 ? '¾ mi' : v < 3 ? (Math.round(v * 2) / 2).toString().replace('.5', '½') + ' mi' : Math.round(v) + ' mi';
  function hud(s) {
    g.clearRect(0, 0, 1920, 1080); if (!HUD) return; const h = s.h; g.textBaseline = 'alphabetic';
    g.save(); g.shadowColor = 'rgba(3,15,45,.75)'; g.shadowBlur = 18; txt('Charlotte', 60, 118, 800, 92, '#fff'); if (!tag) txt(dayName, 62, 178, 700, 54, '#fff'); if (logo.complete && logo.width) g.drawImage(logo, 1640, 40, 222, 222 * logo.height / logo.width); g.restore();
    if (tag) { F(800, 38); const w = g.measureText('EXAMPLE').width + 40; rr(60, 142, w, 56, 8, '#ffd23b'); txt('EXAMPLE', 80, 184, 800, 38, '#0c1b3d') }
    const y = 868, H = 128; g.save(); g.shadowColor = 'rgba(0,0,0,.4)'; g.shadowBlur = 20; rr(60, y, 1800, H, 12, '#0c1b3d'); g.restore(); g.save(); g.beginPath(); g.roundRect(60, y, 1800, H, 12); g.clip(); g.fillStyle = '#1267e8'; g.fillRect(60, y, 330, H); g.restore();
    txt(Wx.part(h.t, { hour: 'numeric' }), 225, y + 92, 800, 82, '#fff', 'center'); if (h.tf != null) txt(Math.round(h.tf) + '°', 535, y + 94, 800, 88, '#fff', 'center');
    F(800, 74); let z = 74; const m = g.measureText(h.txt).width; if (m > 610) z = 74 * 610 / m; txt(h.txt, 680, y + 90, 800, z, '#fff');
    g.fillStyle = '#2a4374'; g.fillRect(1330, y + 18, 3, H - 36); txt(h.visEst && !tag ? 'Est. visibility' : 'Visibility', 1362, y + 82, 700, h.visEst && !tag ? 44 : 50, '#ffd23b'); txt(visTxt(h.vis), 1826, y + 90, 800, 78, '#fff', 'right');
    // day strip: one block per hour, coloured by what is falling
    const n = hours.length, bx = 60, bw = 1800, by = 1014, cw = bw / n; g.save(); g.beginPath(); g.roundRect(bx, by, bw, 16, 8); g.clip(); hours.forEach((q, i) => { g.fillStyle = q.cov > .3 ? q.storm > .3 ? '#ff5b4a' : q.ice > .1 || q.sleet > .1 ? '#e58bff' : q.snow > .1 ? '#ffffff' : '#3fd06a' : q.vis < 3 ? '#aeb8c6' : q.night ? '#25407a' : q.sky > 60 ? '#8ea3c2' : '#ffd23b'; g.fillRect(bx + i * cw, by, cw + 1, 16) }); g.restore();
    const px = bx + cl((s.t - hours[0].t) / Wx.H + .5, .4, n - .4) * cw; g.fillStyle = '#fff'; g.strokeStyle = '#0c1b3d'; g.lineWidth = 5; g.beginPath(); g.arc(px, by + 8, 16, 0, 7); g.fill(); g.stroke();
    g.save(); g.shadowColor = 'rgba(3,15,45,.9)'; g.shadowBlur = 8; hours.forEach((q, i) => { if (q.hr % 3 === 0 && i > 0 && i < n - 1 || i === 0 && q.hr % 3 < 2) txt(q.hr === 12 ? 'Noon' : Wx.part(q.t, { hour: 'numeric' }), bx + (i + .5) * cw, 1064, 700, 28, '#fff', 'center') }); g.restore() }

  function render() { S.size(...LV[lv]); const s = at(pos); S.draw(s, s.t, T, yaw, tilt, render.still); hud(s); $('msg').style.display = 'none' }
  const total = () => hours.length - 1; let hold = 0;
  function frame(n) { requestAnimationFrame(frame); const dt = Math.min(.1, (n - last) / 1000); last = n; if (!hours.length || document.hidden || render.manual) return; T += dt;
    if (play && !drag) { if (pos >= total()) { hold += dt; if (hold > HOLD) { hold = 0; pos = 0; if (rec) stopRec() } } else pos = Math.min(total(), pos + dt * total() / SEC) }
    if (document.activeElement !== $('scrub') || play) $('scrub').value = pos / total() * 1000; render(); if (rec) recFrame();
    if (!Q.get('q') && !rec && dt < .1) { // drop resolution on a slow machine; try stepping back up later in case it was only a hiccup
      slow = dt > .036 ? slow + 1 : Math.max(0, slow - 2); fast = dt < .021 ? fast + 1 : 0;
      if (slow > 40 && lv < LV.length - 1) { lv++; slow = fast = 0 } else if (fast > 400 && lv > LV0 && tries > 0) { lv--; tries--; slow = fast = 0 } } }

  function show(d, i) { dayI = i; tag = null; dayName = d.name; hours = d.hours; pos = 0; hold = 0; mark() }
  function pick() { let i = 0; const days = W.days, today = new Intl.DateTimeFormat('en-CA', { timeZone: 'America/New_York' }).format(Date.now()); const h = Wx.hourOf(Date.now()), base = Math.max(0, days.findIndex(d => d.key >= today)); if (Q.has('day')) i = +Q.get('day') || 0; else i = h >= 18 && days[base]?.key === today ? 1 : 0; return cl(base + i, 0, days.length - 1) }
  function trim() { const now = Date.now() - Wx.H; for (const d of W.days) { const f = d.hours.filter(h => h.t > now); if (f.length >= 5) d.hours = f } }   // today starts at the current hour
  function mark() { document.querySelectorAll('#days button').forEach((b, i) => b.setAttribute('aria-pressed', !tag && i === dayI)); document.querySelectorAll('#ex button').forEach(b => b.setAttribute('aria-pressed', tag === b.textContent)) }
  function menu() { $('days').replaceChildren(...W.days.map((d, i) => { const b = document.createElement('button'); b.textContent = d.name; b.onclick = () => show(d, i); return b })); $('upd').textContent = W.updated ? 'Updated ' + Wx.part(Date.parse(W.updated), { weekday: 'short', hour: 'numeric', minute: '2-digit' }) + '.' : ''; mark() }
  function example(k) { const o = Wx.example(k); tag = o.example; dayName = o.example; hours = o.days[0].hours; pos = 0; hold = 0; mark() }
  $('ex').append(...Object.entries(Wx.EX).map(([k, v]) => { const b = document.createElement('button'); b.textContent = v; b.onclick = () => example(k); return b }));
  async function refresh() { try { const n = await Wx.load(), first = !W, key = !first && W.days[dayI]?.key; W = n; trim(); if (first && !tag) show(W.days[pick()], pick()); else if (!tag) { const auto = OBS && !Q.has('day'), i = auto ? pick() : Math.max(0, W.days.findIndex(d => d.key === key)); if (W.days[i].key !== key) show(W.days[i], i); else { dayI = i; const x = pos / total(); hours = W.days[i].hours; pos = x * total() } } menu(); setTimeout(refresh, 15 * 60e3) }
    catch (e) { console.error(e); if (!W && !tag) $('msg').textContent = 'The National Weather Service forecast isn’t loading. Trying again…'; setTimeout(refresh, W ? 5 * 60e3 : 20e3) } }

  $('play').onclick = () => { play = !play; $('play').textContent = play ? 'Pause' : 'Play' }; $('scrub').oninput = e => { if (!hours.length) return; if (play) $('play').click(); pos = e.target.value / 1000 * total() };
  let drag = null; $('stage').onpointerdown = e => { if (OBS) return; drag = [e.clientX, e.clientY, yaw, tilt]; $('stage').setPointerCapture(e.pointerId) }; $('stage').onpointermove = e => { if (!drag) return; yaw = cl(drag[2] - (e.clientX - drag[0]) * .0022, -.75, .75); tilt = cl(drag[3] + (e.clientY - drag[1]) * .35, -20, 110) }; $('stage').onpointerup = $('stage').onpointercancel = () => drag = null;
  // image and video of the finished graphic
  const out = document.createElement('canvas'); out.width = 1920; out.height = 1080; const og = out.getContext('2d'), flat = () => { og.drawImage(cv, 0, 0, 1920, 1080); og.drawImage(ov, 0, 0) }, file = x => `CWG Charlotte Skyline ${dayName}.${x}`, save = (b, n) => { const a = document.createElement('a'); a.href = URL.createObjectURL(b); a.download = n; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 6e4) };
  $('img').onclick = () => { if (!hours.length) return; render(); flat(); out.toBlob(b => save(b, file('png'))) };
  let rec = null; const recFrame = () => flat(), stopRec = () => { if (rec) { const r = rec; rec = null; r.stop(); $('vid').textContent = 'Record video' } };
  $('vid').onclick = () => { if (rec) return stopRec(); if (!hours.length) return; const ty = ['video/mp4;codecs=avc1.640028', 'video/mp4', 'video/webm;codecs=vp9', 'video/webm'].find(t => window.MediaRecorder?.isTypeSupported(t)); if (!ty) { $('vid').textContent = 'Recording isn’t supported here'; return } flat(); const c = [], r = new MediaRecorder(out.captureStream(30), { mimeType: ty, videoBitsPerSecond: 14e6 }); r.ondataavailable = e => c.push(e.data); r.onstop = () => save(new Blob(c, { type: ty }), file(ty.includes('mp4') ? 'mp4' : 'webm')); if (!play) $('play').click(); pos = 0; hold = 0; rec = r; r.start(1000); $('vid').textContent = 'Stop and save' };
  $('obs').onclick = async () => { const u = new URL(location.href.split('?')[0]); u.search = 'obs' + (tag ? '&example=' + Object.keys(Wx.EX).find(k => Wx.EX[k] === tag) : dayI && W ? '&day=' + dayI : ''); try { await navigator.clipboard.writeText(u.href.replace('obs=', 'obs')); $('obs').textContent = 'Copied' } catch (e) { prompt('OBS link', u.href) } setTimeout(() => $('obs').textContent = 'Copy OBS link', 1800) };
  cv.addEventListener('webglcontextlost', e => { e.preventDefault(); setTimeout(() => location.reload(), 1500) });
  window.__sky = { render, at, set: o => { render.manual = true; if (o.lv != null) lv = o.lv; if (o.example) example(o.example); if (o.grid) { W = Wx.build(o.grid, {}); show(W.days[o.day || 0], o.day || 0) } if (o.pos != null) pos = o.pos; if (o.T != null) T = o.T; if (o.yaw != null) yaw = o.yaw; render.still = o.still; render(); flat() }, out, get info() { return { hours, pos, dayName, lv, days: W?.days.map(d => d.name + d.hours.length) } } };
  document.fonts?.load(`800 80px 'Barlow CWG'`); document.fonts?.load(`700 50px 'Barlow CWG'`);
  if (Wx.EX[Q.get('example')]) example(Q.get('example')); if (!Q.has('test')) refresh(); requestAnimationFrame(frame);
})();
