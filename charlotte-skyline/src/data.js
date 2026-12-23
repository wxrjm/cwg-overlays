// National Weather Service forecast grid (the NDFD grid, 2.5 km) for the cell over Uptown Charlotte.
const Wx = (() => {
  const TZ = 'America/New_York', H = 3600e3, GRID = 'https://api.weather.gov/gridpoints/GSP/119,65', POINT = 'https://api.weather.gov/points/35.2262,-80.8445';
  const part = (t, o) => new Intl.DateTimeFormat('en-US', { timeZone: TZ, ...o }).format(t);
  const hourOf = t => +part(t, { hour: 'numeric', hourCycle: 'h23' }), dayKey = t => new Intl.DateTimeFormat('en-CA', { timeZone: TZ }).format(t);
  const dur = s => { const m = /P(?:(\d+)D)?(?:T(?:(\d+)H)?(?:(\d+)M)?)?/.exec(s) || []; return ((+m[1] || 0) * 24 + (+m[2] || 0) + (+m[3] || 0) / 60) * H };
  const pause = ms => new Promise(r => setTimeout(r, ms));
  async function get(u) { let e; for (let i = 0; i < 4; i++) { try { const c = new AbortController(), k = setTimeout(() => c.abort(), 15000); const r = await fetch(u, { headers: { Accept: 'application/geo+json' }, signal: c.signal }); clearTimeout(k); if (r.ok) return await r.json(); e = Error('HTTP ' + r.status) } catch (x) { e = x } await pause(900 * 2 ** i) } throw e }

  // one layer -> a lookup by hour. sum: the value is a total for its period, so share it across the hours
  function layer(p, name, sum) { const m = new Map(); for (const v of p[name]?.values || []) { const [a, d] = v.validTime.split('/'), t0 = Date.parse(a), n = Math.max(1, Math.round(dur(d) / H)); for (let i = 0; i < n; i++)m.set(t0 + i * H, sum && v.value != null ? v.value / n : v.value) } return m }
  const COV = { definite: 1, occasional: 1, periods: 1, frequent: 1, intermittent: .75, brief: .6, numerous: 1, widespread: 1, areas: 1, likely: 1, scattered: .45, chance: .45, isolated: .15, slight_chance: .15, patchy: .5 };
  const INT = { very_light: .16, light: .34, moderate: .64, heavy: 1 };
  const VIS = { fog: 3, freezing_fog: 3, haze: 5, smoke: 4, blowing_snow: .5, blowing_dust: 2 };

  // the weather words -> what is falling. cov is how much of the hour it is there: 1 steady, .45 comes and goes, .15 too unlikely to draw
  function words(list) {
    const o = { rain: 0, snow: 0, sleet: 0, ice: 0, storm: 0, fog: 0, cov: 0, est: 10, chance: null, severe: false };
    for (const w of list || []) { const k = w.weather; if (!k) continue; const c = COV[w.coverage] ?? 1, i = INT[w.intensity] ?? .5, at = (w.attributes || []).join(' ');
      if (k === 'thunderstorms') { o.storm = Math.max(o.storm, c); if (c > .3) { o.rain = Math.max(o.rain, /heavy_rain/.test(at) ? 1 : .8); o.cov = Math.max(o.cov, c); o.est = Math.min(o.est, 4) } if (w.intensity === 'heavy' || /damaging|large_hail|tornado/.test(at)) o.severe = true; continue }
      if (k in VIS) { o.fog = Math.max(o.fog, c); o.est = Math.min(o.est, /dense/.test(at) || w.intensity === 'heavy' ? .25 : VIS[k]); continue }
      const f = /sleet|ice_pellets/.test(k) ? 'sleet' : /freezing/.test(k) ? 'ice' : /snow/.test(k) ? 'snow' : /rain|drizzle/.test(k) ? 'rain' : null; if (!f) continue;
      if (c < .3) { o.chance = o.chance || f; continue }
      const a = /drizzle/.test(k) ? i * .5 : /flurries/.test(w.coverage + k + w.intensity) ? .15 : i; o[f] = Math.max(o[f], a); o.cov = Math.max(o.cov, c);
      o.est = Math.min(o.est, f === 'snow' ? (a > .8 ? .4 : a > .5 ? 1 : 3) : f === 'rain' ? (a > .8 ? 3 : a > .5 ? 5 : 7) : (a > .5 ? 2 : 4)) }
    return o }

  function build(p, meta) {
    const L = {}; for (const [k, n, s] of [['t', 'temperature'], ['sky', 'skyCover'], ['wx', 'weather'], ['vis', 'visibility'], ['ceil', 'ceilingHeight'], ['pop', 'probabilityOfPrecipitation'], ['ws', 'windSpeed'], ['wd', 'windDirection'], ['gust', 'windGust'], ['qpf', 'quantitativePrecipitation', 1], ['sf', 'snowfallAmount', 1], ['ia', 'iceAccumulation', 1]]) L[k] = layer(p, n, s);
    const ts = [...L.t.keys()].sort((a, b) => a - b), hrs = []; let depth = 0, glaze = 0, wet = 0;
    for (const t of ts) { const w = words(L.wx.get(t)), tc = L.t.get(t), tf = tc == null ? null : tc * 1.8 + 32, v = L.vis.get(t), q = L.qpf.get(t) || 0, sky = L.sky.get(t);
      const cv = L.ceil.get(t), h = { t, tf, sky: sky ?? 50, ...w, pop: L.pop.get(t) ?? 0, qpf: q, vis: v != null ? Math.min(10, v / 1609.34) : w.est, visEst: v == null, ceil: cv == null ? null : cv, ws: (L.ws.get(t) || 0) / 1.609, wd: L.wd.get(t) ?? 250, gust: (L.gust.get(t) || 0) / 1.609 };
      if (h.rain && q > 7.6) h.rain = Math.max(h.rain, 1); else if (h.rain && q > 2.5) h.rain = Math.max(h.rain, .64);
      depth = Math.max(0, depth + (L.sf.get(t) || 0) / 25.4 - (tf > 33 ? (tf - 33) * .012 + h.rain * .1 : 0)); glaze = Math.max(0, glaze + (L.ia.get(t) || 0) / 25.4 - (tf > 33 ? .05 : 0));
      wet = Math.max(h.cov * Math.max(h.rain, h.ice, h.sleet) > .1 ? Math.min(1, wet + .7) : 0, wet - .3); h.depth = depth; h.glaze = glaze; h.wet = wet; hrs.push(h) }
    return finish(hrs, meta) }

  function label(h) {
    const night = h.night, c = h.cov, some = [h.rain > .1, h.snow > .1, h.sleet > .1, h.ice > .1].filter(Boolean).length, hv = a => a > .8 ? 'Heavy ' : a < .4 ? 'Light ' : '', cap = s => s[0].toUpperCase() + s.slice(1).toLowerCase();
    if (h.storm > .3) return h.severe ? 'Severe storms' : c > .5 ? 'Storms' : 'Scattered storms';
    if (some && c > .3) { let s = h.ice > .1 ? 'Freezing rain' : some > 1 ? 'Wintry mix' : h.sleet > .1 ? 'Sleet' : h.snow > .1 ? hv(h.snow) + 'snow' : hv(h.rain) + 'rain'; if (c < .5) s = 'Passing ' + (h.snow > .1 && some === 1 ? 'snow showers' : h.rain > .1 && some === 1 ? 'showers' : s); return cap(s) }
    if (h.vis < 1) return 'Dense fog'; if (h.fog && h.vis < 5) return 'Fog';
    return h.sky <= 5 ? night ? 'Clear' : 'Sunny' : h.sky <= 25 ? night ? 'Mostly clear' : 'Mostly sunny' : h.sky <= 50 ? 'Partly cloudy' : h.sky <= 87 ? 'Mostly cloudy' : 'Cloudy' }

  function finish(hrs, meta) { const days = []; for (const h of hrs) { h.hr = hourOf(h.t); h.night = sun(h.t).el < 0; h.txt = label(h); const k = dayKey(h.t); let d = days[days.length - 1]; if (!d || d.key !== k) days.push(d = { key: k, name: part(h.t, { weekday: 'long' }), hours: [] }); if (h.hr >= 6) d.hours.push(h) }
    return { hours: hrs, days: days.filter(d => d.hours.length >= 3), ...meta } }

  async function load() { let u = GRID; try { const p = await get(POINT); u = p.properties.forecastGridData || u } catch (e) { } const j = await get(u); const o = build(j.properties, { updated: j.properties.updateTime }); if (!o.days.length) throw Error('empty grid'); return o }

  // made-up days that show off one condition; always tagged EXAMPLE on the graphic
  const EX = { clear: 'Clear', partly: 'Partly cloudy', cloudy: 'Cloudy', fog: 'Fog', rain: 'Rain', storms: 'Storms', snow: 'Snow', ice: 'Ice' };
  function example(k) { const now = Date.now(), base = now - (now % H), h0 = base + (6 - hourOf(base)) * H, hrs = [];
    for (let i = 0; i < 18; i++) { const x = Math.sin(Math.PI * i / 17), o = { rain: 0, snow: 0, sleet: 0, ice: 0, storm: 0, fog: 0, cov: 0, chance: null, severe: false, pop: 0, qpf: 0, vis: 10, visEst: false, ceil: null, ws: 7, wd: 240, gust: 0, depth: 0, glaze: 0, wet: 0, sky: 4, tf: 50 + 20 * Math.sin(Math.PI * (i - 1) / 17) };
      if (k === 'partly') o.sky = 40; if (k === 'cloudy') Object.assign(o, { sky: 96, ceil: 900 }); if (k === 'fog') Object.assign(o, { sky: i < 6 ? 60 : 15, fog: i < 5 ? 1 : 0, vis: [.25, .25, .5, 1, 2.5, 6][i] ?? 10 });
      if (k === 'rain') Object.assign(o, { sky: 100, rain: i > 1 && i < 15 ? (i > 6 && i < 11 ? 1 : .5) : 0, cov: i > 1 && i < 15 ? 1 : 0, vis: i > 6 && i < 11 ? 2.5 : i > 1 && i < 15 ? 5 : 9, ceil: 380, wet: 1, ws: 13 });
      if (k === 'storms') { const s = i >= 8 && i <= 13; Object.assign(o, { sky: [20, 20, 25, 30, 40, 50, 60, 80][i] ?? 95, storm: s ? 1 : 0, rain: s ? 1 : 0, cov: s ? 1 : 0, vis: s ? 3 : 10, tf: s ? 72 : 78 + i * .8, ws: s ? 22 : 9, gust: s ? 45 : 0, wet: s ? 1 : i > 13 ? .7 : 0 }) }
      if (k === 'snow') Object.assign(o, { sky: 100, tf: 29, snow: i > 1 ? (i > 5 && i < 12 ? .9 : .4) : 0, cov: i > 1 ? 1 : 0, vis: i > 5 && i < 12 ? .6 : i > 1 ? 1.8 : 8, ceil: 520, depth: Math.max(0, i - 2) * .4, ws: 10, wd: 40 });
      if (k === 'ice') Object.assign(o, { sky: 100, tf: 30, ice: i > 1 && i < 14 ? .6 : 0, sleet: i > 1 && i < 6 ? .5 : 0, cov: i > 1 && i < 14 ? 1 : 0, vis: 3, ceil: 420, glaze: i * .03, wet: .8, depth: i > 3 ? .12 : 0, wd: 40 });
      hrs.push({ t: h0 + i * H, ...o }) }
    return finish(hrs, { example: EX[k] }) }

  // sun and moon, good to a fraction of a degree
  const rad = Math.PI / 180, LA = 35.2262 * rad, LO = -80.8445;
  function hz(ra, dec, t) { const d = t / 864e5 + 2440587.5 - 2451545, st = (280.46061837 + 360.98564736629 * d + LO) * rad, ha = st - ra, el = Math.asin(Math.sin(LA) * Math.sin(dec) + Math.cos(LA) * Math.cos(dec) * Math.cos(ha)), az = Math.atan2(-Math.sin(ha) * Math.cos(dec), Math.sin(dec) * Math.cos(LA) - Math.cos(dec) * Math.sin(LA) * Math.cos(ha)); return { el: el / rad, az: az / rad, dir: [Math.cos(el) * Math.sin(az), Math.cos(el) * Math.cos(az), Math.sin(el)] } }
  function ecl(l, b, t) { const e = (23.439 - 4e-7 * (t / 864e5 - 10957.5)) * rad; return hz(Math.atan2(Math.sin(l) * Math.cos(e) - Math.tan(b) * Math.sin(e), Math.cos(l)), Math.asin(Math.sin(b) * Math.cos(e) + Math.cos(b) * Math.sin(e) * Math.sin(l)), t) }
  const slon = d => { const g = (357.529 + .98560028 * d) * rad; return (280.459 + .98564736 * d + 1.915 * Math.sin(g) + .02 * Math.sin(2 * g)) * rad };
  function sun(t) { return ecl(slon(t / 864e5 - 10957.5), 0, t) }
  function moon(t) { const d = t / 864e5 - 10957.5, L = (218.316 + 13.176396 * d) * rad, m = (134.963 + 13.064993 * d) * rad, f = (93.272 + 13.22935 * d) * rad, l = L + 6.289 * rad * Math.sin(m); return { ...ecl(l, 5.128 * rad * Math.sin(f), t), lit: (1 - Math.cos(l - slon(d))) / 2 } }
  return { load, build, example, EX, sun, moon, hourOf, part, H };
})();
