/* POWER GRID INTELLIGENCE — website adapter.
   The program was written for Claude's artifact runtime (window.claude.use('db'|'user'|'mcp'|'downloads'|'assets')).
   This file provides the same interface on top of Firebase (Auth + Firestore) and Google Drive,
   so the program code stays the same in both places. */
(function(){
'use strict';
var CFG={apiKey:'AIzaSyDHSESZ6il8zrKu2HpQSEuz5AgxKDwLTFM',authDomain:'power-grid-south.firebaseapp.com',projectId:'power-grid-south',storageBucket:'power-grid-south.firebasestorage.app',messagingSenderId:'724350222182',appId:'1:724350222182:web:dd7d20db51a82de65e92a7'};
var OWNER='pak1078782875@gmail.com';
var ROLES={admin:'مدير',editor:'محرر',viewer:'مشاهد'};
var app=firebase.initializeApp(CFG);
var auth=firebase.auth(),fs=firebase.firestore();
try{fs.settings({ignoreUndefinedProperties:true,merge:true})}catch(e){}
var me=null,prof=null,readyRes,ready=new Promise(function(r){readyRes=r});
function esc(s){return String(s==null?'':s).replace(/[&<>"']/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]})}

/* ---------- styles for login, users manager, account chip ---------- */
var css=document.createElement('style');
css.textContent=
'#pgiLogin{position:fixed;inset:0;z-index:99999;background:#090d12;color:#e6edf5;display:flex;align-items:center;justify-content:center;padding:16px;font-family:"IBM Plex Sans Arabic",Tahoma,sans-serif;direction:rtl}'+
'#pgiLogin .bx{width:100%;max-width:380px;background:#111821;border:1px solid #223041;border-radius:14px;padding:26px 22px;box-shadow:0 10px 40px rgba(0,0,0,.5)}'+
'#pgiLogin h1{margin:0 0 4px;font-size:20px;letter-spacing:.5px}#pgiLogin .s{color:#8a9bb0;font-size:13px;margin:0 0 18px}'+
'#pgiLogin label{display:block;font-size:13px;color:#8a9bb0;margin:12px 0 5px}#pgiLogin input{width:100%;box-sizing:border-box;background:#0d131a;border:1px solid #2e4056;border-radius:8px;color:#e6edf5;padding:11px 12px;font:inherit;font-size:15px}'+
'#pgiLogin input:focus{outline:2px solid #2d8cff;border-color:transparent}'+
'#pgiLogin button{width:100%;margin-top:16px;border:0;border-radius:8px;padding:12px;font:inherit;font-weight:600;font-size:15px;cursor:pointer;background:#2d8cff;color:#fff}'+
'#pgiLogin button.g{background:#fff;color:#202124;display:flex;align-items:center;justify-content:center;gap:10px}'+
'#pgiLogin button.l{background:none;color:#8a9bb0;font-weight:400;font-size:13px;margin-top:10px;padding:6px}'+
'#pgiLogin .or{display:flex;align-items:center;gap:10px;color:#56677c;font-size:12px;margin:16px 0 0}#pgiLogin .or:before,#pgiLogin .or:after{content:"";flex:1;height:1px;background:#223041}'+
'#pgiLogin .msg{margin-top:12px;font-size:13px;line-height:1.6;min-height:1em}#pgiLogin .msg.bad{color:#ff7b84}#pgiLogin .msg.ok{color:#3ddc97}'+
'#pgiChip{position:fixed;left:12px;bottom:12px;z-index:9000;background:#111821;border:1px solid #2e4056;color:#c9d6e3;border-radius:20px;padding:6px 12px;font:12px "IBM Plex Sans Arabic",Tahoma,sans-serif;direction:rtl;display:flex;gap:8px;align-items:center}'+
'#pgiChip button{background:none;border:0;color:#2d8cff;font:inherit;cursor:pointer;padding:0}'+
'.pgiU input,.pgiU select{background:#0d131a;border:1px solid #2e4056;border-radius:6px;color:#e6edf5;padding:7px 9px;font:inherit}'+
'.pgiU .row{display:flex;flex-wrap:wrap;gap:8px;align-items:flex-end;padding:12px 16px}.pgiU .row label{display:flex;flex-direction:column;gap:4px;font-size:12px;color:#8a9bb0}'+
'.pgiU .note{padding:0 16px 12px;font-size:13px;color:#8a9bb0;line-height:1.7}.pgiU .pw{font-family:"IBM Plex Mono",monospace;background:#0d131a;border:1px dashed #2d8cff;padding:2px 8px;border-radius:5px;user-select:all}';
document.head.appendChild(css);

/* ---------- login screen ---------- */
var LG=null;
function gIcon(){return '<svg width="18" height="18" viewBox="0 0 48 48"><path fill="#EA4335" d="M24 9.5c3.5 0 6.6 1.2 9.1 3.6l6.8-6.8C35.8 2.4 30.3 0 24 0 14.6 0 6.6 5.4 2.7 13.3l7.9 6.2C12.5 13.6 17.8 9.5 24 9.5z"/><path fill="#4285F4" d="M46.1 24.5c0-1.6-.1-3.1-.4-4.5H24v9h12.4c-.5 2.9-2.2 5.3-4.6 6.9l7.4 5.8c4.3-4 6.9-9.9 6.9-17.2z"/><path fill="#FBBC05" d="M10.6 28.5c-.5-1.4-.8-2.9-.8-4.5s.3-3.1.8-4.5l-7.9-6.2C1 16.6 0 20.2 0 24s1 7.4 2.7 10.7l7.9-6.2z"/><path fill="#34A853" d="M24 48c6.5 0 11.9-2.1 15.9-5.8l-7.4-5.8c-2.1 1.4-4.8 2.3-8.5 2.3-6.2 0-11.5-4.1-13.4-9.9l-7.9 6.2C6.6 42.6 14.6 48 24 48z"/></svg>'}
function showLogin(msg,bad,signedOutOnly){
 if(!document.body){document.addEventListener('DOMContentLoaded',function(){showLogin(msg,bad,signedOutOnly)});return}
 if(!LG){LG=document.createElement('div');LG.id='pgiLogin';document.body.appendChild(LG)}
 LG.style.display='flex';
 if(signedOutOnly){
  LG.innerHTML='<div class="bx"><h1>POWER GRID INTELLIGENCE</h1><p class="s">نظام أعطال الشبكة — الجنوب</p><div class="msg '+(bad?'bad':'ok')+'">'+msg+'</div><button id="lgOut">تسجيل الخروج</button></div>';
  LG.querySelector('#lgOut').onclick=function(){auth.signOut()};return;
 }
 LG.innerHTML='<div class="bx"><h1>POWER GRID INTELLIGENCE</h1><p class="s">نظام أعطال الشبكة — الجنوب · تسجيل الدخول</p>'+
 '<form id="lgF" autocomplete="on"><label for="lgE">البريد الإلكتروني</label><input id="lgE" type="email" autocomplete="username" required dir="ltr">'+
 '<label for="lgP">كلمة المرور</label><input id="lgP" type="password" autocomplete="current-password" required dir="ltr">'+
 '<button type="submit">دخول</button></form>'+
 '<div class="or">أو</div><button class="g" id="lgG" type="button">'+gIcon()+'الدخول بحساب Google</button>'+
 '<button class="l" id="lgR" type="button">نسيت كلمة المرور</button><div class="msg '+(bad?'bad':'ok')+'" id="lgM">'+(msg||'')+'</div></div>';
 var M=LG.querySelector('#lgM');
 LG.querySelector('#lgF').onsubmit=function(e){e.preventDefault();M.className='msg';M.textContent='جارٍ الدخول…';
  auth.signInWithEmailAndPassword(LG.querySelector('#lgE').value.trim(),LG.querySelector('#lgP').value).catch(function(x){M.className='msg bad';M.textContent=authErr(x)})};
 LG.querySelector('#lgG').onclick=function(){M.className='msg';M.textContent='';var p=new firebase.auth.GoogleAuthProvider();p.setCustomParameters({prompt:'select_account'});
  auth.signInWithPopup(p).catch(function(x){M.className='msg bad';M.textContent=authErr(x)})};
 LG.querySelector('#lgR').onclick=function(){var em=LG.querySelector('#lgE').value.trim();if(!em){M.className='msg bad';M.textContent='اكتب بريدك أولاً ثم اضغط «نسيت كلمة المرور».';return}
  auth.sendPasswordResetEmail(em).then(function(){M.className='msg ok';M.textContent='أُرسل رابط تعيين كلمة المرور إلى بريدك.'}).catch(function(x){M.className='msg bad';M.textContent=authErr(x)})};
}
function authErr(x){var c=(x&&x.code)||'';
 if(/invalid-credential|wrong-password|user-not-found|invalid-login/.test(c))return 'البريد أو كلمة المرور غير صحيحة.';
 if(/too-many-requests/.test(c))return 'محاولات كثيرة. انتظر قليلاً ثم حاول.';
 if(/popup-closed|cancelled-popup/.test(c))return 'أُغلقت نافذة Google قبل إكمال الدخول.';
 if(/popup-blocked/.test(c))return 'المتصفح منع نافذة Google. اسمح بالنوافذ المنبثقة لهذا الموقع.';
 if(/network/.test(c))return 'لا يوجد اتصال بالإنترنت.';
 if(/invalid-email/.test(c))return 'صيغة البريد غير صحيحة.';
 if(/unauthorized-domain/.test(c))return 'هذا الرابط غير مسموح في إعدادات Firebase.';
 return 'تعذّر الدخول: '+(x&&x.message||c);}

function chip(){if(!document.body){document.addEventListener('DOMContentLoaded',chip);return}var c=document.getElementById('pgiChip');if(!c){c=document.createElement('div');c.id='pgiChip';document.body.appendChild(c)}
 c.innerHTML='<span>'+esc(prof.name||me.email)+' · '+ROLES[prof.role]+'</span><button id="pgiOut">خروج</button>';
 c.querySelector('#pgiOut').onclick=function(){auth.signOut().then(function(){location.reload()})}}

var started=false;
auth.onAuthStateChanged(async function(u){
 if(!u){me=null;prof=null;if(started){location.reload();return}showLogin();return}
 me=u;
 try{
  var ref=fs.collection('users').doc(u.uid),s=await ref.get();
  if(!s.exists&&String(u.email).toLowerCase()===OWNER&&u.emailVerified){
   await ref.set({email:u.email,name:u.displayName||'المالك',role:'admin',createdAt:new Date().toISOString()});s=await ref.get()}
  if(!s.exists&&u.emailVerified){
   try{var iv=await fs.collection('invites').doc(String(u.email).toLowerCase()).get();
    if(iv.exists){var d=iv.data();await ref.set({email:String(u.email).toLowerCase(),name:d.name||u.displayName||u.email,role:d.role,createdAt:new Date().toISOString(),invited:true});s=await ref.get()}}catch(e){}}
  if(!s.exists){showLogin('حسابك ('+esc(u.email)+') غير مفعّل في النظام بعد. اطلب من المدير إضافتك ثم ادخل مرة أخرى.',true,true);return}
  prof=s.data();
  if(prof.disabled){showLogin('هذا الحساب موقوف. تواصل مع المدير.',true,true);return}
  if(!ROLES[prof.role])prof.role='viewer';
  if(!prof.email||prof.email!==u.email){ref.update({email:u.email,lastLogin:new Date().toISOString()}).catch(function(){})}
  else ref.update({lastLogin:new Date().toISOString()}).catch(function(){});
 }catch(e){showLogin('تعذّر قراءة صلاحيات حسابك: '+esc(e.message||e.code),true,true);return}
 if(LG)LG.style.display='none';
 if(RELAY.indexOf('https://')===0){try{if(!localStorage.getItem('pgi_drv'))localStorage.setItem('pgi_drv',JSON.stringify({id:'relay',name:'Book.xlsx'}))}catch(e){}}
 started=true;chip();readyRes();
});

/* ---------- Drive (replaces Claude's Google Drive connector) ---------- */
var drvApp=null,TOKK='pgi_gtok2';
function savedTok(){try{var t=JSON.parse(sessionStorage.getItem(TOKK)||'null');if(t&&t.exp>Date.now()+60000)return t.tok}catch(e){}return null}
async function driveToken(){
 var t=savedTok();if(t)return t;
 if(!drvApp)drvApp=firebase.initializeApp(CFG,'drive');
 var p=new firebase.auth.GoogleAuthProvider();p.addScope('https://www.googleapis.com/auth/drive.file');
 p.setCustomParameters({login_hint:me&&me.email||'',prompt:'select_account'});
 var r;try{r=await drvApp.auth().signInWithPopup(p)}catch(x){throw {code:'consent_required',message:authErr(x)}}
 var tok=r.credential&&r.credential.accessToken;drvApp.auth().signOut().catch(function(){});
 if(!tok)throw {code:'consent_required'};
 try{sessionStorage.setItem(TOKK,JSON.stringify({tok:tok,exp:Date.now()+50*60000}))}catch(e){}
 return tok}
async function driveApi(path,opt){var tok=await driveToken();
 var r=await fetch('https://www.googleapis.com/drive/v3/'+path,{headers:{Authorization:'Bearer '+tok}});
 if(r.status===401){try{sessionStorage.removeItem(TOKK)}catch(e){}throw {code:'needs_reauth'}}
 if(!r.ok){var t='';try{t=(await r.json()).error.message}catch(e){}throw {code:r.status===404?'not_found':'tool_error',status:r.status,message:'Drive '+r.status+' '+t}}
 return opt&&opt.raw?r:r.json()}

/* Google file picker: the site only ever sees the file the user picks (drive.file scope, no Google warning) */
var XL='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet';
function loadScript(src){return new Promise(function(res,rej){var s=document.createElement('script');s.src=src;s.onload=res;s.onerror=function(){rej({code:'tool_error',message:'تعذّر تحميل نافذة اختيار الملف'})};document.head.appendChild(s)})}
var pickerReady=null;
function loadPicker(){return pickerReady||(pickerReady=(window.gapi?Promise.resolve():loadScript('https://apis.google.com/js/api.js')).then(function(){return new Promise(function(res){window.gapi.load('picker',{callback:res})})}))}
async function pickFile(query){
 var tok=await driveToken();await loadPicker();
 return new Promise(function(res,rej){
  var view=new google.picker.DocsView(google.picker.ViewId.DOCS).setMimeTypes(XL+',application/vnd.google-apps.spreadsheet').setMode(google.picker.DocsViewMode.LIST);
  if(query)view.setQuery(String(query));
  var pk=new google.picker.PickerBuilder().addView(view).setOAuthToken(tok).setDeveloperKey(CFG.apiKey).setAppId('724350222182')
   .setLocale('ar').setTitle('اختر ملف Excel (Book.xlsx)')
   .setCallback(function(d){var A=google.picker.Action;
    if(d.action===A.PICKED){var f=d.docs[0];var o={id:f.id,title:f.name,name:f.name,mimeType:f.mimeType,modifiedTime:f.lastEditedUtc?new Date(f.lastEditedUtc).toISOString():''};
     try{localStorage.setItem('pgi_drv',JSON.stringify({id:o.id,name:o.name}))}catch(e){}res(o)}
    else if(d.action===A.CANCEL)rej({code:'tool_error',message:'لم يتم اختيار ملف'})}).build();
  pk.setVisible(true)})}
var pcss=document.createElement('style');pcss.textContent='.picker-dialog-bg{z-index:100000!important}.picker-dialog{z-index:100001!important}';document.head.appendChild(pcss);
function b64(buf){var a=new Uint8Array(buf),s='',CH=0x8000;for(var i=0;i<a.length;i+=CH)s+=String.fromCharCode.apply(null,a.subarray(i,i+CH));return btoa(s)}
/* Excel relay (Apps Script in the owner's account): editors read the owner's Book.xlsx with no Google window */
var RELAY='https://script.google.com/macros/s/AKfycbxheiucmq2v4TPtMvVsa9xjxm5OefeFVHv23WCyvXharAqUBedRbaj8S6UPPiLm91M3/exec';
async function relay(op,extra){
 var tok=await me.getIdToken();
 var r=await fetch(RELAY,{method:'POST',headers:{'Content-Type':'text/plain;charset=utf-8'},body:JSON.stringify(Object.assign({op:op,idToken:tok},extra||{}))});
 if(!r.ok)throw {code:'tool_error',message:'الوسيط '+r.status};
 var j=await r.json();
 if(j.error==='quota')throw {code:'tool_error',message:'انتهت حصة قاعدة البيانات المجانية لهذا اليوم — تتجدد الساعة 11:00 صباحاً بتوقيت السعودية.'};
 if(j.error==='not_allowed')throw {code:'tool_error',message:'حسابك غير مفعّل أو معطّل — تواصل مع المدير.'};
 if(j.error)throw {code:'tool_error',message:'الوسيط: '+j.error+(j.message?' — '+j.message:'')};
 return j}
// report chat → Excel: the program computes the cells, the relay writes them into the owner's Book file
window.pgiExcelWrite=async function(w){if(RELAY.indexOf('https://')!==0)throw new Error('الكتابة في Excel غير مفعّلة');try{return await relay('write',{write:w})}catch(e){throw new Error((e&&e.message)||'تعذّرت الكتابة')}};
window.pgiExcelHead=async function(){if(RELAY.indexOf('https://')!==0)return null;return await relay('head')}; // header rows only (fast write/close, user 16-12-2026)
window.pgiExcelClose=async function(c){if(RELAY.indexOf('https://')!==0)throw new Error('الإقفال في Excel غير مفعّل');try{return await relay('close',{close:c})}catch(e){throw new Error((e&&e.message)||'تعذّر الإقفال')}};
window.pgiMapResolve=async function(url){if(RELAY.indexOf('https://')!==0)throw new Error('الوسيط غير مفعّل');return await relay('resolve',{url:url})}; // Google Maps link -> {lat,lng}
window.pgiDriveBackup=async function(name,content){if(RELAY.indexOf('https://')!==0)throw new Error('الحفظ على Drive غير مفعّل');return await relay('backup',{backup:{name:name,content:content}})};
var MCP={callTool:async function(server,tool,input){
 input=input||{};
 if(RELAY.indexOf('https://')===0){
  if(tool==='search_files'){var m1=await relay('meta');try{localStorage.setItem('pgi_drv',JSON.stringify({id:m1.id,name:m1.name}))}catch(e){}
   return {payload:{files:[{id:m1.id,title:m1.name,name:m1.name,mimeType:m1.mimeType,modifiedTime:m1.modifiedTime}]}}}
  if(tool==='get_file_metadata'){var m2=await relay('meta');return {payload:{id:m2.id,title:m2.name,mimeType:m2.mimeType,modifiedTime:m2.modifiedTime}}}
  if(tool==='download_file_content'){var m3=await relay('get');return {payload:{content:m3.content}}}
 }
 if(tool==='search_files'){
  var q=String(input.query||'').replace(/\btitle\b/g,'name');
  var j=await driveApi('files?q='+encodeURIComponent(q)+'&orderBy='+encodeURIComponent(input.orderBy||'modifiedTime desc')+'&pageSize='+(input.pageSize||10)+'&fields=files(id,name,mimeType,modifiedTime,size)&supportsAllDrives=true&includeItemsFromAllDrives=true');
  var L=(j.files||[]).map(function(f){return {id:f.id,title:f.name,name:f.name,mimeType:f.mimeType,modifiedTime:f.modifiedTime,fileSize:f.size}});
  if(!L.length){var m0=/contains '([^']*)'/.exec(String(input.query||''));L=[await pickFile(m0?m0[1]:'Book')]}
  return {payload:{files:L}}}
 if(tool==='get_file_metadata'){
  var m=await driveApi('files/'+encodeURIComponent(input.fileId)+'?fields=id,name,mimeType,modifiedTime,size&supportsAllDrives=true');
  return {payload:{id:m.id,title:m.name,mimeType:m.mimeType,modifiedTime:m.modifiedTime,fileSize:m.size}}}
 if(tool==='download_file_content'){
  var md;try{md=await driveApi('files/'+encodeURIComponent(input.fileId)+'?fields=mimeType&supportsAllDrives=true')}
  catch(x){if(x&&x.code==='not_found'){var pf=await pickFile('Book');input=Object.assign({},input,{fileId:pf.id});md={mimeType:pf.mimeType}}else throw x}
  var path=/^application\/vnd\.google-apps\./.test(md.mimeType)?'files/'+encodeURIComponent(input.fileId)+'/export?mimeType='+encodeURIComponent(input.exportMimeType||'text/plain'):'files/'+encodeURIComponent(input.fileId)+'?alt=media&supportsAllDrives=true';
  var r=await driveApi(path,{raw:true});return {payload:{content:b64(await r.arrayBuffer())}}}
 throw {code:'not_in_manifest'}}};

/* ---------- downloads ---------- */
var DLS={save:async function(o){var d=o.data,blob=d instanceof Blob?d:new Blob([d],{type:o.type||(/\.json$/i.test(o.filename)?'application/json':'text/plain;charset=utf-8')});
 var a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download=o.filename||'file';document.body.appendChild(a);a.click();setTimeout(function(){URL.revokeObjectURL(a.href);a.remove()},2000);return {ok:true}}};

/* ---------- user ---------- */
var NM={};
var USER={
 id:async function(){return me.uid},
 canEdit:async function(){return prof.role==='admin'},
 isOwner:function(){return String(me.email).toLowerCase()===OWNER},
 can:async function(p){return p==='data.write'?prof.role!=='viewer':prof.role==='admin'},
 profiles:async function(ids){var out={};await Promise.all(ids.map(async function(i){
  if(NM[i]==null){try{var s=await fs.collection('users').doc(i).get();NM[i]=s.exists?(s.data().name||s.data().email||'مستخدم'):'مستخدم'}catch(e){NM[i]='مستخدم'}}
  out[i]={name:NM[i]}}));return out}};

window.claude={use:async function(n){await ready;
 if(n==='db')return fs;if(n==='user')return USER;if(n==='mcp')return MCP;if(n==='downloads')return DLS;
 return null}};


/* ---------- station reference (GIS) kept in Firestore, not as a public file ---------- */
var _fetch=window.fetch.bind(window);
async function refFromDb(){await ready;var s=await fs.collection('ref').where('kind','==','stations').get();
 if(s.empty)return null;var parts=s.docs.map(function(d){return d.data()}).sort(function(a,b){return a.part-b.part});
 if(parts.length!==parts[0].parts)return null;return parts.map(function(p){return p.json}).join('')}
window.fetch=function(u,o){
 if(String(u)==='stations-ref.json'){return refFromDb().then(function(t){
  if(t==null)return new Response('',{status:404});return new Response(t,{status:200,headers:{'Content-Type':'application/json'}})})}
 return _fetch(u,o)};
async function uploadRef(file,out0){var out={set textContent(v){RMSG=v;var e=document.getElementById('uRefM');if(e)e.textContent=v}};
 var t=await file.text(),j;try{j=JSON.parse(t)}catch(e){out.textContent='الملف ليس JSON صالحاً.';return}
 if(!j||!j.s||typeof j.s!=='object'){out.textContent='هذا ليس ملف دليل المحطات (stations-ref.json).';return}
 var CH=700000,n=Math.ceil(t.length/CH),old=await fs.collection('ref').where('kind','==','stations').get();
 for(var i=0;i<n;i++){out.textContent='جارٍ الرفع… '+(i+1)+' / '+n;
  await fs.collection('ref').doc('stations_'+i).set({kind:'stations',part:i,parts:n,json:t.slice(i*CH,(i+1)*CH),count:j.count||Object.keys(j.s).length,at:new Date().toISOString(),by:me.uid})}
 for(var k=0;k<old.docs.length;k++){var d=old.docs[k];if(+d.data().part>=n)await d.ref.delete()}
 out.textContent='تم رفع دليل المحطات: '+(j.count||Object.keys(j.s).length).toLocaleString('en')+' محطة. حدّث الصفحة.'}

/* ---------- users manager (replaces Claude's share menu) ---------- */
var secApp=null,UMSG='',RMSG='';
function genPw(){var c='ABCDEFGHJKMNPQRSTUVWXYZabcdefghjkmnpqrstuvwxyz23456789',s='';var a=new Uint32Array(10);crypto.getRandomValues(a);for(var i=0;i<10;i++)s+=c[a[i]%c.length];return s}
async function mountUsers(el){
 if(el.dataset.m)return;el.dataset.m='1';el.className='pgiU';
 if(!prof||prof.role!=='admin'){el.innerHTML='<div class="note">إدارة المستخدمين للمدير فقط.</div>';return}
 el.innerHTML='<div class="row"><label>الاسم<input id="uN" placeholder="اسم الموظف"></label><label>البريد<input id="uE" type="email" dir="ltr" placeholder="name@example.com"></label>'+
 '<label>الدور<select id="uR"><option value="viewer">مشاهد</option><option value="editor">محرر</option><option value="admin">مدير</option></select></label><button class="btn pri" id="uAdd" type="button">إضافة موظف</button></div>'+
 '<div class="row"><label>دليل محطات GIS (stations-ref.json)<input type="file" id="uRef" accept=".json,application/json"></label><span class="note" id="uRefM" style="padding:0"></span></div>'+'<div class="note" id="uMsg">يُنشأ للموظف حساب بكلمة مرور مؤقتة تظهر لك هنا، ويُرسل إلى بريده رابط لتعيين كلمة مروره بنفسه. ويقدر يدخل كذلك بزر Google إذا كان بريده Gmail.</div><div id="uList"></div>';
 var msg=el.querySelector('#uMsg');if(UMSG)msg.innerHTML=UMSG;
 new MutationObserver(function(){UMSG=msg.innerHTML}).observe(msg,{childList:true,characterData:true,subtree:true});
 var rm=el.querySelector('#uRefM');if(RMSG)rm.textContent=RMSG;new MutationObserver(function(){RMSG=rm.textContent}).observe(rm,{childList:true,characterData:true,subtree:true});
 el.querySelector('#uRef').onchange=function(){var f=this.files[0];if(f)uploadRef(f,el.querySelector('#uRefM')).catch(function(x){el.querySelector('#uRefM').textContent='تعذّر: '+x.message})};
 el.querySelector('#uAdd').onclick=async function(){
  var n=el.querySelector('#uN').value.trim(),e=el.querySelector('#uE').value.trim().toLowerCase(),r=el.querySelector('#uR').value;
  if(!e||!/@/.test(e)){msg.textContent='اكتب بريد الموظف.';return}
  msg.textContent='جارٍ الإضافة…';
  try{
   var ex=await fs.collection('users').where('email','==',e).get();if(!ex.empty){msg.textContent='هذا البريد مضاف من قبل.';return}
   if(!secApp)secApp=firebase.initializeApp(CFG,'admin-create');
   var pw=genPw(),uid=null,existed=false;
   try{var c=await secApp.auth().createUserWithEmailAndPassword(e,pw);uid=c.user.uid}
   catch(x){if(/email-already-in-use/.test(x.code||'')){existed=true}else throw x}
   finally{secApp.auth().signOut().catch(function(){})}
   if(existed){await fs.collection('invites').doc(e).set({email:e,name:n,role:r,by:me.uid,at:new Date().toISOString()});
    msg.innerHTML='تمت إضافة <b>'+esc(n||e)+'</b> بدور «'+ROLES[r]+'» — <b>بانتظار أول دخول</b>. هذا البريد له حساب من قبل، فخلّه يدخل بزر <b>Google</b> بنفس البريد، وأول ما يدخل يتفعّل ويطلع في القائمة.';}
   else{await fs.collection('users').doc(uid).set({email:e,name:n||e,role:r,createdAt:new Date().toISOString(),createdBy:me.uid});
    auth.sendPasswordResetEmail(e).catch(function(){});
    msg.innerHTML='تمت إضافة <b>'+esc(n||e)+'</b> بدور «'+ROLES[r]+'». كلمة المرور المؤقتة: <span class="pw">'+pw+'</span> — وأُرسل إلى بريده رابط لتعيين كلمة مروره.'}
   el.querySelector('#uN').value='';el.querySelector('#uE').value='';load();
  }catch(x){msg.textContent='تعذّرت الإضافة: '+(x.message||x.code)}};
 /* list + pending invites + delete (user, 17-12-2026): an employee added whose email already had an account waits as an invite until his first Google sign-in — shown here so it isn't «not accepted»; «حذف» removes his access (two taps) */
 async function load(){
  var s=await fs.collection('users').get(),iv=await fs.collection('invites').get(),em={};
  var L=s.docs.map(function(d){var o=Object.assign({},d.data());o.id=d.id;em[String(o.email||'').toLowerCase()]=1;return o}).sort(function(a,b){return String(a.name).localeCompare(String(b.name),'ar')});
  var P=iv.docs.map(function(d){var o=Object.assign({},d.data());o.id=d.id;return o}).filter(function(o){return !em[String(o.email||o.id).toLowerCase()]});
  var del=function(attr,id){return '<button class="btn sm uDel" '+attr+'="'+esc(id)+'" type="button" style="color:#c0392b">حذف</button>'};
  el.querySelector('#uList').innerHTML='<div class="tw"><table><thead><tr><th>الاسم</th><th>الدور</th><th>الحالة / حذف</th><th>البريد</th><th>آخر دخول</th></tr></thead><tbody>'+L.map(function(u){var self=u.id===me.uid;
   return '<tr><td>'+esc(u.name)+(self?' <span class="b blue">أنت</span>':'')+'</td><td>'+(self?ROLES[u.role]:'<select data-u="'+u.id+'" class="uRole">'+Object.keys(ROLES).map(function(k){return '<option value="'+k+'"'+(u.role===k?' selected':'')+'>'+ROLES[k]+'</option>'}).join('')+'</select>')+'</td><td>'+(self?'نشط':'<button class="btn sm uDis" data-u="'+u.id+'" data-d="'+(u.disabled?1:0)+'" type="button">'+(u.disabled?'موقوف — تفعيل':'نشط — إيقاف')+'</button><div style="margin-top:6px">'+del('data-u',u.id)+'</div>')+'</td><td class="mono" dir="ltr">'+esc(u.email)+'</td><td class="mono">'+esc((u.lastLogin||'').replace('T',' ').slice(0,16)||'—')+'</td></tr>'}).join('')+
   P.map(function(o){return '<tr><td>'+esc(o.name||'')+'</td><td>'+esc(ROLES[o.role]||o.role||'')+'</td><td><span class="b">بانتظار أول دخول (Google)</span><div style="margin-top:6px">'+del('data-i',o.id)+'</div></td><td class="mono" dir="ltr">'+esc(o.email||o.id)+'</td><td class="mono">—</td></tr>'}).join('')+'</tbody></table></div>';
  [].forEach.call(el.querySelectorAll('.uRole'),function(s){s.onchange=function(){fs.collection('users').doc(s.dataset.u).update({role:s.value}).then(function(){msg.textContent='تم تغيير الدور.'}).catch(function(x){msg.textContent='تعذّر: '+x.message})}});
  [].forEach.call(el.querySelectorAll('.uDis'),function(b){b.onclick=function(){fs.collection('users').doc(b.dataset.u).update({disabled:b.dataset.d!=='1'}).then(load).catch(function(x){msg.textContent='تعذّر: '+x.message})}});
  [].forEach.call(el.querySelectorAll('.uDel'),function(b){b.onclick=async function(){
   if(!b.dataset.sure){b.dataset.sure='1';b.textContent='تأكيد الحذف؟';setTimeout(function(){if(b.isConnected){delete b.dataset.sure;b.textContent='حذف'}},5000);return}
   b.disabled=true;b.textContent='جارٍ الحذف…';
   try{
    if(b.dataset.u){var u=L.filter(function(x){return x.id===b.dataset.u})[0]||{},e2=String(u.email||'').toLowerCase();
     await fs.collection('users').doc(b.dataset.u).delete();
     if(e2){try{await fs.collection('invites').doc(e2).delete()}catch(e){}}
     msg.innerHTML='تم حذف <b>'+esc(u.name||u.email||'')+'</b> — ما يقدر يدخل البرنامج بعد الآن. (سجل عملياته السابقة يبقى محفوظ.)'}
    else{await fs.collection('invites').doc(b.dataset.i).delete();msg.textContent='تم حذف الدعوة.'}
    load()}catch(x){b.disabled=false;b.textContent='حذف';msg.textContent='تعذّر الحذف: '+(x.message||x.code)}}});
 }
 load().catch(function(x){msg.textContent='تعذّر عرض المستخدمين: '+x.message});
}
new MutationObserver(function(){var el=document.getElementById('siteUsers');if(el)mountUsers(el)}).observe(document.documentElement,{childList:true,subtree:true});
window.PGI_SITE={version:'site-1',auth:auth,fs:fs};
})();
