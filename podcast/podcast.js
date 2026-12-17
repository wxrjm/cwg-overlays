/* Shared by the podcast graphics: fit to the source size, and reload content.json. */
const Q = new URLSearchParams(location.search);
const $ = id => document.getElementById(id);
const esc = s => String(s ?? '').replace(/[&<>"]/g, m => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[m]));
const TZ = 'America/New_York';
function fit() {
  const k = Math.min(innerWidth / 1920, innerHeight / 1080);
  $('stage').style.transform = `translate(${(innerWidth - 1920 * k) / 2}px,${(innerHeight - 1080 * k) / 2}px) scale(${k})`;
}
addEventListener('resize', fit); fit();
/* Today's date in Eastern time, plus n days, as YYYY-MM-DD */
function isoDay(n = 0) {
  const t = new Date(new Intl.DateTimeFormat('en-CA', {timeZone: TZ}).format(new Date()) + 'T12:00:00Z');
  t.setUTCDate(t.getUTCDate() + n);
  return t.toISOString().slice(0, 10);
}
const dayText = (iso, o) => new Intl.DateTimeFormat('en-US', {timeZone: 'UTC', ...o}).format(new Date(iso + 'T12:00:00Z'));
const LOCAL = ['127.0.0.1', 'localhost'].includes(location.hostname);
/* Calls render(content) at start and whenever content.json changes. */
function watch(render) {
  let last = null;
  const go = async () => {
    try {
      const r = await fetch('content.json?t=' + Date.now(), {cache: 'no-store'});
      if (r.ok) {
        const text = await r.text(), key = text + isoDay();
        if (key !== last) { const c = JSON.parse(text); await document.fonts.ready; render(c); last = key; }
      }
    } catch (e) { console.warn('content.json', e); }
    setTimeout(go, LOCAL ? 1000 : 20000);
  };
  go();
}
/* Shrink text until it fits its box */
function squeeze(el, min = 20) {
  let size = parseFloat(getComputedStyle(el).fontSize);
  while (size > min && (el.scrollHeight > el.clientHeight + size * .25 || el.scrollWidth > el.clientWidth + 1)) el.style.fontSize = (size -= 2) + 'px';
}
