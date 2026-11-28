#!/usr/bin/env python3
"""Adds «تسجيل بلاغ» (report chat) to the program. Usage: chat_patch.py in.html out.html"""
import sys
src, dst = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8').read()

def one(old, new):
    global s
    assert s.count(old) == 1, 'not found once: ' + old[:80]
    s = s.replace(old, new)

CSS = r"""
/* ---------- report chat ---------- */
.ch{display:flex;flex-direction:column;height:calc(100vh - 150px);min-height:420px;max-width:860px;margin:0 auto;background:var(--panel);border:1px solid var(--line);border-radius:12px;overflow:hidden}
.ch-top{display:flex;gap:8px;align-items:center;padding:10px 12px;border-bottom:1px solid var(--line);background:var(--panel2);flex-wrap:wrap}
.ch-seg{display:inline-flex;background:var(--bg2);border:1px solid var(--line2);border-radius:999px;padding:3px}
.ch-seg button{border:0;background:none;color:var(--muted);font:inherit;font-weight:600;padding:7px 16px;border-radius:999px;cursor:pointer}
.ch-seg button.on{background:var(--blue);color:#fff}
.ch-top small{color:var(--muted);margin-inline-start:auto}
.ch-msgs{flex:1;overflow-y:auto;padding:16px 14px;display:flex;flex-direction:column;gap:12px}
.ch-b{max-width:min(560px,88%);padding:10px 14px;border-radius:16px;line-height:1.6;font-size:14px;white-space:pre-wrap;overflow-wrap:anywhere}
.ch-b.me{align-self:flex-start;background:var(--blue-w);border:1px solid rgba(45,140,255,.35);border-bottom-right-radius:4px}
.ch-b.bot{align-self:flex-end;background:var(--panel2);border:1px solid var(--line2);border-bottom-left-radius:4px;white-space:normal}
.ch-b .tg{display:inline-block;font-size:11.5px;font-weight:700;padding:1px 8px;border-radius:999px;background:var(--bg2);color:var(--muted);margin-bottom:4px}
.ch-card{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px 10px;margin:8px 0}
.ch-card label{display:flex;flex-direction:column;gap:3px;font-size:12px;color:var(--muted);min-width:0}
.ch-card label.full{grid-column:1/-1}
.ch-card input,.ch-card select,.ch-card textarea{font:inherit;font-size:14px;color:var(--fg);background:var(--bg2);border:1px solid var(--line2);border-radius:8px;padding:7px 9px;min-width:0}
.ch-card textarea{min-height:52px;resize:vertical}
.ch-card .req input{border-color:rgba(255,85,96,.6)}
.ch-note{font-size:12.5px;color:var(--muted);margin-top:4px}
.ch-note.w{color:var(--yellow)}.ch-note.bad{color:var(--red)}.ch-note.ok{color:var(--green)}
.ch-in{display:flex;gap:8px;align-items:flex-end;padding:10px 12px;border-top:1px solid var(--line);background:var(--panel2)}
.ch-in textarea{flex:1;min-width:0;font:inherit;font-size:14px;color:var(--fg);background:var(--bg2);border:1px solid var(--line2);border-radius:12px;padding:10px 12px;min-height:46px;max-height:40vh;resize:none;line-height:1.5}
.ch-in .btn{height:46px}
.ch-empty{margin:auto;text-align:center;color:var(--muted);max-width:420px;line-height:1.8}
.ch-empty pre{direction:ltr;text-align:left;background:var(--bg2);border:1px solid var(--line);border-radius:10px;padding:10px 12px;font-size:12px;color:var(--fg);white-space:pre-wrap;margin-top:10px}
@media (max-width:700px){.ch{height:calc(100vh - 120px);border-radius:0;border-left:0;border-right:0}.ch-card{grid-template-columns:minmax(0,1fr)}}
"""
# put the CSS just before the end of the main <style>
i = s.index('</style>')
s = s[:i] + CSS + s[i:]

JS = r"""
/* ---------- report chat: paste a WhatsApp report, review, register ---------- */
var CH={typ:'lv',msgs:[],draft:'',n:0};
var CHF={lv:[['taskNo','رقم المهمة',1],['stationNo','رقم المحطة',1],['subscription','رقم الاشتراك'],['feederNo','رقم الفيدر'],['desc','وصف العطل',0,1],['customers','عدد المشتركين المتأثرين'],['date','تاريخ البلاغ'],['contractor','المقاول'],['actions','الملاحظات / الإجراء',0,1]],
 hv:[['taskNo','رقم المهمة',1],['feederNo','الرئيسي (رقم الفيدر)',1],['isoPoints','نقاط العزل'],['stationNo','رقم المحطة (إن وجد)'],['desc','وصف العطل',0,1],['customers','عدد المشتركين المتأثرين'],['date','تاريخ البلاغ'],['contractor','المقاول'],['actions','مستوى الإصلاح / الإجراء',0,1]]};
function chParse(text,hv){
 var d={taskNo:'',stationNo:'',subscription:'',feederNo:'',isoPoints:'',desc:'',customers:'',date:todayStr(),contractor:'',actions:'',lat:'',lng:''},free=[],prob='';
 var L=String(text||'').replace(/\r/g,'').split('\n');
 var lab=[[/^(sub\s*scription|subscr|account)\b|رقم\s*الاشتراك|^الاشتراك|^الاشتراكات/i,'subscription'],[/^(sub\s*station|s\/s|substation|station)\b|رقم\s*المحط[ةه]|^المحط[ةه]/i,'stationNo'],
  [/^(fe+d[ae]r|feeder|main\s*feeder|main)\b|^الفيدر|^الرئيسي[ةه]?|رقم\s*الفيدر|رقم\s*الدائر[ةه]/i,'feederNo'],[/^(task|job)\b|رقم\s*المهم[ةه]|^المهم[ةه]/i,'taskNo'],
  [/^(problem|fault|issue)\b|^المشكل[ةه]|^العطل|^نوع\s*العطل|^وصف\s*العطل/i,'prob'],[/^(customers?|cust|consumers?)\b|عدد\s*المشتركين|^المشتركين|^المتأثرين/i,'customers'],
  [/^(location|loc|site)\b|^الموقع|^اللوكيشن/i,'loc'],[/^(iso(lation)?(\s*points?)?|isolat)\b|^نقاط\s*العزل|^العزل/i,'isoPoints'],[/^(contractor)\b|^المقاول/i,'contractor'],[/^(date)\b|^التاريخ/i,'date']];
 L.forEach(function(raw){var ln=nd(raw).replace(/^[\s‏‎*•▪️◽️🔸🔹🔶🔷➖\-–—_:.]+/,'').replace(/[‏‎]/g,'').trim();if(!ln||/^[-_—–=]{3,}$/.test(ln))return;
  var tk=ln.match(/^(\d{6,})\s*رقم\s*المهم[ةه]$/)||ln.match(/^رقم\s*المهم[ةه]\s*[:：]?\s*(\d{6,})$/);if(tk){d.taskNo=tk[1];return}
  var ci=ln.search(/[:：]/),key=null,val='';
  if(ci>0){var k=ln.slice(0,ci).trim().replace(/\s+no\.?$/i,'').replace(/\s+number$/i,'');lab.some(function(x){if(x[0].test(k)){key=x[1];return true}});val=ln.slice(ci+1).trim()}
  if(!key){lab.some(function(x){var m=ln.match(x[0]);if(m&&m.index===0){var rest=ln.slice(m[0].length).replace(/^\s*(no\.?|number)?\s*[:：]?\s*/i,'');if(rest){key=x[1];val=rest}return true}})}
  if(!key){free.push(ln);return}
  if(key==='prob'){prob=val;return}
  if(key==='loc'){var g=val.match(/(-?\d{1,2}\.\d{3,})\s*[, ]\s*(-?\d{1,3}\.\d{3,})/);if(g){d.lat=g[1];d.lng=g[2]}else if(/https?:\/\//.test(val))d.mapUrl=val;return}
  if(key==='customers'){var c=val.match(/\d+/);d.customers=c?c[0]:val;return}
  if(key==='date'){var xd=xDate(val);if(xd&&xd.d)d.date=xd.d;return}
  if(key==='contractor'){d.contractor=val;return}
  if(key==='taskNo'||key==='stationNo'||key==='feederNo'){val=val.replace(/\s+/g,'');if(key!=='feederNo'||!/^\d+$/.test(val)){var mm=val.match(/\d+/);if(key!=='feederNo')val=mm?mm[0]:''}}
  if(key==='isoPoints')val=val.replace(/\s*[-–—\/|،,]\s*/g,' - ');
  if(val)d[key]=val});
 // free lines: an Arabic description and/or a long number = task
 free.forEach(function(ln){var m=ln.match(/^(\d{7,})$/);if(m&&!d.taskNo){d.taskNo=m[1];return}if(/[؀-ۿ]/.test(ln)&&!d.desc)d.desc=ln;else if(!/^\d+$/.test(ln))d.actions=d.actions?d.actions+' · '+ln:ln});
 if(!d.desc)d.desc=prob;else if(prob&&d.desc.indexOf(prob)<0)d.desc=d.desc+' ('+prob+')';
 if(hv&&!d.feederNo&&d.stationNo&&!d.isoPoints){d.feederNo=d.stationNo;d.stationNo=''}
 if(d.contractor){var cn=norm(d.contractor).replace(/\s+/g,''),rc=S.contractors.filter(function(c){return norm(c.name).replace(/\s+/g,'')===cn})[0];if(rc)d.contractor=rc.name}
 return d}
function chCheck(m){var d=m.d,hv=m.t==='hv',n=[];
 if(!d.taskNo)n.push(['bad','رقم المهمة مطلوب، هو اللي يربط العطل بملف Excel.']);
 if(!hv&&!d.stationNo)n.push(['bad','رقم المحطة مطلوب للمنخفض.']);
 if(hv&&!d.feederNo)n.push(['bad','رقم الرئيسي مطلوب للمتوسط.']);
 var ex=d.taskNo&&S[m.t].filter(function(f){return String(f.taskNo||f.faultNo)===String(d.taskNo)})[0];
 if(ex)n.push(['w','رقم المهمة '+d.taskNo+' مسجل مسبقاً'+(isOpen(ex)?'':' (منتهي)')+'. التسجيل يحدّث نفس العطل ولا يكرره.']);
 if(!hv&&d.stationNo){var reg=S.stations.filter(function(x){return String(x.no)===d.stationNo})[0];if(!reg)n.push(['w',REFst==='ok'&&refOf(d.stationNo)&&!refOf(d.stationNo).none?'المحطة غير مسجلة في النظام، وموقعها موجود في دليل GIS.':'المحطة غير مسجلة في النظام.'])}
 if(d.contractor&&!S.contractors.some(function(c){return norm(c.name)===norm(d.contractor)}))n.push(['w','المقاول «'+d.contractor+'» غير موجود في قائمة المقاولين.']);
 return {notes:n,ok:!n.some(function(x){return x[0]==='bad'}),ex:ex}}
function chCard(m,i){var hv=m.t==='hv',ck=chCheck(m),dis=m.done?' disabled':'';
 var cons=S.contractors.map(function(c){return c.name}).sort();
 return '<div class="ch-card">'+CHF[m.t].map(function(f){var v=m.d[f[0]]||'',req=f[2]&&!v?' req':'';
  if(f[0]==='contractor')return '<label class="'+req+'"><span>'+f[1]+'</span><select data-chf="'+i+'|contractor"'+dis+'><option value="">— بدون —</option>'+cons.concat(v&&cons.indexOf(v)<0?[v]:[]).map(function(c){return '<option'+(c===v?' selected':'')+'>'+esc(c)+'</option>'}).join('')+'</select></label>';
  if(f[0]==='date')return '<label><span>'+f[1]+'</span><input type="date" data-chf="'+i+'|date" value="'+esc(v)+'"'+dis+'></label>';
  if(f[3])return '<label class="full'+req+'"><span>'+f[1]+'</span><textarea data-chf="'+i+'|'+f[0]+'"'+dis+'>'+esc(v)+'</textarea></label>';
  return '<label class="'+req+'"><span>'+f[1]+'</span><input data-chf="'+i+'|'+f[0]+'" value="'+esc(v)+'"'+(/No|isoPoints|subscription/.test(f[0])?' dir="ltr"':'')+dis+'></label>'}).join('')+'</div>'+
  (m.done?'<div class="ch-note ok">✓ '+esc(m.done)+'</div>'+(m.id?'<div class="ft" style="margin:6px 0 0"><button class="btn sm" data-open="'+m.t+'|'+esc(m.id)+'">فتح السجل</button></div>':''):
  ck.notes.map(function(x){return '<div class="ch-note '+x[0]+'">'+esc(x[1])+'</div>'}).join('')+
  '<div class="ft" style="margin:8px 0 0"><button class="btn pri" data-act="chsave:'+i+'"'+(ck.ok?'':' disabled')+'>'+ic('plus')+(ck.ex?'تحديث العطل':'تسجيل العطل')+'</button><button class="btn" data-act="chdrop:'+i+'">إلغاء</button></div>'+(m.err?'<div class="ch-note bad">'+esc(m.err)+'</div>':''))}
function renderChat(){var hv=CH.typ==='hv';
 if(!canWrite){$('#main').innerHTML='<div class="ph"><div><h1>تسجيل بلاغ</h1></div></div><div class="box warn">تسجيل البلاغات من الشات للمحرر والمدير فقط.</div>';return}
 var body=CH.msgs.length?CH.msgs.map(function(m,i){
   if(m.who==='me')return '<div class="ch-b me">'+esc(m.text)+'</div>';
   if(m.card)return '<div class="ch-b bot"><span class="tg">'+(m.t==='hv'?'الضغط المتوسط':'الضغط المنخفض')+'</span><div>'+(m.done?'تم التسجيل:':'قرأت البلاغ، راجع الحقول ثم اضغط التسجيل:')+'</div>'+chCard(m,i)+'</div>';
   return '<div class="ch-b bot">'+esc(m.text)+'</div>'}).join(''):
  '<div class="ch-empty"><b>اختر نوع العطل من فوق، ثم الصق البلاغ كما وصلك</b><br>أقرأ رقم المحطة والاشتراك والفيدر والمهمة والوصف، وتراجعها قبل التسجيل.<pre>🔸Subscription no : 776-66-52\n🔸Substation   no : 61667\n🔸Fedar   no :  4\n🔸 Problem :  L1 Cable Nagic\n🔸 customers : 9\nفاز ناقص على مجموعة\n52304865رقم المهمه</pre></div>';
 $('#main').innerHTML='<div class="ph"><div><h1>تسجيل بلاغ</h1><p>الصق البلاغ، راجع الحقول، وسجّله فيظهر في البرنامج مثل اللي يُسجَّل من Excel</p></div></div>'+
  '<div class="ch"><div class="ch-top"><div class="ch-seg" role="tablist"><button data-act="chtyp:lv" class="'+(hv?'':'on')+'">الضغط المنخفض</button><button data-act="chtyp:hv" class="'+(hv?'on':'')+'">الضغط المتوسط</button></div><small>'+(hv?'بلاغ متوسط: الرئيسي ونقاط العزل':'بلاغ منخفض: المحطة والاشتراك والفيدر')+'</small></div>'+
  '<div class="ch-msgs" id="ch_msgs">'+body+'</div>'+
  '<div class="ch-in"><textarea id="ch_in" placeholder="الصق نص البلاغ هنا…" rows="2"></textarea><button class="btn pri" data-act="chsend">قراءة</button></div></div>';
 var t=$('#ch_in');t.value=CH.draft;
 t.addEventListener('input',function(){CH.draft=t.value;t.style.height='auto';t.style.height=Math.min(t.scrollHeight,window.innerHeight*.4)+'px'});
 t.addEventListener('keydown',function(e){if(e.key==='Enter'&&(e.ctrlKey||e.metaKey)){e.preventDefault();chSend()}});
 $('#ch_msgs').addEventListener('input',function(e){var k=e.target.dataset.chf;if(!k)return;var p=k.split('|'),m=CH.msgs[+p[0]];if(!m||m.done)return;m.d[p[1]]=e.target.value.trim();chRefresh(+p[0])});
 $('#ch_msgs').addEventListener('change',function(e){var k=e.target.dataset.chf;if(!k)return;var p=k.split('|'),m=CH.msgs[+p[0]];if(!m||m.done)return;m.d[p[1]]=e.target.value.trim();chRefresh(+p[0])});
 var ms=$('#ch_msgs');ms.scrollTop=ms.scrollHeight;
 if(CH.focus){CH.focus=false;t.focus()}}
function chRefresh(i){var m=CH.msgs[i],b=$('#ch_msgs').children[i];if(!b||!m)return;
 // update notes + button without re-rendering inputs (keeps the caret)
 var ck=chCheck(m);[].forEach.call(b.querySelectorAll('.ch-note'),function(n){n.remove()});
 var ft=b.querySelector('.ft');if(ft){ft.insertAdjacentHTML('beforebegin',ck.notes.map(function(x){return '<div class="ch-note '+x[0]+'">'+esc(x[1])+'</div>'}).join(''));var sb=ft.querySelector('[data-act^="chsave:"]');if(sb){sb.disabled=!ck.ok;sb.lastChild.textContent=ck.ex?'تحديث العطل':'تسجيل العطل'}}
 [].forEach.call(b.querySelectorAll('[data-chf]'),function(el){var f=el.dataset.chf.split('|')[1],req=CHF[m.t].filter(function(x){return x[0]===f})[0];if(req&&req[2])el.parentNode.classList.toggle('req',!m.d[f])})}
function chSend(){if(!canWrite)return;var t=$('#ch_in'),v=(t?t.value:CH.draft).trim();if(!v)return;
 CH.msgs.push({who:'me',text:v});var d=chParse(v,CH.typ==='hv');
 if(!d.taskNo&&!d.stationNo&&!d.feederNo&&!d.desc)CH.msgs.push({who:'bot',text:'ما قدرت أقرأ بيانات عطل من هالرسالة. الصق البلاغ كامل (فيه رقم المحطة أو الرئيسي ورقم المهمة).'});
 else CH.msgs.push({who:'bot',card:1,t:CH.typ,d:d});
 CH.draft='';CH.focus=true;renderChat()}
/* write the registered fault into the linked Excel file (website only: window.pgiExcelWrite is provided by the site) */
async function chExcel(ek,f){var sv=drvSaved();if(!sv)throw new Error('ملف Excel غير مربوط');
 var m=await claude.use('mcp');if(!m)throw new Error('الاتصال غير متاح');
 var r=await m.callTool(DRVS,'download_file_content',{fileId:sv.id,exportMimeType:DRVX},{cache:false}),p=drvPl(r),b64=p&&(p.content||p.data);
 if(!b64||typeof b64!=='string')throw new Error('لم يصل محتوى الملف');
 var X=await loadXlsx(),wb=X.read(b64,{type:'base64',cellDates:true}),re=ek==='hv'?/متوسط|عالي/:/منخفض/,nm=wb.SheetNames.filter(function(n){return re.test(n)})[0];
 if(!nm)throw new Error('لم أجد ورقة '+(ek==='hv'?'«المتوسط»':'«المنخفض»'));
 var ws=wb.Sheets[nm],rg=X.utils.decode_range(ws['!ref']||'A1'),aoa=X.utils.sheet_to_json(ws,{header:1,raw:true,defval:''}),hi=0;
 for(var i=0;i<Math.min(aoa.length,10);i++){var mm=impMap(aoa[i]||[]);if(mm.stationNo!=null||mm.taskNo!=null){hi=i;break}}
 var map=impMap(aoa[hi]||[]),tc=map.taskNo!=null?map.taskNo:map.faultNo;if(tc==null)throw new Error('لم أجد عمود «رقم المهمة» في الورقة');
 var cells={},put=function(k,v){if(map[k]!=null&&v!=null&&String(v)!=='')cells[map[k]+rg.s.c+1]=String(v)};
 put('taskNo',f.taskNo);put('stationNo',f.stationNo);put('subscription',f.subscription);put('feederNo',f.feederNo);put('desc',f.desc);put('date',f.date);put('contractor',f.contractor);put('actions',f.actions);put('consultant',f.consultant);
 if(ek==='hv'&&f.isoPoints&&map.iso.length){var ip=String(f.isoPoints).split(/\s*-\s*/);map.iso.forEach(function(ci,j){if(ip[j])cells[ci+rg.s.c+1]=ip[j]})}
 var row=0;for(var q=hi+1;q<aoa.length;q++){if(String(nd(aoa[q][tc]==null?'':aoa[q][tc])).replace(/\s+/g,'')===String(f.taskNo)){row=q+rg.s.r+1;break}}
 var res=await window.pgiExcelWrite({sheet:nm,row:row,headerRow:hi+rg.s.r+1,taskCol:tc+rg.s.c+1,task:String(f.taskNo),cells:cells});
 return row?'وتحدّث صفه في Excel (ورقة «'+nm+'» صف '+(res&&res.row||row)+')':'وانضاف في Excel (ورقة «'+nm+'» صف '+(res&&res.row||'جديد')+')'}
async function chSave(i){var m=CH.msgs[i];if(!m||m.done||m.busy||!canWrite)return;var ck=chCheck(m);if(!ck.ok)return;
 if(!db){m.err='قاعدة البيانات غير متاحة في هذا العرض.';renderChat();return}
 m.busy=1;var b=$('[data-act="chsave:'+i+'"]');if(b)b.disabled=true;
 var e=E[m.t],d=m.d,ex=ck.ex,hv=m.t==='hv';
 var data={taskNo:d.taskNo,faultNo:d.taskNo,stationNo:d.stationNo||'',feederNo:d.feederNo||'',desc:d.desc||'',date:d.date||todayStr(),contractor:d.contractor||'',actions:d.actions||''};
 if(!hv)data.subscription=d.subscription||'';else data.isoPoints=d.isoPoints||'';
 if(d.customers)data.customers=d.customers;
 try{
  if(ex){var p={updatedAt:now(),updatedBy:uid||''};Object.keys(data).forEach(function(k){if(data[k]&&String(ex[k]||'')!==String(data[k]))p[k]=data[k]});if(!isOpen(ex))p.status='تحت المعالجة';
   await db.doc(e.coll+'/'+ex._id).update(p);m.id=ex._id;m.done='تم تحديث العطل '+d.taskNo+' ('+(Object.keys(p).length-2)+' حقل)'}
  else{
   if(!hv&&data.stationNo){var reg=S.stations.filter(function(x){return String(x.no)===data.stationNo})[0];if(reg){data.region=reg.region||'';data.district=reg.district||'';data.location=reg.address||reg.name||''}}
   if(d.lat&&d.lng){data.mapLat=+d.lat;data.mapLng=+d.lng}else if(d.mapUrl)data.mapUrl=d.mapUrl;
   applyRes(data,resolveFault(data));
   data.status='جديد';data.source='chat';data.chatRaw=(CH.msgs[i-1]&&CH.msgs[i-1].text||'').slice(0,2000);
   data.createdAt=now();data.createdBy=uid||'';data.updatedAt=now();data.updatedBy=uid||'';
   var id=db.collection(e.coll).doc().id;await db.doc(e.coll+'/'+id).set(data);m.id=id;m.done='تم تسجيل العطل '+d.taskNo+' في '+e.t}
  logOp(ex?'تعديل':'إضافة',e,'من الشات: رقم '+d.taskNo);m.err='';
  if(typeof window.pgiExcelWrite==='function'){m.done+=' · جارٍ الكتابة في Excel…';renderChat();try{var r=await chExcel(m.t,ex?Object.assign({},ex,data):data);m.done=m.done.replace(' · جارٍ الكتابة في Excel…',' · '+r)}catch(x){m.done=m.done.replace(' · جارٍ الكتابة في Excel…','');m.err='سُجّل في البرنامج، لكن لم يُكتب في Excel: '+((x&&x.message)||'خطأ')}}
 }catch(x){m.err='تعذّر التسجيل: '+(x&&(x.code==='permission-denied'||x.code==='invalid_argument')?'لا تملك صلاحية التسجيل':((x&&x.message)||'خطأ'))}
 m.busy=0;renderChat()}

/* ---------- dashboard ---------- */"""
one("\n/* ---------- dashboard ---------- */", JS)

# nav + router + events
one("['hv','أعطال المتوسط','tower'],['|'],", "['hv','أعطال المتوسط','tower'],['chat','تسجيل بلاغ','plus',0,1],['|'],")
one("  if(n[3]&&!isAdmin)return '';", "  if(n[3]&&!isAdmin)return '';if(n[4]&&!canWrite)return '';")
one("else if(view==='map')renderMap();", "else if(view==='map')renderMap();else if(view==='chat')renderChat();")
one(" else if(a==='wmcancel')wmCancel();", """ else if(a==='wmcancel')wmCancel();
 else if(a.indexOf('chtyp:')===0){CH.typ=a.slice(6);renderChat()}
 else if(a==='chsend')chSend();
 else if(a.indexOf('chsave:')===0)chSave(+a.slice(7));
 else if(a.indexOf('chdrop:')===0){CH.msgs.splice(+a.slice(7)-1,2);renderChat()}""")
# a chat fault found later in Excel follows the Excel lifecycle from then on
one("var p={updatedAt:now(),updatedBy:uid||''};it.ch.forEach(function(k){p[k]=it.d[k]});",
    "var p={updatedAt:now(),updatedBy:uid||''};it.ch.forEach(function(k){p[k]=it.d[k]});if(it.ex.source==='chat')p.source='excel';")
# planImport: a chat fault that matches with no field change still adopts source=excel
one("else{it.state='skip';it.notes=['موجود ولا تغيير']}", "else if(ex.source==='chat'){it.state='upd';it.ex=ex;it.ch=[];it.notes=['مسجل من الشات، يُربط بملف Excel']}else{it.state='skip';it.notes=['موجود ولا تغيير']}")
one("EXTRA={users:1,trash:1,backup:1,reports:1,map:1}", "EXTRA={users:1,trash:1,backup:1,reports:1,map:1,chat:1}")
open(dst, 'w', encoding='utf-8').write(s)
print('ok')
