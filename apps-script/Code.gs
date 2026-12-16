/* POWER GRID INTELLIGENCE — Excel relay (Google Apps Script, runs as the owner).
   Lets signed-in users of the website read the owner's Book.xlsx (and the report chat add rows to it)
   without each employee granting Google Drive access.
   Deploy: Web app · Execute as: Me · Who has access: Anyone. */
var BOOK_ID = '1_TCYEgDJp1HWDrjmh_cfPcu7_wjaFeMTgt_q0j49cjc'; // test copy (user, 07-12-2026); old Book: 19Uy75uOzFl-TwKU6p9zFfXMCvdB-tqE8AgLJ4iOwmRQ
var PROJECT = 'power-grid-south';
var API_KEY = 'AIzaSyDHSESZ6il8zrKu2HpQSEuz5AgxKDwLTFM';
var BK_FOLDER = 'POWER GRID INTELLIGENCE - Backups';
var XLSX = 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet';

function doPost(e) {
  try {
    var body = JSON.parse((e && e.postData && e.postData.contents) || '{}');
    if (!body.idToken) return out({ error: 'no_token' });
    // 1) verify the Firebase sign-in token and get the real user id
    var lk = UrlFetchApp.fetch('https://identitytoolkit.googleapis.com/v1/accounts:lookup?key=' + API_KEY, {
      method: 'post', contentType: 'application/json', payload: JSON.stringify({ idToken: body.idToken }), muteHttpExceptions: true });
    if (lk.getResponseCode() !== 200) return out({ error: 'bad_token' });
    var users = JSON.parse(lk.getContentText()).users || [];
    if (!users.length) return out({ error: 'bad_token' });
    var uid = users[0].localId;
    // 2) the user's role, read from the site database with the user's own token (security rules apply)
    var r = UrlFetchApp.fetch('https://firestore.googleapis.com/v1/projects/' + PROJECT + '/databases/(default)/documents/users/' + uid, {
      headers: { Authorization: 'Bearer ' + body.idToken }, muteHttpExceptions: true });
    if (r.getResponseCode() === 429) return out({ error: 'quota' });
    if (r.getResponseCode() !== 200) return out({ error: 'not_allowed' });
    var f = JSON.parse(r.getContentText()).fields || {};
    var role = f.role && f.role.stringValue, disabled = f.disabled && f.disabled.booleanValue;
    if (disabled || !(role === 'admin' || role === 'editor' || role === 'viewer')) return out({ error: 'not_allowed' });
    // Google Maps link -> coordinates (short maps.app.goo.gl links are followed here, the browser cannot) (user, 11-12-2026)
    if (body.op === 'resolve') return out(resolveMap(String(body.url || '')));
    // 3) the owner's Excel file
    var file = DriveApp.getFileById(BOOK_ID);
    var meta = { id: BOOK_ID, name: file.getName(), mimeType: file.getMimeType(), modifiedTime: file.getLastUpdated().toISOString() };
    if (body.op === 'meta') return out(meta);
    // header rows of every sheet (first 10 rows) — the site maps the columns from them instead of downloading the whole file (user, 16-12-2026)
    if (body.op === 'head') {
      if (file.getMimeType() !== MimeType.GOOGLE_SHEETS) return out({ error: 'needs_sheet' });
      return out({ sheets: SpreadsheetApp.openById(BOOK_ID).getSheets().map(function (s) {
        var lr = Math.min(10, Math.max(1, s.getLastRow())), lc = Math.max(1, s.getLastColumn());
        return { name: s.getName(), rows: s.getRange(1, 1, lr, lc).getDisplayValues() };
      }) });
    }
    if (body.op === 'write') {
      if (!(role === 'admin' || role === 'editor')) return out({ error: 'not_allowed' });
      return out(writeRow(file, body.write || {}, uid));
    }
    if (body.op === 'backup') {
      if (role !== 'admin') return out({ error: 'not_allowed' });
      return out(saveBackup(body.backup || {}, uid));
    }
    if (body.op === 'close') {
      if (!(role === 'admin' || role === 'editor')) return out({ error: 'not_allowed' });
      return out(closeRow(file, body.close || {}, uid));
    }
    var blob;
    if (file.getMimeType() === MimeType.GOOGLE_SHEETS) {
      blob = UrlFetchApp.fetch('https://www.googleapis.com/drive/v3/files/' + BOOK_ID + '/export?mimeType=' + encodeURIComponent(XLSX), {
        headers: { Authorization: 'Bearer ' + ScriptApp.getOAuthToken() } }).getBlob();
    } else {
      blob = file.getBlob();
    }
    meta.content = Utilities.base64Encode(blob.getBytes());
    return out(meta);
  } catch (err) {
    return out({ error: 'server', message: String(err) });
  }
}

// Report chat → Excel: put the given cells into one row of one sheet (update the row of the same task, or append).
// The xlsx is converted to a temporary Google Sheet, edited, exported back to xlsx and saved as a new version of the
// same Drive file (Drive keeps the previous versions). One writer at a time.
function writeRow(file, w, uid) {
  if (!w.sheet || !w.task || !w.cells || !w.taskCol) return { error: 'bad_request' };
  var lock = LockService.getScriptLock();
  if (!lock.tryLock(30000)) return { error: 'busy', message: 'الملف مشغول، حاول بعد لحظات' };
  var tmpId = null;
  try {
    var tok = ScriptApp.getOAuthToken(), isSheet = file.getMimeType() === MimeType.GOOGLE_SHEETS, ssId = BOOK_ID;
    if (!isSheet) {
      var cp = UrlFetchApp.fetch('https://www.googleapis.com/drive/v3/files/' + BOOK_ID + '/copy', {
        method: 'post', contentType: 'application/json', headers: { Authorization: 'Bearer ' + tok },
        payload: JSON.stringify({ name: 'pgi-tmp-' + Date.now(), mimeType: MimeType.GOOGLE_SHEETS }) });
      tmpId = ssId = JSON.parse(cp.getContentText()).id;
    }
    var sh = SpreadsheetApp.openById(ssId).getSheetByName(w.sheet);
    if (!sh) return { error: 'no_sheet', message: w.sheet };
    var last = sh.getLastRow(), row = 0, task = String(w.task).replace(/\s+/g, ''), hr = w.headerRow || 1, lastTask = hr;
    var start = Math.max(1, hr + 1);
    if (last >= start) {
      var col = sh.getRange(start, w.taskCol, last - start + 1, 1).getDisplayValues();
      for (var i = 0; i < col.length; i++) {
        var v = String(col[i][0]).replace(/\s+/g, '');
        if (v) lastTask = start + i;
        if (v === task) { row = start + i; break; }
      }
    }
    var fresh = !row;
    // an edit in the program only updates a fault already in the file, never adds it back (user, 16-12-2026)
    if (fresh && w.onlyUpdate) return { error: 'not_found', message: 'العطل غير موجود في ملف Excel' };
    // a new fault goes right under the last fault, never after a gap (user, 09-12-2026):
    // reuse the next row when it is empty apart from the «م» number, otherwise insert a row there
    var lcAll = sh.getLastColumn(), hdr = sh.getRange(hr, 1, 1, lcAll).getDisplayValues()[0], mCol = 0;
    for (var h = 0; h < hdr.length; h++) if (String(hdr[h]).replace(/\s+/g, '') === 'م') { mCol = h + 1; break; }
    if (!row) {
      row = lastTask + 1;
      if (row <= last) {
        var vals = sh.getRange(row, 1, 1, lcAll).getDisplayValues()[0], busy = false;
        for (var k = 0; k < vals.length; k++) if (k + 1 !== mCol && String(vals[k]).trim()) { busy = true; break; }
        if (busy) sh.insertRowAfter(lastTask);
      }
      if (mCol && row - 1 > hr) { var pm = parseInt(sh.getRange(row - 1, mCol).getDisplayValue(), 10); if (!isNaN(pm)) sh.getRange(row, mCol).setValue(pm + 1); }
    }
    if (fresh && row - 1 > hr) { // a new row looks like the rows above it (font, borders, alignment — user, 02-12-2026)
      var lc = sh.getLastColumn();
      sh.getRange(row - 1, 1, 1, lc).copyTo(sh.getRange(row, 1, 1, lc), SpreadsheetApp.CopyPasteType.PASTE_FORMAT, false);
      sh.setRowHeight(row, sh.getRowHeight(row - 1));
    }
    Object.keys(w.cells).forEach(function (c) { sh.getRange(row, +c).setValue(String(w.cells[c])); });
    SpreadsheetApp.flush();
    if (!isSheet) {
      var x = UrlFetchApp.fetch('https://www.googleapis.com/drive/v3/files/' + tmpId + '/export?mimeType=' + encodeURIComponent(XLSX), { headers: { Authorization: 'Bearer ' + tok } }).getBlob();
      UrlFetchApp.fetch('https://www.googleapis.com/upload/drive/v3/files/' + BOOK_ID + '?uploadType=media', {
        method: 'patch', contentType: XLSX, payload: x.getBytes(), headers: { Authorization: 'Bearer ' + tok } });
    }
    return { ok: true, row: row, fresh: fresh, by: uid };
  } finally {
    if (tmpId) try { DriveApp.getFileById(tmpId).setTrashed(true); } catch (e) {}
    lock.releaseLock();
  }
}

// «إقفال العطل»: move the fault's row from its sheet (المنخفض / المتوسط) to the closed sheet (مقفلة المنخفض / مقفلة المتوسط),
// created on first use exactly like the source sheet (same columns, header and widths — user, 02-12-2026). Google Sheets only. One writer at a time.
function closeRow(file, c, uid) {
  if (!c.sheet || !c.task || !c.taskCol || !c.closedSheet) return { error: 'bad_request' };
  if (file.getMimeType() !== MimeType.GOOGLE_SHEETS) return { error: 'needs_sheet', message: 'الإقفال يحتاج ملف Google Sheet' };
  var lock = LockService.getScriptLock();
  if (!lock.tryLock(30000)) return { error: 'busy', message: 'الملف مشغول، حاول بعد لحظات' };
  try {
    var ss = SpreadsheetApp.openById(BOOK_ID), sh = ss.getSheetByName(c.sheet);
    if (!sh) return { error: 'no_sheet', message: c.sheet };
    var hr = Math.max(1, c.headerRow || 1), last = sh.getLastRow(), lastCol = sh.getLastColumn(), row = 0, task = String(c.task).replace(/\s+/g, '');
    if (last > hr) {
      var col = sh.getRange(hr + 1, c.taskCol, last - hr, 1).getDisplayValues();
      for (var i = 0; i < col.length; i++) if (String(col[i][0]).replace(/\s+/g, '') === task) { row = hr + 1 + i; break; }
    }
    if (!row) return { ok: true, notFound: true };
    if (c.note && c.noteCol) { // optional «المواد» typed at closing replaces الملاحظات (user, 02-12-2026); empty = keep as is
      sh.getRange(row, c.noteCol).setValue(String(c.note));
    }
    var dst = ss.getSheetByName(c.closedSheet);
    if (!dst) {
      dst = ss.insertSheet(c.closedSheet, ss.getNumSheets());
      dst.setRightToLeft(sh.isRightToLeft());
      sh.getRange(hr, 1, 1, lastCol).copyTo(dst.getRange(1, 1));
      for (var w = 1; w <= lastCol; w++) dst.setColumnWidth(w, sh.getColumnWidth(w));
      dst.setRowHeight(1, sh.getRowHeight(hr));
    }
    var dRow = dst.getLastRow() + 1;
    sh.getRange(row, 1, 1, lastCol).copyTo(dst.getRange(dRow, 1));
    dst.setRowHeight(dRow, sh.getRowHeight(row));
    var seqCol = String(sh.getRange(hr, 1).getDisplayValue()).trim() === 'م'; // «م» column: keep 1, 2, 3… (user, 02-12-2026)
    if (seqCol) dst.getRange(dRow, 1).setValue(dRow - 1);
    sh.deleteRow(row);
    if (seqCol && sh.getLastRow() > hr) { // renumber the remaining pre-numbered rows so no gap is left
      var a = sh.getRange(hr + 1, 1, sh.getLastRow() - hr, 1), av = a.getValues(), n = 0;
      for (var q = 0; q < av.length; q++) if (av[q][0] !== '' && !isNaN(+av[q][0])) av[q][0] = ++n;
      a.setValues(av);
    }
    SpreadsheetApp.flush();
    return { ok: true, from: row, to: dRow, by: uid };
  } finally {
    lock.releaseLock();
  }
}

// Daily backup: the site sends the full backup JSON, saved as a new file in the owner's Drive folder
// «POWER GRID INTELLIGENCE - Backups» (created on first use). Nothing is ever deleted.
function saveBackup(bk, uid) {
  if (!bk.name || !bk.content || !/^pgi-backup-[\w-]+\.json$/.test(bk.name)) return { error: 'bad_request' };
  var it = DriveApp.getFoldersByName(BK_FOLDER), folder = it.hasNext() ? it.next() : DriveApp.createFolder(BK_FOLDER);
  var f = folder.createFile(bk.name, String(bk.content), 'application/json');
  return { ok: true, fileId: f.getId(), name: f.getName(), size: f.getSize(), by: uid };
}

function doGet() { return out({ ok: true, app: 'POWER GRID INTELLIGENCE relay' }); }

function out(o) {
  return ContentService.createTextOutput(JSON.stringify(o)).setMimeType(ContentService.MimeType.JSON);
}

/* ---------- Google Maps link -> {lat,lng} ---------- */
function mapLL(u) {
  try { u = decodeURIComponent(String(u || '')); } catch (x) { u = String(u || ''); }
  var m = u.match(/!3d(-?\d+(?:\.\d+)?)!4d(-?\d+(?:\.\d+)?)/) ||
          u.match(/[?&](?:q|query|ll|destination|center)=(-?\d+(?:\.\d+)?)\s*,\s*\+?(-?\d+(?:\.\d+)?)/) ||
          u.match(/\/place\/(-?\d+(?:\.\d+)?)\s*,\s*\+?(-?\d+(?:\.\d+)?)/) ||
          u.match(/@(-?\d+(?:\.\d+)?),(-?\d+(?:\.\d+)?)/);
  if (!m) return null;
  var la = +m[1], ln = +m[2];
  return (isFinite(la) && isFinite(ln) && Math.abs(la) <= 90 && Math.abs(ln) <= 180) ? [la, ln] : null;
}
function resolveMap(url) {
  if (!/^https:\/\/(maps\.app\.goo\.gl|goo\.gl\/maps|(www\.)?google\.[a-z.]+\/maps|maps\.google\.[a-z.]+)/i.test(url)) return { error: 'bad_url' };
  var u = url, ll = mapLL(u);
  for (var i = 0; i < 6 && !ll; i++) {
    var r = UrlFetchApp.fetch(u, { followRedirects: false, muteHttpExceptions: true, headers: { 'User-Agent': 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X)' } });
    var h = r.getAllHeaders(), loc = h.Location || h.location;
    if (loc) { u = /^https?:/i.test(loc) ? loc : 'https://' + u.split('/')[2] + loc; ll = mapLL(u); continue; }
    var t = r.getContentText() || '';
    var a = t.match(/!3d(-?\d+\.\d+)!4d(-?\d+\.\d+)/);
    if (a) { ll = [+a[1], +a[2]]; break; }
    var b = t.match(/APP_INITIALIZATION_STATE=\[\[\[-?[\d.]+,(-?\d+\.\d+),(-?\d+\.\d+)\]/);
    if (b) { ll = [+b[2], +b[1]]; break; }
    break;
  }
  return ll ? { lat: ll[0], lng: ll[1] } : { error: 'no_coords' };
}
