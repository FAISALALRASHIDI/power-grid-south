#!/usr/bin/env python3
"""Report chat, step 2: find the district (الحي) from the station/feeder location and pick the consultant
from the 41 zones; notes default to «بلاغ جديد». Usage: chat2_patch.py in.html out.html"""
import sys
src, dst = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8').read()

def one(old, new):
    global s
    assert s.count(old) == 1, 'not found once: ' + old[:80]
    s = s.replace(old, new)

# fields: district + consultant in both cards
one("['customers','عدد المشتركين المتأثرين'],['date','تاريخ البلاغ'],['contractor','المقاول'],['actions','الملاحظات / الإجراء',0,1]]",
    "['customers','عدد المشتركين المتأثرين'],['date','تاريخ البلاغ'],['district','الحي'],['consultant','الاستشاري'],['contractor','المقاول'],['actions','الملاحظات / الإجراء',0,1]]")
one("['customers','عدد المشتركين المتأثرين'],['date','تاريخ البلاغ'],['contractor','المقاول'],['actions','مستوى الإصلاح / الإجراء',0,1]]",
    "['customers','عدد المشتركين المتأثرين'],['date','تاريخ البلاغ'],['district','الحي'],['consultant','الاستشاري'],['contractor','المقاول'],['actions','مستوى الإصلاح / الإجراء',0,1]]")
# parser: notes default + new keys
one("var d={taskNo:'',stationNo:'',subscription:'',feederNo:'',isoPoints:'',desc:'',customers:'',date:todayStr(),contractor:'',actions:'',lat:'',lng:''}",
    "var d={taskNo:'',stationNo:'',subscription:'',feederNo:'',isoPoints:'',desc:'',customers:'',date:todayStr(),district:'',consultant:'',contractor:'',actions:'',lat:'',lng:''}")
one(" if(hv&&!d.feederNo&&d.stationNo&&!d.isoPoints){d.feederNo=d.stationNo;d.stationNo=''}",
    " if(hv&&!d.feederNo&&d.stationNo&&!d.isoPoints){d.feederNo=d.stationNo;d.stationNo=''}\n if(!d.actions)d.actions='بلاغ جديد';")

# card: consultant select + area line
one("  if(f[0]==='date')return",
    "  if(f[0]==='consultant'){var cl=uniq(S.zones.map(function(z){return z.consultant}).filter(Boolean)).sort();return '<label><span>'+f[1]+(m.cauto?' <em style=\"font-style:normal;color:var(--green)\">· تلقائي</em>':'')+'</span><select data-chf=\"'+i+'|consultant\"'+dis+'><option value=\"\">— غير محدد —</option>'+cl.concat(v&&cl.indexOf(v)<0?[v]:[]).map(function(c){return '<option'+(c===v?' selected':'')+'>'+esc(c)+'</option>'}).join('')+'</select></label>'}\n  if(f[0]==='date')return")
one("  (m.done?'<div class=\"ch-note ok\">✓ '",
    "  (m.area?'<div class=\"ch-note ch-area'+(m.area.bad?' w':'')+'\">📍 '+esc(m.area.text)+'</div>':'')+\n  (m.done?'<div class=\"ch-note ok\">✓ '")

JS = r"""
/* district + consultant for a chat report: location of the station (registered or GIS) / feeder / first isolation point,
   reverse-geocoded to the district name (website: OpenStreetMap; fallback: nearest known district), then the zones table */
function chCoords(d,hv){
 var st=d.stationNo&&M.stationById[d.stationNo];if(st&&+st.lat&&+st.lng)return {p:[+st.lat,+st.lng],src:'موقع المحطة '+d.stationNo+' المسجّل'};
 var cand=[];if(d.stationNo)cand.push(d.stationNo);if(hv&&d.isoPoints)String(d.isoPoints).split(/\s*-\s*/).forEach(function(x){if(x)cand.push(x)});
 for(var i=0;i<cand.length;i++){var r=refOf(cand[i]);if(r&&r.lat)return {p:[r.lat,r.lng],src:'موقع المحطة '+cand[i]+' في دليل GIS'};if(r&&r.multi)return {p:r.multi[0],src:'موقع المحطة '+cand[i]+' في دليل GIS'}}
 if(d.feederNo&&M.fdNo&&M.fdNo[d.feederNo]&&M.fdNo[d.feederNo].length===1){var fd=M.fdNo[d.feederNo][0];if(+fd.lat&&+fd.lng)return {p:[+fd.lat,+fd.lng],src:'موقع الفيدر '+d.feederNo+' المسجّل'}}
 return null}
function chNearest(p){var best=null,bd=1e9;Object.keys(DGEO).forEach(function(n){var g=DGEO[n],dy=(g[0]-p[0])*111,dx=(g[1]-p[1])*101,dd=Math.sqrt(dx*dx+dy*dy);if(dd<bd){bd=dd;best=n}});return bd<=2.5?best:''}
var CHGEO={};
async function chGeo(p){var k=p[0].toFixed(4)+','+p[1].toFixed(4);if(CHGEO[k]!=null)return CHGEO[k];var name='';
 try{var r=await fetch('https://nominatim.openstreetmap.org/reverse?format=jsonv2&zoom=16&accept-language=ar&lat='+p[0]+'&lon='+p[1]);
  if(r.ok){var j=await r.json(),a=(j&&j.address)||{};name=a.suburb||a.neighbourhood||a.quarter||a.city_district||''}}catch(e){}
 name=String(name).replace(/^حي\s+/,'').trim();CHGEO[k]=name;return name}
function chConsult(m){var d=m.d,f={district:d.district,stationNo:d.stationNo,feederNo:d.feederNo},res=resolveFault(f);
 if(res.consultant){if(!d.consultant||m.cauto){d.consultant=res.consultant;m.cauto=1}}
 else if(m.cauto){d.consultant='';m.cauto=0}
 return res}
async function chArea(i){var m=CH.msgs[i];if(!m||!m.card||m.done)return;var d=m.d,hv=m.t==='hv',key=[d.stationNo,d.feederNo,d.isoPoints].join('|');
 if(m.areaKey===key&&m.area)return;m.areaKey=key;
 var c=chCoords(d,hv);
 if(!c){m.area={text:'ما لقيت موقع للمحطة أو الرئيسي، اكتب الحي يدوياً ليتحدد الاستشاري.',bad:1};chConsult(m);if(view==='chat')renderChat();return}
 m.area={text:'جارٍ تحديد الحي من '+c.src+'…'};if(view==='chat')renderChat();
 var name=await chGeo(c.p),how='OpenStreetMap';if(!name){name=chNearest(c.p);how='أقرب حي معروف'}
 if(CH.msgs[i]!==m||m.done)return;
 if(name&&(!d.district||m.dauto)){d.district=name;m.dauto=1}
 var res=chConsult(m);
 m.area=name?{text:'الحي «'+name+'» من '+c.src+' ('+how+')'+(res.consultant?' ← الاستشاري '+res.consultant+(res.zone?' (نطاق '+res.zone.name+')':''):' — الحي غير موجود في جدول الاستشاريين، اختر الاستشاري يدوياً'),bad:!res.consultant}:{text:'ما قدرت أحدد الحي من '+c.src+'، اكتبه يدوياً.',bad:1};
 if(view==='chat')renderChat()}
"""
one("function chCheck(m){", JS.strip('\n') + "\nfunction chCheck(m){")

# start the lookup when a card is created, and again when the identifying fields change
one(" else CH.msgs.push({who:'bot',card:1,t:CH.typ,d:d});\n CH.draft='';CH.focus=true;renderChat()}",
    " else CH.msgs.push({who:'bot',card:1,t:CH.typ,d:d});\n CH.draft='';CH.focus=true;renderChat();var li=CH.msgs.length-1;if(CH.msgs[li].card)chArea(li)}")
one("$('#ch_msgs').addEventListener('change',function(e){var k=e.target.dataset.chf;if(!k)return;var p=k.split('|'),m=CH.msgs[+p[0]];if(!m||m.done)return;m.d[p[1]]=e.target.value.trim();chRefresh(+p[0])});",
    "$('#ch_msgs').addEventListener('change',function(e){var k=e.target.dataset.chf;if(!k)return;var p=k.split('|'),i=+p[0],m=CH.msgs[i];if(!m||m.done)return;m.d[p[1]]=e.target.value.trim();\n  if(p[1]==='consultant')m.cauto=0;\n  if(p[1]==='district'){m.dauto=0;var r=chConsult(m);m.area={text:m.d.district?('الحي «'+m.d.district+'»'+(r.consultant?' ← الاستشاري '+r.consultant:' غير موجود في جدول الاستشاريين')):'بدون حي',bad:!r.consultant};renderChat();return}\n  if(p[1]==='stationNo'||p[1]==='feederNo'||p[1]==='isoPoints'){chArea(i);return}\n  chRefresh(i)});")

# save: keep district, and a manually chosen consultant when the zones table gives none
one("   applyRes(data,resolveFault(data));\n   data.status='جديد';data.source='chat';",
    "   if(d.district)data.district=d.district;\n   applyRes(data,resolveFault(data));\n   if(!data.consultant&&d.consultant){data.consultant=d.consultant;data.consultantStatus='manual';data.consultantReason='اختير في شات التسجيل'}\n   data.status='جديد';data.source='chat';")
# an update from the chat also fills the consultant when the record has none
one("  if(ex){var p={updatedAt:now(),updatedBy:uid||''};Object.keys(data).forEach(function(k){",
    "  if(ex&&d.district&&!ex.district)data.district=d.district;if(ex&&d.consultant&&!ex.consultant){data.consultant=d.consultant;data.consultantStatus='manual';data.consultantReason='اختير في شات التسجيل'}\n  if(ex){var p={updatedAt:now(),updatedBy:uid||''};Object.keys(data).forEach(function(k){")
open(dst, 'w', encoding='utf-8').write(s)
print('ok')
