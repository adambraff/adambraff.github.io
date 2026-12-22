// Builds the small JSON files that Adam's iPhone widgets fetch:
//   tools/widgets/mabel.json    MABEL paper and real P&L at quarter Kelly, by subject
//   tools/widgets/crime.json    incidents within a mile of home, last 7 days
//   tools/widgets/contest.json  Narcissist contest deadline, or the live leaderboard
// Run by .github/workflows/widgets.yml. A file is rewritten only when its numbers change,
// so the repo gets no commit on days when nothing moved.
// Usage: node tools/widgets/build.mjs <city-data.json>

import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), '../..');
const OUT = path.join(ROOT, 'tools/widgets');
const require = createRequire(import.meta.url);
const r2 = v => Math.round(v * 100) / 100;
const iso = ms => new Date(ms).toISOString().replace(/\.\d{3}Z$/, 'Z');

// Contest deadline: entries close at 11:59 PM ET. Change it here if the January post says otherwise.
const DEADLINE = '2027-01-20T04:59:00Z';
const LAST = { lastWinner: 'Chris Coward', lastBrier: 0.132, lastForecasters: 118, lastProps: 25 };

function write(name, data) {
  const file = path.join(OUT, name);
  let old = null;
  try { old = JSON.parse(fs.readFileSync(file, 'utf8')); } catch {}
  const strip = o => JSON.stringify({ ...o, at: 0 });
  if (old && strip(old) === strip(data)) { console.log(name + ': unchanged'); return; }
  fs.writeFileSync(file, JSON.stringify(data, null, 1) + '\n');
  console.log(name + ': written');
}

// Reads the JSON object that starts at text[i], respecting strings.
function objectAt(text, i) {
  let depth = 0, inStr = false, esc = false;
  for (let j = i; j < text.length; j++) {
    const c = text[j];
    if (inStr) { if (esc) esc = false; else if (c === '\\') esc = true; else if (c === '"') inStr = false; continue; }
    if (c === '"') inStr = true;
    else if (c === '{') depth++;
    else if (c === '}' && --depth === 0) return JSON.parse(text.slice(i, j + 1));
  }
  throw new Error('unterminated object');
}

function mabel() {
  const html = fs.readFileSync(path.join(ROOT, 'tools/mabel/index.html'), 'utf8');
  const mark = 'const PORT=/*PORT*/', at = html.indexOf(mark);
  if (at < 0) throw new Error('PORT not found in tools/mabel/index.html');
  const P = objectAt(html, html.indexOf('{', at + mark.length));
  const B = P.books, open = b => b.positions.filter(p => p.result == null).length;
  const book = b => ({ pnl: r2(b.kelly.pnl), staked: r2(b.kelly.cost ?? b.kelly.staked), open: open(b), resolved: b.kelly.resolved.n });
  const map = (P.subjects && P.subjects.map) || {}, agg = {};
  for (const p of B.all.positions) {
    const s = map[p.prop] || 'Other', a = agg[s] || (agg[s] = { name: s, pnl: 0, staked: 0, open: 0, resolved: 0 });
    a.pnl += p.kelly.pnl; a.staked += p.kelly.cost; if (p.result == null) a.open++; else a.resolved++;
  }
  const subjects = Object.values(agg).map(a => ({ ...a, pnl: r2(a.pnl), staked: r2(a.staked) })).sort((x, y) => y.pnl - x.pnl).slice(0, 8);
  const days = new Map();
  for (const [ts, , k] of B.all.series) days.set(new Date(ts * 1000).toISOString().slice(0, 10), k);
  const history = [...days.keys()].sort().slice(-30).map(d => r2(days.get(d)));
  write('mabel.json', {
    at: iso(Date.now()), asof: iso(P.asof * 1000),
    paper: { ...book(B.all), staked: r2(B.all.kelly.staked) }, real: { ...book(B.real), staked: r2(B.real.kelly.staked) },
    history, books: subjects, url: 'https://adambraff.github.io/tools/mabel/#book',
  });
}

function crime(cityFile) {
  const C = require(path.join(ROOT, 'tools/crime-map/core.js'));
  const streets = JSON.parse(fs.readFileSync(path.join(ROOT, 'tools/crime-map/streets.json'), 'utf8'));
  const rows = JSON.parse(fs.readFileSync(cityFile, 'utf8'));
  if (!Array.isArray(rows) || !rows.length) throw new Error('no city rows');
  const r = C.analyze(rows, C.Geocoder(streets), { radius: 1, top: 20, half: 0.35 }), H = C.HOME;
  const counted = r.inRadius.filter(x => x.sev > 0), n = f => counted.filter(f).length;
  const day = s => String(s || '').slice(0, 10);
  const cut = (s, n) => { s = s.trim(); if (s.length <= n) return s; const i = s.lastIndexOf(' ', n); return (i > 0 ? s.slice(0, i) : s.slice(0, n)).replace(/[,\s]+$/, ''); };
  const place = s => { const p = C.prettyLoc(s).replace(/^0 block of /i, '').replace(/ block of /i, ' '); return p.length <= 14 ? p : cut(p.replace(/^\d+\s+/, ''), 14); };
  const offense = s => cut(String(s || '').replace(/ from /i, ', '), 20);
  write('crime.json', {
    at: iso(Date.now()), days: 7, within1: counted.length, within025: n(x => x.dist < 0.25), high: n(x => x.sev >= 7),
    bands: [n(x => x.dist < 0.25), n(x => x.dist >= 0.25 && x.dist < 0.5), n(x => x.dist >= 0.5)],
    newest: rows.map(x => day(x.arrest_date)).sort().pop(),
    top: r.ranked.slice(0, 8).map(x => ({
      offense: offense(x.offenses[0]), place: place(x.location), dist: r2(x.dist), date: day(x.date || x.arrest_date), high: x.sev >= 7,
      dx: r2((x.lon - H.lon) * Math.cos(H.lat * Math.PI / 180) * 69.17), dy: r2((x.lat - H.lat) * 69.0),
    })),
    url: 'https://adambraff.github.io/tools/crime-map/?days=7',
  });
}

function contest() {
  const dir = path.join(ROOT, 'tools/contest-tracker');
  const html = fs.readFileSync(path.join(dir, 'index.html'), 'utf8');
  const url = (html.match(/DATA_URL\s*=\s*['"]([^'"]+)['"]/) || [])[1] || '';
  const base = { at: iso(Date.now()), phase: 'countdown', deadline: DEADLINE, total: 0, resolved: 0, leader: '', leaderBrier: null, entries: null, next: [], ...LAST };
  if (!url || /2026/.test(url) || !fs.existsSync(path.join(dir, url))) return write('contest.json', base);
  const d = JSON.parse(fs.readFileSync(path.join(dir, url), 'utf8'));
  const props = d.propositions || [], done = p => p['Resolved outcome (blank, 0, 100)'] !== '' && p['Resolved outcome (blank, 0, 100)'] != null;
  const top = (d.leaderboardResolved || []).find(row => row[2] === '#1') || [];
  const next = props.filter(p => !done(p) && p['Expected resolution date'])
    .sort((a, b) => String(a['Expected resolution date']).localeCompare(String(b['Expected resolution date'])))
    .slice(0, 12).map(p => ({ title: String(p.Proposition).replace(/^\d+\.\s*/, '').replace(/\s*\[expected[^\]]*\]/i, '').slice(0, 28), date: String(p['Expected resolution date']).slice(0, 10) }));
  write('contest.json', {
    ...base, phase: 'live', total: props.length, resolved: props.filter(done).length,
    leader: String(top[0] || '').trim().slice(0, 18), leaderBrier: typeof top[1] === 'number' ? Math.round(top[1] * 1000) / 1000 : null,
    entries: (d.forecasters || []).filter(f => f['Timely submission'] === 1).length || null, next,
  });
}

let failed = false;
for (const [name, fn] of [['mabel', mabel], ['crime', () => crime(process.argv[2])], ['contest', contest]]) {
  try { fn(); } catch (e) { failed = true; console.error(name + ' failed: ' + e.message); }
}
process.exit(failed ? 1 : 0);
