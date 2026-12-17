/* Which entries go on screen. Used by the graphic and the editor.
   URL options: ?mode=today | all   ?type=hurricane,tornado,flood,winter,record
                ?state=NC | SC      ?date=MM-DD   ?seconds=12 */
const TYPES = {hurricane: ['Hurricane', '#0d5bd1'], tornado: ['Tornado', '#c62828'], flood: ['Flood', '#1b7a37'], winter: ['Winter', '#4a3fa8'], record: ['Record', '#b45309']};
const idOf = e => e.id || `${e.date}-${e.year}-${e.type}`;
function pick(events, c, q) {
  const mode = q.get('mode') || 'week';
  const want = /^\d\d-\d\d$/.test(q.get('date') || '') ? q.get('date') : isoDay().slice(5);
  const base = new Date('2000-' + want + 'T12:00:00Z').getTime();
  /* days from the chosen date, ignoring the year (handles the Dec/Jan wrap) */
  const gap = d => { let g = Math.round((new Date('2000-' + d + 'T12:00:00Z') - base) / 864e5); if (g > 183) g -= 366; if (g < -183) g += 366; return g; };
  const types = (q.get('type') || '').split(',').filter(Boolean), state = (q.get('state') || '').toUpperCase();
  const hidden = new Set(c.hidden || []), pinned = new Set(c.pinned || []);
  let list = [...(c.extra || []), ...events].filter(e => !hidden.has(idOf(e))
    && (!types.length || types.includes(e.type)) && (!state || (e.state || '').includes(state)));
  if (mode === 'all') list.sort((a, b) => a.year - b.year || a.date.localeCompare(b.date));
  else {
    const span = mode === 'today' ? 0 : 3;
    list = list.filter(e => pinned.has(idOf(e)) || Math.abs(gap(e.date)) <= span)
      .sort((a, b) => pinned.has(idOf(b)) - pinned.has(idOf(a)) || gap(a.date) - gap(b.date) || a.year - b.year);
  }
  const heading = mode === 'today' ? 'On This Day' : mode !== 'all' ? 'This Week'
    : types.length === 1 && TYPES[types[0]] ? TYPES[types[0]][0] + ' History' : 'Looking Back';
  return {list, heading, gap};
}
