// End-to-end test of the website build (docs/) with a mocked Firebase + Drive, in real Chromium.
const {chromium}=require('playwright');
const fs=require('fs'),path=require('path');
const SP=process.env.PGI_DATA||'/tmp/claude-0/-home-claude/0f5b5a5a-f58a-57a9-b5c6-3589a76b125b/scratchpad/';
const DOCS=__dirname+'/../docs/';
let pass=0,fail=0;const ok=(c,m)=>{c?pass++:fail++;console.log((c?'PASS ':'FAIL ')+m)};
const wait=ms=>new Promise(r=>setTimeout(r,ms));
const bk=JSON.parse(fs.readFileSync(SP+'full/pgi-backup-2026-11-27-full.json','utf8'));
function seed(){const st={};for(const [c,L] of Object.entries(bk.data.collections)){st[c]={};L.forEach(d=>st[c][d.id]=d.data)}return st}
const book=fs.readFileSync(SP+'book-drive7.xlsx');
const mock=fs.readFileSync(__dirname+'/mockfb.js','utf8');
const RELAYLOG=[];let STORE_REF={store:{}};
// mock Google Picker: logs, then "picks" Book.xlsx
const PICKER=`window.gapi={load:function(n,o){(o.callback||o)()}};window.google=window.google||{};google.picker={ViewId:{DOCS:'docs'},DocsViewMode:{LIST:'list'},Action:{PICKED:'picked',CANCEL:'cancel'},
DocsView:function(){this.setMimeTypes=function(){return this};this.setMode=function(){return this};this.setQuery=function(q){window.__MOCK.log.push('pickerq:'+q);return this}},
PickerBuilder:function(){var cb;var b=this;['addView','setOAuthToken','setDeveloperKey','setAppId','setLocale','setTitle'].forEach(function(k){b[k]=function(){return b}});b.setCallback=function(f){cb=f;return b};
b.build=function(){return {setVisible:function(){window.__MOCK.log.push('picker:shown');setTimeout(function(){cb({action:'picked',docs:[{id:'BOOK1',name:'Book.xlsx',mimeType:'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'}]})},50)}}}}};`;
async function page(b,init){
 const ctx=await b.newContext({viewport:{width:1300,height:850}});const pg=await ctx.newPage();
 const errs=[];pg.on('pageerror',e=>(/rtl-text/.test(e.message)||errs.push(e.message)));
 await pg.addInitScript(s=>{window.__MOCK=s;window.__origFetch=window.fetch.bind(window)},init);
 await pg.route('**/*',async r=>{const u=r.request().url();
  if(u.includes('gstatic.com/firebasejs/'))return r.fulfill({contentType:'text/javascript',body:u.includes('app-compat')?mock:''});
  if(u.includes('unpkg.com/maplibre-gl@4.7.1/dist/maplibre-gl.js'))return r.fulfill({path:SP+'mapv2/ml/node_modules/maplibre-gl/dist/maplibre-gl.js',contentType:'text/javascript'});
  if(u.includes('unpkg.com/maplibre-gl@4.7.1/dist/maplibre-gl.css'))return r.fulfill({path:SP+'mapv2/ml/node_modules/maplibre-gl/dist/maplibre-gl.css',contentType:'text/css'});
  if(u.includes('tiles.openfreemap.org/styles/'))return r.fulfill({contentType:'application/json',body:JSON.stringify({version:8,sources:{},layers:[{id:'background',type:'background'}]})});
  if(u.includes('leaflet.min.js'))return r.fulfill({path:SP+'maptest/node_modules/leaflet/dist/leaflet.js'});
  if(u.includes('xlsx.full.min.js'))return r.fulfill({path:SP+'t/node_modules/xlsx/dist/xlsx.full.min.js'});
  if(u.startsWith('https://script.google.com/macros/s/TEST/exec')){
   const b=JSON.parse(r.request().postData()||'{}');RELAYLOG.push(b.op+':'+b.idToken);
   const uid=String(b.idToken||'').replace('idt_','');const prof=(STORE_REF.store.users||{})[uid];
   if(!prof||prof.disabled||!['admin','editor','viewer'].includes(prof.role))return r.fulfill({contentType:'application/json',body:JSON.stringify({error:'not_allowed'})});
   const meta={id:'1WhG',name:'Book.xlsx',mimeType:'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',modifiedTime:'2026-11-27T10:00:00Z'};
   if(b.op==='get')meta.content=book.toString('base64');return r.fulfill({contentType:'application/json',body:JSON.stringify(meta)})}
  if(u.startsWith('https://apis.google.com/js/api.js'))return r.fulfill({contentType:'text/javascript',body:PICKER});
  if(u.startsWith('https://www.googleapis.com/drive/v3/')){
   const auth=r.request().headers()['authorization']||'';if(!auth.startsWith('Bearer tok_'))return r.fulfill({status:401,body:'{}'});
   if(/\/files\?q=/.test(u))return r.fulfill({contentType:'application/json',body:JSON.stringify({files:[]})});
   if(/\/files\/OLDID/.test(u))return r.fulfill({status:404,contentType:'application/json',body:'{"error":{"message":"File not found"}}'});
   if(/alt=media/.test(u))return r.fulfill({body:book,contentType:'application/octet-stream'});
   return r.fulfill({contentType:'application/json',body:JSON.stringify({id:'BOOK1',name:'Book.xlsx',mimeType:'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',modifiedTime:'2026-11-27T10:00:00Z'})})}
  if(u.startsWith('http://site.test/')){const f=DOCS+(decodeURIComponent(new URL(u).pathname.slice(1))||'index.html');
   if(fs.existsSync(f)&&fs.statSync(f).isFile())return r.fulfill({path:f});return r.fulfill({status:404,body:''})}
  return r.abort()});
 await pg.goto('http://site.test/index.html');return {pg,errs,ctx};
}
(async()=>{
 const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-unsafe-swiftshader']});
 const base={store:seed(),accounts:{'emp@x.com':{uid:'u_emp',pw:'pw123456',verified:false,name:'موظف'},'view@x.com':{uid:'u_view',pw:'pw123456',verified:false},'stranger@x.com':{uid:'u_str',pw:'pw123456'}}};
 base.store.users={u_view:{email:'view@x.com',name:'مشاهد تجربة',role:'viewer'}};

 // 1) login screen + wrong password
 let {pg,errs,ctx}=await page(b,base);await wait(800);
 ok(await pg.isVisible('#pgiLogin'),'login screen shown before anything');
 ok(!(await pg.evaluate(()=>document.querySelector('#main')&&document.querySelector('#main').innerText.includes('تمت المعالجة'))),'no data visible before login');
 await pg.fill('#lgE','emp@x.com');await pg.fill('#lgP','wrong');await pg.click('#lgF button[type=submit]');await wait(400);
 ok(/غير صحيحة/.test(await pg.textContent('#lgM')),'wrong password message');
 // 2) unknown (not invited) account
 await pg.fill('#lgE','stranger@x.com');await pg.fill('#lgP','pw123456');await pg.click('#lgF button[type=submit]');await wait(600);
 ok(/غير مفعّل/.test(await pg.textContent('#pgiLogin')),'account without users doc is blocked');
 await ctx.close();

 // 3) owner via Google: becomes admin, data loads
 const own=JSON.parse(JSON.stringify(base));own.popupAccount='pak1078782875@gmail.com';
 ({pg,errs,ctx}=await page(b,own));await wait(600);
 await pg.click('#lgG');await wait(2500);
 ok(!(await pg.isVisible('#pgiLogin')),'owner signed in with Google, login hidden');
 const role=await pg.evaluate(()=>window.__MOCK.store.users['u_pak1078782875gmailcom']);
 ok(role&&role.role==='admin','owner users doc created as admin');
 ok(/مدير/.test(await pg.textContent('#pgiChip')),'account chip shows role مدير');
 const dash=await pg.textContent('#main');
 ok(/الأعطال القائمة/.test(dash),'dashboard rendered');
 const counts=await pg.evaluate(()=>document.body.innerText.match(/\d+/g).length);ok(counts>5,'numbers rendered');
 // add a fault via form path: write through program -> mock firestore
 const nBefore=await pg.evaluate(()=>Object.keys(window.__MOCK.store.contractors||{}).length);
 // 4) users manager
 await pg.evaluate(()=>{location.hash='#users'});await pg.evaluate(()=>{var a=[...document.querySelectorAll('#nav [data-nav]')].find(x=>/المستخدم/.test(x.textContent));a&&a.click()});await wait(800);
 ok(await pg.isVisible('#siteUsers #uAdd'),'site users manager shown to admin');
 await pg.fill('#uN','أحمد');await pg.fill('#uE','ahmad@x.com');await pg.selectOption('#uR','editor');await pg.click('#uAdd');await wait(800);
 const nu=await pg.evaluate(()=>Object.values(window.__MOCK.store.users).find(u=>u.email==='ahmad@x.com'));
 ok(nu&&nu.role==='editor','new employee created with role editor');
 {const mt=await pg.textContent('#uMsg');ok(/كلمة المرور المؤقتة/.test(mt),'temp password shown to admin: '+mt.slice(0,80));}
 ok(await pg.evaluate(()=>window.__MOCK.log.includes('reset:ahmad@x.com')),'password-set email sent to employee');
 ok(await pg.evaluate(()=>firebase.auth().currentUser.email)==='pak1078782875@gmail.com','admin stays signed in after creating employee');
 // existing account -> invite
 await pg.fill('#uN','موظف');await pg.fill('#uE','emp@x.com');await pg.selectOption('#uR','viewer');await pg.click('#uAdd');await wait(800);
 ok(await pg.evaluate(()=>!!(window.__MOCK.store.invites||{})['emp@x.com']),'existing auth account gets an invite');
 // 4b) station reference upload (admin) -> stored in Firestore, served to program
 await pg.setInputFiles('#uRef',SP+'stations-ref.json');await wait(4000);
 ok(/تم رفع دليل المحطات/.test(await pg.textContent('#uRefM')),'admin uploaded GIS reference: '+(await pg.textContent('#uRefM')).slice(0,60));
 const parts=await pg.evaluate(()=>Object.keys(window.__MOCK.store.ref||{}).length);ok(parts>=2,'reference split into '+parts+' Firestore docs');
 const refOk=await pg.evaluate(async()=>{const r=await fetch('stations-ref.json');const j=await r.json();return j.count});ok(refOk>59000,'program fetch(stations-ref.json) served from Firestore: '+refOk);
 const pub=await pg.evaluate(async()=>{const r=await window.__origFetch('stations-ref.json').catch(()=>({status:0}));return r.status});ok(pub!==200,'stations-ref.json is NOT a public file on the site');
 // 5) Drive quick update
 await pg.evaluate(()=>{try{localStorage.setItem('pgi_drv',JSON.stringify({id:'OLDID',name:'Book.xlsx'}))}catch(e){}});
 await pg.evaluate(()=>{var a=[...document.querySelectorAll('#nav [data-nav]')][0];a&&a.click()});await wait(500);
 const lvBefore=await pg.evaluate(()=>Object.keys(window.__MOCK.store.faults_lv).length);
 STORE_REF.store=await pg.evaluate(()=>window.__MOCK.store);
 const q=await pg.$('[data-act="qsync"]');ok(!!q,'quick update button present');
 if(q){await q.click();await wait(4000);}
 const log=await pg.evaluate(()=>window.__MOCK.log.join(' '));
 ok(!/popup:drive/.test(log),'no Google window at all for Excel update (relay)');
 ok(RELAYLOG.some(x=>x.startsWith('get:idt_')),'Excel read through the owner relay with the user sign-in token');
 const txt=await pg.evaluate(()=>document.body.innerText);
 ok(/تم التحديث|مطابق للملف|ملف التحديث|سيُنهي/.test(txt),'quick update finished with a result message');
 console.log('   faults_lv before/after:',lvBefore,await pg.evaluate(()=>Object.keys(window.__MOCK.store.faults_lv).length));
 // 6) map section works on site
 await pg.evaluate(()=>{var a=[...document.querySelectorAll('#nav [data-nav]')].find(x=>/خريطة/.test(x.textContent));a&&a.click()});await wait(2500);
 ok(await pg.evaluate(()=>document.querySelectorAll('.wm-pinw').length)>0,'work map shows pins on the site');
 ok(errs.length===0,'no page errors (admin) '+errs.join(' | ').slice(0,300));
 await ctx.close();

 // 7) viewer: read only
 ({pg,errs,ctx}=await page(b,base));await wait(600);
 await pg.fill('#lgE','view@x.com');await pg.fill('#lgP','pw123456');await pg.click('#lgF button[type=submit]');await wait(2500);
 ok(/مشاهد/.test(await pg.textContent('#pgiChip')),'viewer chip');
 await pg.evaluate(()=>{var a=[...document.querySelectorAll('#nav [data-nav]')].find(x=>/المنخفض/.test(x.textContent));a&&a.click()});await wait(600);
 ok(!(await pg.$('#main [data-act^="new:"]')),'viewer sees no add button');
 ok(!(await pg.evaluate(()=>[...document.querySelectorAll('#nav [data-nav]')].some(x=>/النسخ|سلة/.test(x.textContent)))),'viewer nav hides backup/trash');
 const denied=await pg.evaluate(async()=>{try{await firebase.firestore().collection('faults_lv').doc('hack').set({a:1});return false}catch(e){return e.code}});
 // viewer can still press «تحديث» from Excel, with no Google window
 STORE_REF.store=await pg.evaluate(()=>window.__MOCK.store);RELAYLOG.length=0;
 await pg.evaluate(()=>{var a=[...document.querySelectorAll('#nav [data-nav]')][0];a&&a.click()});await new Promise(r=>setTimeout(r,500));
 const vq=await pg.$('[data-act="qsync"]');ok(!!vq,'viewer sees the تحديث button');
 await pg.evaluate(()=>{window.__TT=[];new MutationObserver(()=>{const t=document.body.innerText.match(/(تم التحديث[^\n]*|البرنامج مطابق[^\n]*|سيُنهي[^\n]*)/);if(t&&!window.__TT.includes(t[0]))window.__TT.push(t[0])}).observe(document.body,{childList:true,subtree:true,characterData:true})});
 await pg.evaluate(()=>{const st=window.__MOCK.store.faults_lv;const id=Object.keys(st).find(k=>st[k].source==='excel'&&st[k].status!=='تمت المعالجة');st[id].desc='قديم للتجربة';window.__CHG=id});
 if(vq){await vq.click();await new Promise(r=>setTimeout(r,4000))}
 ok(RELAYLOG.some(x=>x.startsWith('get:idt_u_view')),'viewer update read Excel through the relay');
 const vt=(await pg.evaluate(()=>window.__TT)).join(' / ');ok(/تم التحديث|مطابق للملف|سيُنهي/.test(vt)&&!/فشل [1-9]/.test(vt),'viewer update finished without write errors: '+(vt.match(/(تم التحديث[^\n]*|مطابق[^\n]*|سيُنهي[^\n]*)/)||['?'])[0]);
 ok(denied==='permission-denied','server-side (mock rules) rejects viewer write');
 ok(errs.length===0,'no page errors (viewer) '+errs.join(' | ').slice(0,300));
 await pg.screenshot({path:__dirname+'/viewer.png'});
 await ctx.close();
 await b.close();console.log(`\n${pass} passed, ${fail} failed`);process.exit(fail?1:0);
})().catch(e=>{console.error(e);process.exit(1)});
