#!/usr/bin/env python3
"""Adds «تسجيل بلاغ» (report chat) to the program. Usage: chat_patch.py file.html (edits in place)."""
import sys
p = sys.argv[1]
s = open(p, encoding='utf-8').read()

def one(old, new):
    global s
    assert s.count(old) == 1, 'not found once: ' + old[:80]
    s = s.replace(old, new)

CSS = r""".ch{display:flex;flex-direction:column;height:calc(100vh - 150px);min-height:460px;max-width:820px;margin:0 auto;background:var(--panel);border:1px solid var(--line);border-radius:14px;overflow:hidden}
.ch-top{display:flex;gap:8px;padding:12px;border-bottom:1px solid var(--line);background:var(--bg2);flex-wrap:wrap;align-items:center}
.ch-seg{display:flex;background:var(--panel2);border:1px solid var(--line2);border-radius:999px;padding:3px}
.ch-seg button{border:0;background:none;color:var(--muted);font:inherit;font-weight:600;padding:7px 16px;border-radius:999px;cursor:pointer}
.ch-seg button.on{background:var(--blue);color:#fff}
.ch-body{flex:1;overflow-y:auto;padding:16px;display:flex;flex-direction:column;gap:12px}
.ch-m{max-width:88%;padding:10px 14px;border-radius:14px;line-height:1.7;font-size:14px;white-space:pre-wrap;overflow-wrap:anywhere}
.ch-m.me{align-self:flex-start;background:var(--blue-w);border:1px solid rgba(45,140,255,.35);border-bottom-right-radius:4px}
.ch-m.bot{align-self:flex-end;background:var(--panel2);border:1px solid var(--line2);border-bottom-left-radius:4px;white-space:normal}
.ch-m.bot.ok{border-color:rgba(51,209,122,.5);background:var(--green-w)}
.ch-m.bot.bad{border-color:rgba(255,85,96,.5);background:var(--red-w)}
.ch-card{width:min(560px,100%)}
.ch-card h4{margin:0 0 8px;font-size:14px}
.ch-g{display:grid;grid-template-columns:1fr 1fr;gap:8px}
.ch-g label{display:flex;flex-direction:column;gap:3px;font-size:12px;color:var(--muted)}
.ch-g label.full{grid-column:1/-1}
.ch-g input,.ch-g select,.ch-g textarea{font:inherit;font-size:14px;color:var(--fg);background:var(--bg2);border:1px solid var(--line2);border-radius:8px;padding:7px 9px;min-width:0}
.ch-g textarea{min-height:54px;resize:vertical}
.ch-card .ft{margin-top:10px}
.ch-in{display:flex;gap:8px;padding:10px;border-top:1px solid var(--line);background:var(--bg2);align-items:flex-end}
.ch-in textarea{flex:1;min-width:0;font:inherit;font-size:14px;color:var(--fg);background:var(--panel);border:1px solid var(--line2);border-radius:12px;padding:10px 12px;min-height:46px;max-height:40vh;resize:none}
.ch-in .btn{height:46px}
.ch-hint{color:var(--muted);font-size:12.5px}
@media (max-width:640px){.ch{height:calc(100vh - 120px);border-radius:10px}.ch-g{grid-template-columns:1fr}.ch-m{max-width:96%}}
"""
one('.ph{display:flex;gap:12px;', CSS + '.ph{display:flex;gap:12px;')

JS = r"""
/* ---------- «تسجيل بلاغ»: paste the WhatsApp report, the program reads it and registers the fault ---------- */
var CH={typ:'lv',msgs:[],draft:''};
var CH_LBL=[
 ['subscription',/^(subscription|subscriber|subs?)\b|^رقم الاشتراك|^الاشتراك|^اشتراك/i],
 ['stationNo',/^(sub\s*-?\s*station|substation|station|s\/s)\b|^رقم المحط|^المحط/i],
 ['feederNo',/^(fe+d[ae]r|feeder|main|circuit)\b|^رقم الفيدر|^الفيدر|^الرئيسي|^رقم الرئيسي|^الدائرة/i],
 ['taskNo',/^(task|job|order)\b|^رقم المهم|^المهم/i],
 ['problem',/^(problem|fault|issue)\b|^المشكل|^العطل|^نوع العطل|^وصف العطل/i],
 ['customers',/^(customers?|cust)\b|^عدد المشتركين|^المشتركين|^العملاء/i],
 ['location',/^(location|loc)\b|^الموقع/i],
 ['isoPoints',/^(iso(lation)?(\s*points?)?)\b|^نقاط العزل|^العزل/i],
 ['ada',/^ada\b/i],['direction',/^(direction)\b|^الاتجاه/i],
 ['contractor',/^(contractor)\b|^المقاول/i],['actions',/^(action|status)\b|^الإجراء|^الاجراء|^الحالة/i]];
function chParse(txt,typ){
 var d={subscription:'',stationNo:'',feederNo:'',taskNo:'',desc:'',problem:'',customers:'',isoPoints:'',ada:'',direction:'',contractor:'',actions:'',location:'',lat:'',lng:''},free=[];
 var t=String(txt||'').replace(/\r/g,'');
 t.split('\n').forEach(function(line){
  var raw=line.trim();if(!raw)return;
  var l=raw.replace(/^[^0-9A-Za-z؀-ۿ]+/,'').trim();if(!l)return;
  var mt=l.match(/(\d{6,})\s*(رقم\s*ال?مهم[ةه])/)||l.match(/(رقم\s*ال?مهم[ةه])\s*[:：\-]?\s*(\d{6,})/);
  if(mt){d.taskNo=nd(mt[1].match(/\d/)?mt[1]:mt[2]).replace(/\D/g,'');return}
  var k=null,v='';
  for(var i=0;i<CH_LBL.length;i++){if(CH_LBL[i][1].test(l)){k=CH_LBL[i][0];break}}
  if(k){var ci=l.search(/[:：]/);v=ci>=0?l.slice(ci+1):l.replace(CH_LBL.filter(function(x){return x[0]===k})[0][1],'').replace(/^\s*(no\.?|number|#)\s*/i,'');v=v.trim();
   if(k==='stationNo'||k==='feederNo'||k==='taskNo'||k==='ada')v=nd(v).replace(/\s+/g,'');
   if(k==='customers')v=nd(v).replace(/[^\d]/g,'');
   if(k==='subscription')v=nd(v).replace(/\s*\+\s*/g,' + ').trim();
   if(k==='isoPoints')v=nd(v).replace(/\s*[-–,+\/]\s*/g,' - ').trim();
   if(v&&!d[k])d[k]=v;return}
  free.push(raw.replace(/^[🔸🔹▫️◽•\-\*\s]+/,''));
 });
 var all=nd(t),g=all.match(/(-?\d{1,2}\.\d{3,})\s*,\s*(-?\d{1,3}\.\d{3,})/)||all.match(/[@=](-?\d{1,2}\.\d{3,}),(-?\d{1,3}\.\d{3,})/);
 if(g){var la=+g[1],lo=+g[2];if(la>15&&la<33&&lo>34&&lo<56){d.lat=la.toFixed(6);d.lng=lo.toFixed(6)}}
 if(!d.taskNo){var tn=free.join(' ').match(/\b(\d{8})\b/);if(tn)d.taskNo=tn[1]}
 var ar=free.filter(function(x){return /[؀-ۿ]/.test(x)&&!/^\d+$/.test(x)}).join(' — ');
 d.desc=ar||d.problem||'';if(ar&&d.problem)d.desc=ar+' ('+d.problem+')';
 if(d.contractor){var cn=norm(d.contractor).replace(/\s+/g,''),rc=S.contractors.filter(function(c){return norm(c.name).replace(/\s+/g,'')===cn})[0];if(rc)d.contractor=rc.name}
 d.date=todayStr();d.typ=typ;return d}
function chCheck(c){var e=[],hv=c.typ==='hv';
 if(!c.taskNo)e.push('رقم المهمة');if(!hv&&!c.stationNo)e.push('رقم المحطة');if(hv&&!c.feederNo)e.push('الرئيسي');return e}
function renderChat(){
 var hv=CH.typ==='hv';
 $('#main').innerHTML='<div class="ph"><div><h1>تسجيل بلاغ</h1><p>اختر نوع العطل، والصق البلاغ زي ما وصلك، والبرنامج يقرأه ويسجله</p></div></div>'+
  '<div class="ch"><div class="ch-top"><div class="ch-seg" role="tablist"><button data-act="chtyp:lv" class="'+(hv?'':'on')+'">الضغط المنخفض</button><button data-act="chtyp:hv" class="'+(hv?'on':'')+'">الضغط المتوسط</button></div><span class="ch-hint">'+(hv?'يقرأ: الرئيسي، نقاط العزل، الوصف، رقم المهمة':'يقرأ: الاشتراك، المحطة، الفيدر، الوصف، رقم المهمة')+'</span></div>'+
  '<div class="ch-body" id="ch_body">'+(CH.msgs.length?CH.msgs.map(chMsg).join(''):'<div class="ch-m bot">أهلاً 👋 الصق بلاغ '+(hv?'الضغط المتوسط':'الضغط المنخفض')+' هنا واضغط «إرسال». أطلّع لك الحقول تراجعها، وبعدها تضغط «تسجيل» ويطلع العطل في البرنامج.</div>')+'</div>'+
  '<div class="ch-in"><textarea id="ch_in" placeholder="الصق البلاغ هنا…" aria-label="نص البلاغ"></textarea><button class="btn pri" data-act="chsend">إرسال</button></div></div>';
 var ta=$('#ch_in');ta.value=CH.draft;ta.addEventListener('input',function(){CH.draft=ta.value;ta.style.height='auto';ta.style.height=Math.min(ta.scrollHeight,window.innerHeight*.4)+'px'});
 ta.addEventListener('keydown',function(e){if(e.key==='Enter'&&(e.ctrlKey||e.metaKey)){e.preventDefault();chSend()}});
 $('#ch_body').addEventListener('input',function(e){var k=e.target.dataset.chf,i=e.target.dataset.chi;if(k&&CH.msgs[i]&&CH.msgs[i].card)CH.msgs[i].card[k]=e.target.value});
 $('#ch_body').addEventListener('change',function(e){var k=e.target.dataset.chf,i=e.target.dataset.chi;if(k&&CH.msgs[i]&&CH.msgs[i].card)CH.msgs[i].card[k]=e.target.value});
 var b=$('#ch_body');b.scrollTop=b.scrollHeight;
}
function chMsg(m,i){
 if(m.who==='me')return '<div class="ch-m me">'+esc(m.text)+'</div>';
 if(!m.card)return '<div class="ch-m bot '+(m.cls||'')+'">'+m.html+'</div>';
 var c=m.card,hv=c.typ==='hv',dis=m.done?' disabled':'',f=function(k,l,full,t){var v=c[k]==null?'':c[k];return '<label class="'+(full?'full':'')+'">'+l+(t==='area'?'<textarea data-chi="'+i+'" data-chf="'+k+'"'+dis+'>'+esc(v)+'</textarea>':'<input data-chi="'+i+'" data-chf="'+k+'" value="'+esc(v)+'"'+(t?' type="'+t+'"':'')+(/No|ada/.test(k)||k==='subscription'||k==='isoPoints'?' dir="ltr"':'')+dis+'>')+'</label>'};
 var cons=S.contractors.map(function(x){return x.name}).sort(function(a,b){return a.localeCompare(b,'ar')});
 return '<div class="ch-m bot ch-card"><h4>'+(m.done?'✅ تم التسجيل':'راجع البيانات قبل التسجيل')+' — '+(hv?'ضغط متوسط':'ضغط منخفض')+'</h4><div class="ch-g">'+
  f('taskNo','رقم المهمة')+(hv?f('feederNo','الرئيسي')+f('isoPoints','نقاط العزل'):f('stationNo','رقم المحطة')+f('subscription','رقم الاشتراك')+f('feederNo','رقم الفيدر'))+
  f('date','التاريخ',0,'date')+(c.customers||!hv?f('customers','عدد المشتركين'):'')+
  '<label>المقاول<select data-chi="'+i+'" data-chf="contractor"'+dis+'><option value="">— بدون —</option>'+cons.map(function(n){return '<option'+(n===c.contractor?' selected':'')+'>'+esc(n)+'</option>'}).join('')+'</select></label>'+
  f('desc','الوصف',1,'area')+f('actions','الإجراء / الحالة',1)+(c.lat?f('lat','خط العرض')+f('lng','خط الطول'):'')+'</div>'+
  (m.err?'<div class="box bad" style="margin-top:8px">'+esc(m.err)+'</div>':'')+
  (m.done?'<div class="ft"><button class="btn" data-open="'+c.typ+'|'+esc(m.done)+'">فتح السجل</button></div>':'<div class="ft"><button class="btn pri" data-act="chsave:'+i+'">تسجيل</button><button class="btn" data-act="chdrop:'+i+'">إلغاء</button></div>')+'</div>'}
function chSend(){var ta=$('#ch_in'),t=(ta?ta.value:CH.draft).trim();if(!t)return;
 CH.msgs.push({who:'me',text:t});CH.draft='';var c=chParse(t,CH.typ),miss=chCheck(c);
 var got=['taskNo','stationNo','subscription','feederNo','isoPoints','desc'].filter(function(k){return c[k]}).length;
 if(!got)CH.msgs.push({who:'bot',cls:'bad',html:'ما قدرت أقرأ أي حقل من هالرسالة. تأكد إنها بلاغ بالشكل المعتاد (Substation no، Task no، …).'});
 else{var ex=c.taskNo&&S[c.typ].filter(function(x){return String(x.taskNo||x.faultNo)===c.taskNo})[0];
  CH.msgs.push({who:'bot',card:c,err:ex?'رقم المهمة '+c.taskNo+' مسجل مسبقاً في البرنامج'+(isOpen(ex)?'':' (منتهي)')+'. افتح السجل من القائمة إذا تبي تعدّله.':(miss.length?'ناقص: '+miss.join('، ')+'. اكتبه في الخانة ثم اضغط «تسجيل».':''),dup:ex?ex._id:''})}
 renderChat()}
async function chSave(i){var m=CH.msgs[i];if(!m||!m.card||m.done||!db)return;var c=m.card,ek=c.typ,hv=ek==='hv';
 ['taskNo','stationNo','feederNo'].forEach(function(k){c[k]=nd(String(c[k]||'')).replace(/\s+/g,'')});
 var miss=chCheck(c);if(miss.length){m.err='ناقص: '+miss.join('، ')+'.';renderChat();return}
 var ex=S[ek].filter(function(x){return String(x.taskNo||x.faultNo)===c.taskNo})[0];if(ex){m.err='رقم المهمة '+c.taskNo+' مسجل مسبقاً في البرنامج.';renderChat();return}
 var d={faultNo:c.taskNo,taskNo:c.taskNo,feederNo:c.feederNo||'',desc:String(c.desc||'').trim(),date:c.date||todayStr(),contractor:c.contractor||'',actions:String(c.actions||'').trim(),status:'جديد',source:'chat',chatText:(CH.msgs[i-1]&&CH.msgs[i-1].text)||''};
 if(hv){d.isoPoints=c.isoPoints||'';d.stationNo='';if(c.ada)d.ada=c.ada;if(c.direction)d.direction=c.direction}
 else{d.stationNo=c.stationNo;d.subscription=c.subscription||'';if(c.customers)d.customers=String(c.customers);
  var reg=S.stations.filter(function(s){return String(s.no)===c.stationNo})[0];if(reg){d.region=reg.region||'';d.district=reg.district||'';d.location=reg.address||reg.name||''}}
 if(c.lat&&c.lng&&!isNaN(+c.lat)&&!isNaN(+c.lng)){d.mapLat=+c.lat;d.mapLng=+c.lng}
 applyRes(d,resolveFault(d));d.createdAt=now();d.createdBy=uid||'';d.updatedAt=now();d.updatedBy=uid||'';
 var id=db.collection(E[ek].coll).doc().id;
 try{await db.doc(E[ek].coll+'/'+id).set(d);logOp('إضافة',E[ek],'من الشات: '+labelOf(ek,d));m.done=id;m.err='';
  CH.msgs.push({who:'bot',cls:'ok',html:'تم تسجيل العطل '+esc(d.taskNo)+(hv?' على الرئيسي '+esc(d.feederNo):' على المحطة '+esc(d.stationNo))+(d.consultant?' · الاستشاري: '+esc(d.consultant):'')+'. يطلع الحين في «'+esc(E[ek].t)+'» وفي الخريطة.'})}
 catch(x){m.err='تعذّر التسجيل: '+((x&&x.code==='permission-denied')||(x&&x.code==='invalid_argument')?'لا تملك صلاحية التسجيل':((x&&x.message)||'خطأ'))}
 renderChat()}
"""
one('/* ---------- dashboard ---------- */', JS + '\n/* ---------- dashboard ---------- */')

# nav + routing
one("['hv','أعطال المتوسط','tower'],", "['hv','أعطال المتوسط','tower'],['chat','تسجيل بلاغ','plus'],")
one("else if(view==='map')renderMap();", "else if(view==='map')renderMap();else if(view==='chat')renderChat();")
# events
one(" else if(a==='wmcancel')wmCancel();", """ else if(a==='wmcancel')wmCancel();
 else if(a.indexOf('chtyp:')===0){CH.typ=a.slice(6);renderChat()}
 else if(a==='chsend')chSend();
 else if(a.indexOf('chsave:')===0)chSave(+a.slice(7));
 else if(a.indexOf('chdrop:')===0){CH.msgs.splice(+a.slice(7),1);renderChat()}""")
# a chat fault that later shows up in Excel follows Excel from then on (closes when it leaves the file)
one("var p={updatedAt:now(),updatedBy:uid||''};it.ch.forEach(function(k){p[k]=it.d[k]});",
    "var p={updatedAt:now(),updatedBy:uid||''};it.ch.forEach(function(k){p[k]=it.d[k]});if(it.ex.source==='chat')p.source='excel';")
open(p, 'w', encoding='utf-8').write(s)
print('chat patched', len(s))
