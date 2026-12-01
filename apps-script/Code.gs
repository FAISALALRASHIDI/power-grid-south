/* POWER GRID INTELLIGENCE — Excel relay (Google Apps Script, runs as the owner).
   Lets signed-in users of the website read the owner's Book.xlsx (and the report chat add rows to it)
   without each employee granting Google Drive access.
   Deploy: Web app · Execute as: Me · Who has access: Anyone. */
var BOOK_ID = '19Uy75uOzFl-TwKU6p9zFfXMCvdB-tqE8AgLJ4iOwmRQ';
var PROJECT = 'power-grid-south';
var API_KEY = 'AIzaSyDHSESZ6il8zrKu2HpQSEuz5AgxKDwLTFM';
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
    if (r.getResponseCode() !== 200) return out({ error: 'not_allowed' });
    var f = JSON.parse(r.getContentText()).fields || {};
    var role = f.role && f.role.stringValue, disabled = f.disabled && f.disabled.booleanValue;
    if (disabled || !(role === 'admin' || role === 'editor' || role === 'viewer')) return out({ error: 'not_allowed' });
    // 3) the owner's Excel file
    var file = DriveApp.getFileById(BOOK_ID);
    var meta = { id: BOOK_ID, name: file.getName(), mimeType: file.getMimeType(), modifiedTime: file.getLastUpdated().toISOString() };
    if (body.op === 'meta') return out(meta);
    if (body.op === 'write') {
      if (!(role === 'admin' || role === 'editor')) return out({ error: 'not_allowed' });
      return out(writeRow(file, body.write || {}, uid));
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
    var last = sh.getLastRow(), row = 0, task = String(w.task).replace(/\s+/g, '');
    var start = Math.max(1, (w.headerRow || 1) + 1);
    if (last >= start) {
      var col = sh.getRange(start, w.taskCol, last - start + 1, 1).getDisplayValues();
      for (var i = 0; i < col.length; i++) if (String(col[i][0]).replace(/\s+/g, '') === task) { row = start + i; break; }
    }
    if (!row) row = Math.max(last, w.headerRow || 1) + 1;
    Object.keys(w.cells).forEach(function (c) { sh.getRange(row, +c).setValue(String(w.cells[c])); });
    SpreadsheetApp.flush();
    if (!isSheet) {
      var x = UrlFetchApp.fetch('https://www.googleapis.com/drive/v3/files/' + tmpId + '/export?mimeType=' + encodeURIComponent(XLSX), { headers: { Authorization: 'Bearer ' + tok } }).getBlob();
      UrlFetchApp.fetch('https://www.googleapis.com/upload/drive/v3/files/' + BOOK_ID + '?uploadType=media', {
        method: 'patch', contentType: XLSX, payload: x.getBytes(), headers: { Authorization: 'Bearer ' + tok } });
    }
    return { ok: true, row: row, by: uid };
  } finally {
    if (tmpId) try { DriveApp.getFileById(tmpId).setTrashed(true); } catch (e) {}
    lock.releaseLock();
  }
}

function doGet() { return out({ ok: true, app: 'POWER GRID INTELLIGENCE relay' }); }

function out(o) {
  return ContentService.createTextOutput(JSON.stringify(o)).setMimeType(ContentService.MimeType.JSON);
}
