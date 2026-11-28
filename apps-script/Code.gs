/* POWER GRID INTELLIGENCE — Excel relay (Google Apps Script, runs as the owner).
   Lets signed-in editors/admins of the website read the owner's Book.xlsx
   without each employee granting Google Drive access.
   Deploy: Web app · Execute as: Me · Who has access: Anyone. */
var BOOK_ID = '1WhGNR7MxeNbDCC1c2KCrzps0VoxcVw-e';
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

function doGet() { return out({ ok: true, app: 'POWER GRID INTELLIGENCE relay' }); }

function out(o) {
  return ContentService.createTextOutput(JSON.stringify(o)).setMimeType(ContentService.MimeType.JSON);
}
