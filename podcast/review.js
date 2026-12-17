/* Hottest, coldest, wettest and windiest NC/SC airport stations over the past 7 days (Iowa Environmental Mesonet).
   Anything typed in the editor replaces the automatic value for that card. */
const CARDS = [['hot','HOTTEST','#d32f2f','°'], ['cold','COLDEST','#1565c0','°'], ['wet','WETTEST','#2e7d32','"'], ['wind','WINDIEST','#6a1b9a','mph']];
const URL_OBS = 'https://mesonet.agron.iastate.edu/cgi-bin/request/asos.py?network=NC_ASOS&network=SC_ASOS&data=tmpf&data=p01i&data=gust&data=peak_wind_gust&report_type=3&report_type=4&hours=168&tz=Etc%2FUTC&format=onlycomma&missing=empty';
let auto = null, content = {}, status = 'Loading…';

function summarize(csv) {
  const rows = csv.trim().split('\n'), head = rows.shift().split(',');
  const [iS, iV, iT, iP, iG, iK] = ['station','valid','tmpf','p01i','gust','peak_wind_gust'].map(n => head.indexOf(n));
  if (iS < 0 || iT < 0 || rows.length < 100) throw new Error('Unexpected data');
  const best = {}, rain = {};
  const keep = (k, v, id, t, better) => { if (!best[k] || better(v, best[k].v)) best[k] = {v, id, t}; };
  for (const line of rows) {
    const a = line.split(','), id = a[iS];
    if (!id || EXCLUDE.includes(id)) continue;
    const t = new Date(a[iV].replace(' ', 'T') + 'Z'), temp = parseFloat(a[iT]), p = parseFloat(a[iP]);
    if (temp > -35 && temp < 115) { keep('hot', temp, id, t, (x, y) => x > y); keep('cold', temp, id, t, (x, y) => x < y); }
    const kt = Math.max(parseFloat(a[iG]) || 0, parseFloat(a[iK]) || 0);
    if (kt > 0 && kt < 150) keep('wind', kt * 1.15078, id, t, (x, y) => x > y);
    if (p > 0 && p <= 6) {   // hourly running total: keep the largest report in each hour
      const h = Math.floor((t.getTime() + 9 * 60000) / 3600000);
      const r = rain[id] ??= {};
      r[h] = Math.max(r[h] || 0, p);
    }
  }
  for (const [id, hours] of Object.entries(rain)) keep('wet', Object.values(hours).reduce((s, v) => s + v, 0), id, null, (x, y) => x > y);
  return best;
}

function draw() {
  $('range').textContent = `${dayText(isoDay(-7), {month:'short', day:'numeric'})} – ${dayText(isoDay(), {month:'short', day:'numeric'})}`;
  const own = content.review || {};
  let usedAuto = false;
  $('cards').innerHTML = CARDS.map(([key, label, color, unit]) => {
    const o = own[key] || {}, a = auto && auto[key];
    let value = '—', place = '', when = '';
    if (o.value) { value = o.value; place = o.place || ''; when = o.when || ''; }
    else if (a) {
      usedAuto = true;
      value = key === 'wet' ? a.v.toFixed(2) : Math.round(a.v);
      place = NAMES[a.id] || a.id;
      when = a.t ? new Intl.DateTimeFormat('en-US', {timeZone: TZ, weekday: 'short'}).format(a.t) : '7-day total';
    }
    return `<div class="c"><div class="k" style="background:${color}">${label}</div><div class="v" style="color:${color}">${esc(value)}${value === '—' ? '' : `<small>${unit}</small>`}</div><div class="p"><span>${esc(place)}</span><em>${esc(when)}</em></div></div>`;
  }).join('');
  document.querySelectorAll('.p span').forEach(e => squeeze(e, 26));
  $('note').textContent = !auto ? status : usedAuto ? 'Airport stations · NC & SC' : '';
}

async function load() {
  try {
    const r = await fetch(URL_OBS, {cache: 'no-store', signal: AbortSignal.timeout(90000)});
    if (!r.ok) throw new Error(r.status);
    auto = summarize(await r.text());
    setTimeout(load, 30 * 60000);
  } catch (e) {
    console.warn('Observations:', e);
    status = 'Station data unavailable';
    setTimeout(load, 60000);
  }
  draw();
}
watch(c => { content = c; draw(); });
load();
