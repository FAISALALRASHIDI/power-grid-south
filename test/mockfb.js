/* In-browser mock of the Firebase compat SDK (app/auth/firestore) used by site tests only. */
(function(){
var S=window.__MOCK||(window.__MOCK={});
var store=S.store||(S.store={});          // {coll:{id:data}}
var accounts=S.accounts||(S.accounts={}); // {email:{uid,pw,verified,name}}
S.log=S.log||[];
function clone(o){return o==null?o:JSON.parse(JSON.stringify(o))}
function uidFor(e){return 'u_'+e.replace(/[^a-z0-9]/gi,'')}
var subs=[];
function fire(){subs.slice().forEach(function(f){f()})}
function role(u){if(!u)return null;var p=store.users&&store.users[u.uid];return p&&!p.disabled?p.role:null}
function canRead(c,u){if(!u)return false;if(c==='users')return true;if(c==='invites')return role(u)==='admin'||true;if(c==='backups')return role(u)==='admin';return !!role(u)}
function canWrite(c,id,u,data){if(!u)return false;var r=role(u);
 if(c==='users'){if(r==='admin')return true;if(id===u.uid&&!(store.users||{})[id]){if(u.email==='pak1078782875@gmail.com'&&u.emailVerified)return true;var iv=(store.invites||{})[u.email];return !!(iv&&data&&data.role===iv.role)}
  if(id===u.uid&&data&&Object.keys(data).every(function(k){return k==='email'||k==='lastLogin'}))return true;return false}
 if(c==='invites'||c==='backups'||c==='ref')return r==='admin';if(r==='admin'||r==='editor')return true;
 if(r==='viewer'){var ex=(store[c]||{})[id];if(c==='log')return !ex;if(c==='faults_lv'||c==='faults_hv'){if(!data)return false;var after=Object.assign({},ex||{},data);var okS=function(v){return v==='excel'||v==='chat'};return (!ex||okS(ex.source))&&after.source==='excel'}}return false}
function deny(){var e=new Error('Missing or insufficient permissions.');e.code='permission-denied';return e}
function mkApp(name){
 var A={name:name,cur:null,listeners:[]};
 function setUser(u){A.cur=u;A.listeners.forEach(function(f){setTimeout(function(){f(u)},0)})}
 A.authObj={get currentUser(){return A.cur},
  onAuthStateChanged:function(f){A.listeners.push(f);setTimeout(function(){f(A.cur)},0)},
  signInWithEmailAndPassword:async function(e,p){var a=accounts[e.toLowerCase()];if(!a||a.pw!==p){var x=new Error('bad');x.code='auth/invalid-credential';throw x}
   var u={uid:a.uid,email:e.toLowerCase(),emailVerified:!!a.verified,displayName:a.name||'',getIdToken:async function(){return 'idt_'+a.uid}};setUser(u);return {user:u}},
  signInWithPopup:async function(p){var e=S.popupAccount;if(!e){var x=new Error('closed');x.code='auth/popup-closed-by-user';throw x}
   var a=accounts[e]||(accounts[e]={uid:uidFor(e),pw:null,verified:true,name:'Google '+e});
   var u={uid:a.uid,email:e,emailVerified:true,displayName:a.name,getIdToken:async function(){return 'idt_'+a.uid}};setUser(u);S.log.push('popup:'+name+':'+(p.scopes||[]).join(','));return {user:u,credential:{accessToken:'tok_'+e}}},
  createUserWithEmailAndPassword:async function(e,p){e=e.toLowerCase();if(accounts[e]){var x=new Error('in use');x.code='auth/email-already-in-use';throw x}
   accounts[e]={uid:uidFor(e),pw:p,verified:false};var u={uid:accounts[e].uid,email:e,emailVerified:false};setUser(u);return {user:u}},
  sendPasswordResetEmail:async function(e){S.log.push('reset:'+e)},
  signOut:async function(){setUser(null)}};
 A.fsObj=mkFs(A);
 return {name:name,auth:function(){return A.authObj},firestore:function(){return A.fsObj}};
}
function mkFs(A){
 function u(){return A.cur}
 function docRef(c,id){return {id:id,
  get:async function(){if(!canRead(c,u()))throw deny();var d=(store[c]||{})[id];return {id:id,exists:d!==undefined,data:function(){return clone(d)}}},
  set:async function(v,o){if(!canWrite(c,id,u(),v))throw deny();store[c]=store[c]||{};store[c][id]=o&&o.merge?Object.assign({},store[c][id],clone(v)):clone(v);fire()},
  update:async function(v){if(!canWrite(c,id,u(),v))throw deny();if(!(store[c]||{})[id]){var x=new Error('no doc');x.code='not-found';throw x}Object.assign(store[c][id],clone(v));fire()},
  delete:async function(){if(!canWrite(c,id,u()))throw deny();delete (store[c]||{})[id];fire()}}}
 function query(c,f){f=f||{};var q={
  doc:function(id){return docRef(c,id||('a'+Math.random().toString(36).slice(2,12)))},
  where:function(k,op,v){var n=Object.assign({},f);n.w=(f.w||[]).concat([[k,op,v]]);return query(c,n)},
  orderBy:function(k,d){var n=Object.assign({},f,{o:[k,d]});return query(c,n)},
  limit:function(l){return query(c,Object.assign({},f,{l:l}))},
  add:async function(v){var id='a'+Math.random().toString(36).slice(2,12);await docRef(c,id).set(v);return docRef(c,id)},
  _snap:function(){var m=store[c]||{},ids=Object.keys(m);
   (f.w||[]).forEach(function(w){ids=ids.filter(function(i){return w[1]==='=='?m[i][w[0]]===w[2]:true})});
   if(f.o)ids.sort(function(a,b){var x=m[a][f.o[0]],y=m[b][f.o[0]];return (x<y?-1:x>y?1:0)*(f.o[1]==='desc'?-1:1)});
   if(f.l)ids=ids.slice(0,f.l);
   var docs=ids.map(function(i){var d=m[i];return {id:i,ref:docRef(c,i),data:function(){return Object.freeze(clone(d))}}});
   return {docs:docs,empty:!docs.length,size:docs.length,metadata:{fromCache:false}}},
  get:async function(){if(!canRead(c,u()))throw deny();return q._snap()},
  onSnapshot:function(cb,err){if(!canRead(c,u())){setTimeout(function(){err&&err(deny())},0);return function(){}}
   var f2=function(){cb(q._snap())};subs.push(f2);setTimeout(f2,0);return function(){subs.splice(subs.indexOf(f2),1)}}};return q}
 return {settings:function(){},collection:function(c){return query(c)},doc:function(p){var a=p.split('/');return docRef(a[0],a.slice(1).join('/'))}};
}
var apps={};
function GP(){this.scopes=[];this.params={}}GP.prototype.addScope=function(s){this.scopes.push(s)};GP.prototype.setCustomParameters=function(p){this.params=p};
window.firebase={initializeApp:function(cfg,name){name=name||'[DEFAULT]';apps[name]=mkApp(name);return apps[name]},
 auth:Object.assign(function(){return apps['[DEFAULT]'].auth()},{GoogleAuthProvider:GP}),
 firestore:function(){return apps['[DEFAULT]'].firestore()}};
})();
