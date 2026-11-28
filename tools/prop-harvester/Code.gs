// Prop Harvester: stores nominations in this Google Sheet.
// Deploy: Deploy > New deployment > Web app, Execute as: Me, Who has access: Anyone.
//
// POST (from the page): appends one nomination.
// GET: returns this year's nominated props (text only, no names or emails) so the
// page can show what's already been suggested. Type "hide" in a row's Status
// column to drop it from that public list.

const SHEET_NAME = 'Nominations';
const HEADERS = ['Submitted', 'Prop', 'Name', 'Email', 'Original draft', 'Coach verdict', 'Coach', 'Status', 'Notes'];
const MAX_PER_MINUTE = 20;

function sheet_() {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  let sh = ss.getSheetByName(SHEET_NAME);
  if (!sh) sh = ss.insertSheet(SHEET_NAME);
  if (sh.getLastRow() === 0) {
    sh.appendRow(HEADERS);
    sh.setFrozenRows(1);
    sh.getRange(1, 1, 1, HEADERS.length).setFontWeight('bold');
    sh.setColumnWidth(2, 420);
  }
  return sh;
}

function json_(obj) {
  return ContentService.createTextOutput(JSON.stringify(obj)).setMimeType(ContentService.MimeType.JSON);
}

function clean_(v, max) {
  // Strip control characters, and keep Sheets from treating text as a formula.
  let s = String(v == null ? '' : v).replace(/[\u0000-\u001f]+/g, ' ').trim().slice(0, max);
  if (/^[=+\-@]/.test(s)) s = "'" + s;
  return s;
}

function doPost(e) {
  let d;
  try { d = JSON.parse(e.postData.contents); } catch (err) { return json_({ ok: false, error: 'bad request' }); }
  if (d.website) return json_({ ok: true }); // honeypot field: only bots fill it in
  const prop = clean_(d.prop, 500);
  if (prop.length < 8) return json_({ ok: false, error: 'too short' });

  const cache = CacheService.getScriptCache();
  const key = 'n' + Math.floor(Date.now() / 60000);
  const n = Number(cache.get(key) || 0);
  if (n >= MAX_PER_MINUTE) return json_({ ok: false, error: 'busy' });
  cache.put(key, String(n + 1), 120);

  const lock = LockService.getScriptLock();
  lock.waitLock(10000);
  try {
    const sh = sheet_();
    sh.appendRow([
      new Date(), prop, clean_(d.name, 100), clean_(d.email, 200),
      clean_(d.draft, 500), clean_(d.verdict, 20), clean_(d.coach, 20), '', ''
    ]);
    return json_({ ok: true, count: sh.getLastRow() - 1 });
  } finally {
    lock.releaseLock();
  }
}

function doGet() {
  const sh = sheet_();
  const rows = sh.getLastRow() > 1 ? sh.getRange(2, 1, sh.getLastRow() - 1, 8).getValues() : [];
  const props = rows
    .filter(r => r[1] && String(r[7]).toLowerCase() !== 'hide')
    .map(r => String(r[1]).replace(/^'/, ''));
  return json_({ ok: true, props: props });
}
