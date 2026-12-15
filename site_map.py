"""Website-only «خريطة الأعمال»: full-screen MapLibre vector map (OpenFreeMap, Arabic labels),
glass UI, contractor filter, bottom detail card, search, satellite layer and contractor distance lines.
The Claude artifact keeps its own Leaflet map (external map tiles are blocked there).
Data, saving and the «إضافة موقع» flow are the program's own (kmlData, wmSave, stations/faults writes)."""

ML = 'https://unpkg.com/maplibre-gl@4.7.1/dist/'
RTL = 'https://unpkg.com/@mapbox/mapbox-gl-rtl-text@0.3.0/dist/mapbox-gl-rtl-text.js'
STYLE = 'https://tiles.openfreemap.org/styles/positron'
SAT = 'https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}'

CSS = r""".wm-cbadge{display:inline-flex;align-items:center;gap:6px;white-space:nowrap;background:rgba(11,18,32,.92);color:#e6fbff;border:1px solid #00E5FF;border-radius:8px;padding:2px 8px;font:600 11.5px/1.6 Tahoma,sans-serif;direction:ltr;box-shadow:0 0 10px rgba(0,229,255,.35);pointer-events:none}
.wm-cbadge b{color:#00E5FF}.wm-cbadge i{width:1px;height:12px;background:rgba(0,229,255,.45)}
.wm-wrap{position:fixed;inset:0;z-index:40;background:#f6f6f5;overflow:hidden;color:#1f2328;font-family:"IBM Plex Sans Arabic",Tahoma,sans-serif}
body:has(#wm_wrap){overflow:hidden}
body:has(#wm_wrap) #pgiChip{display:none}
#wm_map{position:absolute;inset:0}
.wm-wrap .g{background:rgba(255,255,255,.66);-webkit-backdrop-filter:blur(16px) saturate(1.6);backdrop-filter:blur(16px) saturate(1.6);border:1px solid rgba(255,255,255,.75);box-shadow:0 6px 22px rgba(20,28,38,.16)}
.wm-top{position:absolute;z-index:520;top:max(12px,env(safe-area-inset-top,0px));right:max(12px,env(safe-area-inset-right,0px));left:max(12px,env(safe-area-inset-left,0px));display:flex;flex-direction:column;gap:10px;pointer-events:none}
.wm-top>*{pointer-events:auto}
.wm-bar{display:flex;align-items:center;gap:6px;border-radius:999px;padding:5px 6px;max-width:640px;width:100%;margin-inline:auto;box-sizing:border-box}
.wm-bar input{flex:1;min-width:0;border:0;background:none;font:500 15px inherit;font-family:inherit;color:#1f2328;padding:10px 4px;outline:none}
.wm-bar input::placeholder{color:#59616a}
.wm-bar>svg{flex:none;color:#3c4650}
.wm-ib{flex:none;width:42px;height:42px;border:0;border-radius:50%;background:rgba(255,255,255,.7);color:#1f2328;display:grid;place-items:center;cursor:pointer}
.wm-ib:hover{background:rgba(255,255,255,.95)}
.wm-res{max-width:640px;width:100%;margin-inline:auto;border-radius:18px;max-height:min(52vh,420px);overflow-y:auto;box-sizing:border-box}
.wm-res button{display:flex;align-items:center;gap:10px;width:100%;border:0;border-bottom:1px solid rgba(0,0,0,.06);background:none;color:inherit;font:inherit;text-align:right;padding:10px 14px;cursor:pointer}
.wm-res button:hover{background:rgba(255,255,255,.6)}.wm-res small{display:block;color:#59616a;font-size:12px}
.wm-res .e{padding:12px 14px;color:#59616a;font-size:13px}
.wm-dot{width:13px;height:13px;border-radius:50%;flex:none;border:2px solid #fff;box-shadow:0 0 0 1px rgba(0,0,0,.25);display:inline-block}
.wm-chips{display:flex;gap:8px;flex-wrap:nowrap;overflow-x:auto;scrollbar-width:none;justify-content:flex-start;max-width:640px;width:100%;margin-inline:auto;padding:2px 2px 8px;margin-bottom:-8px;box-sizing:border-box}
.wm-chips::-webkit-scrollbar{display:none}
@media (min-width:700px){.wm-chips{justify-content:center}}
.wm-chip{flex:none;display:inline-flex;align-items:center;gap:7px;border-radius:999px;padding:8px 14px;font:600 14px inherit;font-family:inherit;color:#1f2328;cursor:pointer;white-space:nowrap}
.wm-chip.on{background:rgba(214,230,255,.86);color:#0b57d0;border-color:rgba(26,115,232,.4)}
.wm-chip b{font-weight:700;color:#0b57d0}
.wm-chip[disabled]{opacity:.6}
.wm-panel{position:absolute;z-index:510;right:max(12px,env(safe-area-inset-right,0px));top:calc(max(12px,env(safe-area-inset-top,0px)) + 116px);width:min(250px,64vw);max-height:calc(100% - 380px);overflow:auto;border-radius:18px;padding:6px 0;font-size:14.5px}
.wm-panel h3{margin:0;padding:6px 16px 4px;font-size:12px;color:#59616a;font-weight:600;display:flex;justify-content:space-between}
.wm-panel button{display:flex;align-items:center;gap:10px;width:100%;border:0;background:none;color:inherit;font:inherit;text-align:right;padding:8px 16px;cursor:pointer}
.wm-panel button:hover{background:rgba(255,255,255,.55)}.wm-panel button.on{background:rgba(26,115,232,.13);font-weight:700}
.wm-panel b{margin-inline-start:auto;color:#3c4650;font-variant-numeric:tabular-nums}
.wm-lay{position:absolute;z-index:525;left:max(12px,env(safe-area-inset-left,0px));top:calc(max(12px,env(safe-area-inset-top,0px)) + 60px);border-radius:18px;padding:10px;display:flex;gap:10px}
.wm-lay button{border:2px solid transparent;border-radius:14px;background:none;padding:4px;cursor:pointer;font:600 12.5px inherit;font-family:inherit;color:#1f2328;display:flex;flex-direction:column;gap:5px;align-items:center}
.wm-lay button.on{border-color:#1a73e8}
.wm-lay i{display:block;width:72px;height:52px;border-radius:10px}
.wm-leg{position:absolute;z-index:525;right:max(12px,env(safe-area-inset-right,0px));bottom:max(16px,env(safe-area-inset-bottom,0px));border-radius:14px;padding:8px 12px;display:flex;flex-direction:column;gap:6px;font:600 13px inherit;font-family:inherit}
@media(max-width:700px){.wm-leg{right:auto;left:max(12px,env(safe-area-inset-left,0px));bottom:calc(max(16px,env(safe-area-inset-bottom,0px)) + 78px)}}
.wm-leg[hidden]{display:none}.wm-leg span{display:flex;align-items:center;gap:8px}.wm-leg i{width:14px;height:14px;border-radius:4px;display:inline-block}
.wm-ctl{position:absolute;z-index:510;right:max(12px,env(safe-area-inset-right,0px));bottom:calc(26px + env(safe-area-inset-bottom,0px));display:flex;flex-direction:column;gap:10px}
.wm-ctl .grp{display:flex;flex-direction:column;border-radius:16px;overflow:hidden}
.wm-ctl button{width:48px;height:48px;border:0;background:none;color:#1f2328;display:grid;place-items:center;cursor:pointer}
.wm-ctl .grp button+button{border-top:1px solid rgba(0,0,0,.08)}
.wm-ctl button:hover{background:rgba(255,255,255,.55)}
.wm-note{position:absolute;z-index:505;left:max(12px,env(safe-area-inset-left,0px));bottom:calc(26px + env(safe-area-inset-bottom,0px));border-radius:999px;padding:9px 16px;font-size:13.5px;font-weight:700;max-width:calc(100% - 100px);display:flex;gap:7px;align-items:center}
.wm-sheet{position:absolute;z-index:530;left:50%;transform:translateX(-50%);bottom:calc(12px + env(safe-area-inset-bottom,0px));width:min(460px,calc(100% - 20px));max-height:min(50vh,560px);overflow:auto;border-radius:22px;padding:6px 18px 16px;box-sizing:border-box;background:rgba(255,255,255,.82)!important;animation:wmUp .22s ease-out}
@keyframes wmUp{from{transform:translate(-50%,28px);opacity:0}to{transform:translateX(-50%);opacity:1}}
.wm-sheet .grab{width:40px;height:4px;border-radius:4px;background:rgba(0,0,0,.2);margin:4px auto 8px}
.wm-sheet .hd{display:flex;align-items:center;gap:10px;margin-bottom:4px}.wm-sheet .hd b{font-size:17px}.wm-sheet .hd .x{margin-inline-start:auto;width:34px;height:34px}
.wm-sheet .tg{font-size:12px;font-weight:600;padding:3px 10px;border-radius:999px;background:rgba(0,0,0,.07)}
.wm-kv{display:grid;grid-template-columns:auto 1fr;gap:7px 14px;font-size:14px;padding:8px 0}
.wm-kv>span:nth-child(odd){color:#59616a}.wm-kv>span:nth-child(even){text-align:left;font-weight:500;overflow-wrap:anywhere}
.wm-sheet .acts{display:flex;gap:8px;flex-wrap:wrap;margin-top:6px}
.wm-sheet .acts a,.wm-sheet .acts button{flex:1;min-width:120px;text-align:center;border-radius:14px;padding:11px 12px;font:600 14px inherit;font-family:inherit;border:1px solid rgba(0,0,0,.1);background:#fff;color:#1f2328;text-decoration:none;cursor:pointer}
.wm-sheet .acts .p{background:#1a73e8;border-color:#1a73e8;color:#fff}
.wm-ml{display:flex;flex-direction:column}
.wm-mi{display:flex;align-items:center;gap:10px;border-top:1px solid rgba(0,0,0,.07);padding:9px 0;font-size:13.5px}.wm-mi>div{flex:1;min-width:0}.wm-mi small{display:block;color:#59616a;overflow-wrap:anywhere}
.wm-mi .btn{border-radius:10px}
.wm-pick{position:absolute;left:50%;transform:translateX(-50%);bottom:calc(90px + env(safe-area-inset-bottom,0px));z-index:600;background:rgba(255,255,255,.92);-webkit-backdrop-filter:blur(14px);backdrop-filter:blur(14px);color:#202124;border-radius:16px;box-shadow:0 4px 18px rgba(0,0,0,.25);padding:12px 14px;width:min(420px,calc(100% - 24px));display:flex;flex-direction:column;gap:8px;font-size:13px;box-sizing:border-box}
.wm-pick span{color:#5f6368}.wm-pick input{font:14px var(--mono,monospace);padding:8px 10px;border:1px solid #c7ccd1;border-radius:10px;background:#fff;color:#202124}
.wm-pick small{color:#c5221f}
.wm-home{flex:none;display:inline-flex;align-items:center;gap:6px;border:0;background:transparent;color:#1a73e8;font:700 14.5px inherit;font-family:inherit;padding:0 10px;height:40px;border-radius:999px;cursor:pointer;white-space:nowrap}
.wm-home:hover{background:rgba(26,115,232,.08)}
.wm-sep{flex:none;width:1px;height:24px;background:#dadce0}
.wm-pinw{cursor:pointer}.wm-isl{position:absolute;top:100%;left:50%;transform:translateX(-50%);font:700 11px system-ui,sans-serif;color:#1f2937;background:rgba(255,255,255,.88);padding:0 5px;border-radius:6px;white-space:nowrap;pointer-events:none;margin-top:1px}
.wm-age{position:absolute;top:-7px;left:22px;min-width:20px;height:19px;padding:0 6px;box-sizing:border-box;border-radius:10px;border:2px solid #fff;color:#fff;font:700 11px/15px system-ui,sans-serif;text-align:center;box-shadow:0 1px 3px rgba(0,0,0,.3);pointer-events:none;direction:ltr}
.wm-age.o{background:#f29900}.wm-age.r{background:#d93025}.wm-age.g{background:#1e8e3e}
.wm-halo{position:absolute;left:50%;top:15px;width:44px;height:44px;margin:-22px 0 0 -22px;border-radius:50%;background:rgba(217,48,37,.16);box-shadow:0 0 0 2.5px rgba(217,48,37,.6) inset;pointer-events:none}
.wm-chip.late.on{background:#d93025;color:#fff;border-color:#d93025}.wm-chip.late.on b{color:#fff}.wm-chip.late b{color:#c5221f}
.wm-oh{display:flex;flex-wrap:wrap;gap:6px;margin:4px 0 6px;font-size:12px;font-weight:700}.wm-oh span{border-radius:999px;padding:3px 10px}
.wm-ag{flex:none;min-width:58px;text-align:center;border-radius:8px;padding:3px 0;font-weight:700;color:#fff;font-size:12.5px}
.wm-oi{all:unset;box-sizing:border-box;width:100%;display:flex;align-items:center;gap:10px;border-top:1px solid rgba(0,0,0,.07);padding:9px 2px;font-size:13.5px;cursor:pointer}.wm-oi>div{flex:1;min-width:0}.wm-oi small{display:block;color:#59616a;overflow-wrap:anywhere}
.wm-oth{font:inherit;font-size:12.5px;border:1px solid #c7ccd1;border-radius:8px;padding:3px 6px;background:#fff;color:#202124}
.wm-pin{display:block;width:28px;height:37px;filter:drop-shadow(0 3px 3px rgba(0,0,0,.4));transition:transform .15s;transform-origin:50% 100%}.wm-pin.on{transform:scale(1.3)}
.wm-me{width:14px;height:14px;border-radius:50%;background:#1a73e8;border:3px solid #fff;box-shadow:0 0 0 6px rgba(26,115,232,.25)}
.wm-wrap .maplibregl-ctrl-attrib{font-size:9px;background:rgba(255,255,255,.6)}
.wm-wrap .maplibregl-ctrl-bottom-left,.wm-wrap .maplibregl-ctrl-bottom-right{z-index:500}
.wm-err{position:absolute;inset:auto 12px 50% 12px;z-index:520;text-align:center;font-weight:600;color:#59616a}
@media (max-width:899px){.wm-kv{font-size:13.5px;gap:5px 12px}.wm-sheet .acts a,.wm-sheet .acts button{padding:10px}}
@media (min-width:900px){.wm-panel{top:calc(max(12px,env(safe-area-inset-top,0px)) + 4px);width:260px;max-height:calc(100% - 130px)}.wm-top{right:290px;left:90px}.wm-sheet{left:auto;right:max(12px,env(safe-area-inset-right,0px));transform:none;width:400px;max-height:70vh;animation:none}.wm-ctl{right:auto;left:max(12px,env(safe-area-inset-left,0px));bottom:calc(80px + env(safe-area-inset-bottom,0px))}}
"""

JS = r"""var WMI={back:'<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.3" stroke-linecap="round"><path d="M9 5l7 7-7 7"/></svg>',
 search:'<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><circle cx="11" cy="11" r="7"/><path d="M20 20l-4-4"/></svg>',
 layers:'<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"><path d="M12 3l9 5-9 5-9-5 9-5z"/><path d="M3 13l9 5 9-5"/></svg>',
 plus:'<svg width="21" height="21" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round"><path d="M12 5v14M5 12h14"/></svg>',
 minus:'<svg width="21" height="21" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round"><path d="M5 12h14"/></svg>',
 loc:'<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="4"/><circle cx="12" cy="12" r="8"/><path d="M12 2v3M12 19v3M2 12h3M19 12h3" stroke-linecap="round"/></svg>',
 fit:'<svg width="21" height="21" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5"/></svg>',
 users:'<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><circle cx="9" cy="8" r="3.5"/><path d="M2.5 20c.6-3.6 3.3-5.5 6.5-5.5s5.9 1.9 6.5 5.5"/><path d="M16 4.6a3.5 3.5 0 010 6.8M18.5 14.8c1.7.8 2.7 2.6 3 5.2"/></svg>',
 bag:'<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linejoin="round"><rect x="3" y="7" width="18" height="13" rx="2"/><path d="M9 7V5h6v2"/></svg>',
 dist:'<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><circle cx="5" cy="18" r="2.5"/><circle cx="19" cy="6" r="2.5"/><path d="M7 16.5L17 7.5" stroke-dasharray="3 2.5"/></svg>',
 sync:'<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><path d="M4 4v6h6M20 20v-6h-6"/><path d="M5 15a8 8 0 0013.5 2M19 9A8 8 0 005.5 7"/></svg>',
 nopin:'<svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><path d="M12 21s-6-6.2-6-11a6 6 0 0112 0c0 4.8-6 11-6 11z"/><path d="M4 4l16 16"/></svg>',
 x:'<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"><path d="M6 6l12 12M18 6L6 18"/></svg>',
 chev:'<svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round"><path d="M6 9l6 6 6-6"/></svg>'};
var WMTYP={'':'جميع الأعمال',lv:'الجهد المنخفض',hv:'الجهد المتوسط'};
function wmLib(){if(window.maplibregl)return Promise.resolve();if(WM.lf)return WM.lf;
 WM.lf=new Promise(function(ok,no){if(!document.querySelector('link[data-ml]')){var c=document.createElement('link');c.rel='stylesheet';c.href='__ML__maplibre-gl.css';c.setAttribute('data-ml','');document.head.appendChild(c)}
  var s=document.createElement('script');s.src='__ML__maplibre-gl.js';s.onload=function(){try{maplibregl.setRTLTextPlugin('__RTL__',true)}catch(e){}ok()};s.onerror=function(){WM.lf=null;no(new Error('maplibre'))};document.head.appendChild(s)});return WM.lf}
function wmStyle(m){var sp=function(id,k,v){if(m.getLayer(id))try{m.setPaintProperty(id,k,v)}catch(e){}},sl=function(id,k,v){if(m.getLayer(id))try{m.setLayoutProperty(id,k,v)}catch(e){}};
 sp('background','background-color','#f6f6f5');sp('park','fill-color','#d9f1df');sp('water','fill-color','#aedcf2');sp('landuse_residential','fill-color','#f1f1ef');sp('building','fill-color','#ebebe8');
 sp('highway_minor','line-color','#e2e6ef');sp('highway_minor','line-width',['interpolate',['exponential',1.5],['zoom'],12,.4,14,1.2,17,5]);
 sp('highway_major_casing','line-color','#c9cfe2');sp('highway_major_casing','line-width',['interpolate',['exponential',1.4],['zoom'],10,.6,13,1.6,16,6]);
 sp('highway_major_inner','line-color','#d3d9ea');sp('highway_major_inner','line-width',['interpolate',['exponential',1.4],['zoom'],10,.4,13,1,16,4.5]);sp('highway_major_subtle','line-color','#d3d9ea');
 sp('highway_motorway_inner','line-color','#a3afd2');sp('highway_motorway_subtle','line-color','#a3afd2');sp('highway_motorway_casing','line-color','#8b98c2');
 sp('highway_motorway_inner','line-width',['interpolate',['exponential',1.4],['zoom'],8,1.2,12,3,16,9]);sp('highway_motorway_casing','line-width',['interpolate',['exponential',1.4],['zoom'],8,1.8,12,4.2,16,11]);
 m.getStyle().layers.forEach(function(l){if(l.type==='symbol'){try{if(m.getLayoutProperty(l.id,'text-field'))m.setLayoutProperty(l.id,'text-field',['coalesce',['get','name:ar'],['get','name']])}catch(e){}}});
 ['label_other','label_village','label_town','label_city'].forEach(function(id){sp(id,'text-color','#2f3542');sp(id,'text-halo-color','rgba(255,255,255,.92)');sp(id,'text-halo-width',1.6);sl(id,'text-size',['interpolate',['linear'],['zoom'],11,13,13,16,16,19])});
 ['highway-name-minor','highway-name-major','highway-name-path'].forEach(function(id){sp(id,'text-color','#6b7384')});
 var first=(m.getStyle().layers.filter(function(l){return l.type==='symbol'})[0]||{}).id;
 m.addSource('wm_sat',{type:'raster',tiles:['__SAT__'],tileSize:256,maxzoom:19,attribution:'صور: Esri'});
 m.addLayer({id:'wm_sat',type:'raster',source:'wm_sat',layout:{visibility:WM.base==='sat'?'visible':'none'}},m.getLayer('waterway')?'waterway':first);
 var E={type:'FeatureCollection',features:[]};m.addSource('wm_ln',{type:'geojson',data:E});m.addSource('wm_lnm',{type:'geojson',data:E});
 m.addLayer({id:'wm_ln_c',type:'line',source:'wm_ln',layout:{'line-cap':'round'},paint:{'line-color':'#fff','line-width':6,'line-opacity':.9}});
 m.addLayer({id:'wm_ln',type:'line',source:'wm_ln',layout:{'line-cap':'round'},paint:{'line-color':['get','c'],'line-width':3.2,'line-dasharray':[2,1.4]}});
 m.addLayer({id:'wm_ln_t',type:'symbol',source:'wm_lnm',layout:{'text-field':['get','t'],'text-size':14,'text-font':['Noto Sans Bold'],'text-allow-overlap':true,'text-rotation-alignment':'viewport'},paint:{'text-color':['get','c'],'text-halo-color':'#fff','text-halo-width':3}})
 wmCabLayers(m); /* v44 smart MV cable (user, 15-12-2026) */
 // official district names + boundaries (same as Google Maps / national address) instead of OSM neighbourhood labels
 fetch('riyadh-districts.json').then(function(r){if(!r.ok)throw 0;return r.json()}).then(function(j){if(WM.map!==m)return;var P=[],T=[];
  (j.d||[]).forEach(function(d){d.r.forEach(function(r){P.push({type:'Feature',properties:{},geometry:{type:'LineString',coordinates:r.map(function(q){return [q[1],q[0]]}).concat([[r[0][1],r[0][0]]])}})});T.push({type:'Feature',properties:{n:d.n},geometry:{type:'Point',coordinates:[d.c[1],d.c[0]]}})});
  m.addSource('wm_db',{type:'geojson',data:{type:'FeatureCollection',features:P}});m.addSource('wm_dn',{type:'geojson',data:{type:'FeatureCollection',features:T}});
  m.addLayer({id:'wm_db',type:'line',source:'wm_db',minzoom:11,paint:{'line-color':'#8c96b4','line-width':1,'line-opacity':.5,'line-dasharray':[3,2]}},'wm_ln_c');
  m.addLayer({id:'wm_dn',type:'symbol',source:'wm_dn',minzoom:10.5,layout:{'text-field':['get','n'],'text-font':['Noto Sans Bold'],'text-size':['interpolate',['linear'],['zoom'],11,12,13,15,16,18],'text-padding':4},paint:{'text-color':'#2f3542','text-halo-color':'rgba(255,255,255,.95)','text-halo-width':1.8}},'wm_ln_c');
  var CC={'الصخرة المشرفة':'#2e9e5b','سعود كونسلت':'#2f6fd6'},F=[];
  (j.d||[]).forEach(function(d){var e=(M.zidx||{})[zkey(d.n)],z=e&&e.length?e[0].zone:null,c=z&&CC[z.consultant];if(!c)return;d.r.forEach(function(r){F.push({type:'Feature',properties:{c:c},geometry:{type:'Polygon',coordinates:[r.map(function(q){return [q[1],q[0]]}).concat([[r[0][1],r[0][0]]])]}})})});
  var vis=WM.base==='cons'?'visible':'none';
  m.addSource('wm_cf',{type:'geojson',data:{type:'FeatureCollection',features:F}});
  m.addLayer({id:'wm_cf',type:'fill',source:'wm_cf',layout:{visibility:vis},paint:{'fill-color':['get','c'],'fill-opacity':.36}},'wm_ln_c');
  m.addLayer({id:'wm_cfo',type:'line',source:'wm_cf',layout:{visibility:vis},paint:{'line-color':['get','c'],'line-width':1.6,'line-opacity':.9}},'wm_ln_c');
  ['label_other','label_village','label_town'].forEach(function(id){sl(id,'visibility','none')})}).catch(function(){})}
function renderMap(){if(WM.map){try{WM.map.remove()}catch(e){}WM.map=null}
 if(WM.panel===undefined)WM.panel=window.innerWidth>=900;if(WM.typ===undefined)WM.typ='';if(!WM.base)WM.base='str';if(WM.ln===undefined)WM.ln=false;
 $('#main').innerHTML='<div class="wm-wrap" id="wm_wrap"><div id="wm_map" aria-label="خريطة الأعمال"></div>'+
  '<div class="wm-top"><div class="wm-bar g"><button class="wm-home" data-act="wmback" title="رجوع للوحة التحكم" aria-label="رجوع للوحة التحكم"><svg width="19" height="19" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12h14"/><path d="m13 6 6 6-6 6"/></svg><span>لوحة التحكم</span></button><i class="wm-sep"></i>'+WMI.search+'<input id="wm_q" type="search" placeholder="البحث برقم محطة أو مهمة أو اسم مقاول أو حي…" autocomplete="off" aria-label="بحث في الخريطة"><button class="wm-ib" data-act="wmlay" title="نوع الخريطة" aria-label="نوع الخريطة">'+WMI.layers+'</button></div>'+
  '<div class="wm-res g" id="wm_res" hidden></div>'+
  '<div class="wm-chips"><button class="wm-chip g" id="wm_cb" data-act="wmpanel">'+WMI.users+'<span id="wm_cl">المقاولين</span>'+WMI.chev+'</button><button class="wm-chip g" id="wm_tb" data-act="wmtype">'+WMI.bag+'<span id="wm_tl"></span>'+WMI.chev+'</button>'+
  '<button class="wm-chip g" id="wm_lb" data-act="wmln">'+WMI.dist+'المسافات <span id="wm_ls"></span></button><button class="wm-chip g late" id="wm_ob" data-act="wmold">⚠ متأخرة <b id="wm_oc">0</b></button><button class="wm-chip g" id="wm_mb" data-act="wmmiss">'+WMI.nopin+'بلا موقع <b id="wm_mc">0</b></button>'+
  '<button class="wm-chip g" data-act="qsync">'+WMI.sync+'تحديث</button></div></div>'+
  '<div class="wm-panel g" id="wm_box"'+(WM.panel?'':' hidden')+'></div>'+
  '<div class="wm-lay g" id="wm_lay" hidden><button data-act="wmbase:str" class="'+(WM.base==='str'?'on':'')+'"><i style="background:linear-gradient(135deg,#f4f4f2,#fff 44%,#a3afd2 46%,#fff 49%,#e6e9f0)"></i>شوارع</button><button data-act="wmbase:sat" class="'+(WM.base==='sat'?'on':'')+'"><i style="background:linear-gradient(135deg,#8a7a5c,#c9b48a 40%,#6f6a55)"></i>قمر صناعي</button><button data-act="wmbase:cons" class="'+(WM.base==='cons'?'on':'')+'"><i style="background:linear-gradient(90deg,#2e9e5b 50%,#2f6fd6 50%)"></i>مواقع الاستشاريين</button></div><div class="wm-leg g" id="wm_leg"'+(WM.base==='cons'?'':' hidden')+'><span><i style="background:#2f6fd6"></i>سعود كونسلت</span><span><i style="background:#2e9e5b"></i>الصخرة المشرفة</span></div>'+
  '<div class="wm-ctl"><div class="grp g"><button data-act="wmfit" title="عرض كل المواقع" aria-label="عرض كل المواقع">'+WMI.fit+'</button><button data-act="wmme" title="موقعي" aria-label="تحديد موقعي">'+WMI.loc+'</button></div><div class="grp g"><button data-act="wmzin" title="تكبير" aria-label="تكبير">'+WMI.plus+'</button><button data-act="wmzout" title="تصغير" aria-label="تصغير">'+WMI.minus+'</button></div></div>'+
  '<div class="wm-note g" id="wm_note"></div><div class="wm-sheet g" id="wm_sheet" hidden></div>'+
  '<div class="wm-pick" id="wm_pick" hidden></div></div>';
 WM.map=null;WM.ready=false;WM.sig='';WM.fitted=false;WM.full=true;WM.pick=null;WM.sheet=null;WM.selId='';WM.me=null;WM.tmp=null;WM.mk={};
 if(REFst!=='ok')loadRef();
 var q=$('#wm_q');q.addEventListener('input',wmSearch);q.addEventListener('focus',wmSearch);
 q.addEventListener('keydown',function(e){if(e.key==='Escape'){q.value='';wmSearch();q.blur()}else if(e.key==='Enter'){var b=$('#wm_res button');if(b)b.click()}});
 var el=$('#wm_map');
 wmLib().then(function(){if(view!=='map'||!el.isConnected||WM.map)return;
  var m=new maplibregl.Map({container:el,style:'__STYLE__',center:[46.64,24.58],zoom:11.5,minZoom:8,maxZoom:19,attributionControl:{compact:true},dragRotate:false,pitchWithRotate:false,touchPitch:false});WM.map=m;
  try{m.touchZoomRotate.disableRotation()}catch(e){}
  m.on('load',function(){if(WM.map!==m)return;wmStyle(m);WM.ready=true;WM.sig='';updateMap()});
  m.on('error',function(e){if(!WM.ready&&e&&e.error&&/style|fetch|Failed/i.test(String(e.error.message||''))){var n=$('#wm_note');if(n)n.textContent='تعذّر تحميل الخريطة، تأكد من الاتصال'}});
  m.on('click',function(e){var oe=e.originalEvent;if(oe&&oe.target&&oe.target.closest&&oe.target.closest('.wm-pinw'))return;if(!WM.pick){wmCloseUi();return}var p=[+e.lngLat.lat.toFixed(6),+e.lngLat.lng.toFixed(6)];wmSetTmp(p);var i=$('#wm_in');if(i)i.value=p[0]+', '+p[1]});
 }).catch(function(){var n=$('#wm_note');if(n)n.textContent='تعذّر تحميل مكتبة الخريطة، تأكد من الاتصال ثم افتح القسم مرة أخرى'});
 updateMap();
}
function wmData(){var K=kmlData();return K}
function wmCloseUi(){var r=$('#wm_res'),l=$('#wm_lay');if(r)r.hidden=true;if(l)l.hidden=true;if(WM.sheet)wmSheet(null);if(window.innerWidth<900&&WM.panel){WM.panel=false;var b=$('#wm_box');if(b)b.hidden=true;wmChips()}}
function wmChips(){var K=WM.K;if(!K)return;var cl=$('#wm_cl'),cb=$('#wm_cb'),tl=$('#wm_tl'),tb=$('#wm_tb'),mc=$('#wm_mc'),mb=$('#wm_mb'),lb=$('#wm_lb'),ls=$('#wm_ls');
 if(cl)cl.textContent=WM.sel||'المقاولين';if(cb)cb.classList.toggle('on',!!WM.sel||WM.panel);
 if(tl)tl.textContent=WMTYP[WM.typ];if(tb)tb.classList.toggle('on',!!WM.typ);
 if(lb)lb.classList.toggle('on',WM.ln);var ob=$('#wm_ob'),oc=$('#wm_oc');if(ob){ob.classList.toggle('on',!!WM.old);if(oc)oc.textContent=K.list.filter(function(o){return o.p&&(!WM.sel||o.con===WM.sel)&&(!WM.typ||o.t===WM.typ)&&wmAge(o)>wmT()}).length}if(ls)ls.textContent=WM.ln?'تشغيل':'إيقاف';
 var miss=K.list.filter(function(o){return !o.p&&(!WM.sel||o.con===WM.sel)&&(!WM.typ||o.t===WM.typ)}).length;if(mc)mc.textContent=miss;if(mb){mb.classList.toggle('on',WM.sheet==='miss');mb.hidden=!miss&&WM.sheet!=='miss'}}
function wmVis(){var K=WM.K;return K?K.list.filter(function(o){return o.p&&(!WM.typ||o.t===WM.typ)&&(!WM.sel||o.con===WM.sel)&&(!WM.old||wmAge(o)>wmT())}):[]}
/* overdue faults: days since the report date; warning after WM threshold (default 3 days), red after 7 */
function wmT(){if(WM.T==null){var v=3;try{v=+localStorage.getItem('pgi_old_t')||3}catch(e){}WM.T=v}return WM.T}
function wmAge(o){var d=String((o.f&&o.f.date)||'').trim(),m=d.match(/^(\d{4})-(\d{1,2})-(\d{1,2})/),t;
 if(m)t=new Date(+m[1],+m[2]-1,+m[3]);else{m=d.match(/^(\d{1,2})[\/\-.](\d{1,2})[\/\-.](\d{4})/);if(m)t=new Date(+m[3],+m[2]-1,+m[1])}
 if(!t||isNaN(t))return -1;var n=new Date();n.setHours(0,0,0,0);return Math.max(0,Math.round((n-t)/864e5))}
function wmLev(a){return a<0?'':a>7?'r':a>wmT()?'o':'g'}
function wmTip(o){var a=wmAge(o),c=o&&o.f&&o.f.contractor?String(o.f.contractor).replace(/[&<>"]/g,''):'';return a+' يوم من البلاغ'+(c?' · '+c:' · بدون مقاول')}
function wmHalo(o){return ''}
/* pin with the overdue day-count inside it (user, 01-12-2026): smaller pin, number in place of the white dot */
function wmPinN(c,o,sel){var a=wmAge(o),l=wmLev(a);if(!l)return wmPin(c,o.t,sel);var tc={r:'#c5221f',o:'#d56e00',g:'#137333'}[l],n=String(a),fs=n.length>2?8:10.5;
 return '<svg class="wm-pin'+(sel?' on':'')+'" viewBox="0 0 30 40"><title>'+wmTip(o)+'</title><path d="M15 1C7.3 1 1.5 6.9 1.5 14.4c0 9.6 11.5 21.4 12.6 23.1.4.6 1.4.6 1.8 0C17 35.8 28.5 24 28.5 14.4 28.5 6.9 22.7 1 15 1z" fill="'+c+'" stroke="rgba(0,0,0,.35)"/>'+(o.t==='hv'?'<rect x="6.6" y="6" width="16.8" height="16.8" rx="3" fill="#fff"/>':'<circle cx="15" cy="14.4" r="9" fill="#fff"/>')+'<text x="15" y="14.6" text-anchor="middle" dominant-baseline="central" font-family="system-ui,sans-serif" font-weight="800" font-size="'+fs+'" fill="'+tc+'">'+n+'</text></svg>'}
function wmBadge(o){var a=wmAge(o),l=wmLev(a);if(!l)return '';return '<span class="wm-age '+l+'" title="'+wmTip(o)+'">'+a+'</span>'}
function wmOldSheet(){var K=WM.K;if(!K)return;var T=wmT(),L=K.list.filter(function(o){return o.p&&(!WM.sel||o.con===WM.sel)&&(!WM.typ||o.t===WM.typ)&&wmAge(o)>T}).sort(function(a,b){return wmAge(b)-wmAge(a)});
 var all=K.list.filter(function(o){return o.p&&(!WM.sel||o.con===WM.sel)&&(!WM.typ||o.t===WM.typ)}),nr=all.filter(function(o){return wmAge(o)>7}).length,no=all.filter(function(o){var a=wmAge(o);return a>T&&a<=7}).length,ng=all.filter(function(o){var a=wmAge(o);return a>=0&&a<=T}).length;
 var C={r:'#d93025',o:'#f29900'};
 wmSheet('<div class="grab"></div><div class="hd"><b>الأعطال المتأخرة ('+L.length+')</b><button class="wm-ib x" data-act="wmclose" aria-label="إغلاق">'+WMI.x+'</button></div>'+
  '<div style="display:flex;align-items:center;gap:8px;font-size:12.5px;color:#59616a">تنبيه بعد <select class="wm-oth" id="wm_oth">'+[2,3,5,7].map(function(v){return '<option value="'+v+'"'+(v===T?' selected':'')+'>'+v+' أيام</option>'}).join('')+'</select> من تاريخ البلاغ</div>'+
  '<div class="wm-oh"><span style="background:#fce8e6;color:#c5221f">● أكثر من 7 أيام: '+nr+'</span>'+(T<7?'<span style="background:#fef7e0;color:#b06000">● '+(T+1)+'–7 أيام: '+no+'</span>':'')+'<span style="background:#e6f4ea;color:#137333">● جديد: '+ng+'</span></div>'+
  (L.length?'<div class="wm-ml">'+L.map(function(o){var f=o.f,hv=o.t==='hv',a=wmAge(o);return '<button class="wm-oi" data-act="wmoldgo:'+esc(f._id)+'"><span class="wm-ag" style="background:'+C[wmLev(a)]+'">'+a+' يوم</span><div><b>'+esc(o.con)+'</b> · '+(hv?'متوسط':'منخفض')+'<small>'+(hv?'الرئيسية ':'المحطة ')+esc((hv?f.feederNo:f.stationNo)||'لا يوجد')+' · رقم الشغل '+esc(f.taskNo||f.faultNo||'')+' · '+esc(f.date||'')+'</small></div></button>'}).join('')+'</div>':'<div style="padding:8px 0;color:#59616a">ما فيه أعطال متأخرة.</div>'),'old');
 var th=$('#wm_oth');if(th)th.onchange=function(){WM.T=+th.value;try{localStorage.setItem('pgi_old_t',String(WM.T))}catch(e){}WM.sig='';updateMap();wmOldSheet()}}
function wmPinEl(o,on){var K=WM.K,el=document.createElement('div');el.className='wm-pinw';el.title=String(o.f.taskNo||o.f.faultNo||'');el.innerHTML=wmHalo(o)+wmPinN(K.col[o.con],o,on);el.addEventListener('click',function(e){e.stopPropagation();wmShow(o)});return el}
/* «المتوسط فقط»: feeder keeps its pin, every isolation point (station) gets its own dark pin with a bolt, «محطة اوف» gets the same pin with a red dot (user, 07-12-2026) */
function wmPinIso(no,off,on){return '<svg class="wm-pin'+(on?' on':'')+'" viewBox="0 0 30 40"><title>'+(off?'محطة اوف ':'نقطة عزل ')+esc(no)+'</title><path d="M15 39 L10 31 H5 Q1.5 31 1.5 27.5 V5.5 Q1.5 2 5 2 H25 Q28.5 2 28.5 5.5 V27.5 Q28.5 31 25 31 H20Z" fill="#1f2937" stroke="#fff" stroke-width="1.6"/><path d="M16.5 6 L9 18 H14.5 L12.5 27 L21 14.5 H15.5Z" fill="#facc15"/>'+(off?'<circle cx="25" cy="6" r="5" fill="#dc2626" stroke="#fff" stroke-width="1.5"/>':'')+'</svg><span class="wm-isl">'+esc(no)+'</span>'}
function wmIsoEl(o,no,off){var el=document.createElement('div');el.className='wm-pinw';el.title=String(no);el.innerHTML=wmPinIso(no,off,false);el.addEventListener('click',function(e){e.stopPropagation();wmShow(o)});return el}
function wmFeederPos(o){if(o.src==='job')return o.p;var fl=(M.fdNo&&M.fdNo[String(o.f.feederNo||'').trim()])||[];return fl.length===1&&+fl[0].lat&&+fl[0].lng?[+fl[0].lat,+fl[0].lng]:null}
function wmSetOn(id,on){var k=WM.mk&&WM.mk[id];if(!k)return;k.el.innerHTML=wmHalo(k.o)+wmPinN(WM.K.col[k.o.con],k.o,on);k.el.style.zIndex=on?'5':''}
function updateMap(){if(view!=='map')return;var note=$('#wm_note');
 if(REFst!=='ok'){if(note)note.textContent='جارٍ تحميل دليل مواقع المحطات…';return}
 var K=wmData();WM.K=K;
 var sig=JSON.stringify(K.list.map(function(o){return [o.f._id,o.p,o.con,o.f.actions,o.f.status,o.src]}))+WM.sel+'|'+WM.typ+'|'+WM.ln+'|'+(WM.old?1:0)+'|'+wmT()+'|'+new Date().toDateString()+'|'+(WM.ready?1:0);
 var inT=function(o){return !WM.typ||o.t===WM.typ};
 var withP=K.list.filter(function(o){return o.p}),vis=wmVis();
 if(note)note.innerHTML=(WM.sel?'<i class="wm-dot" style="background:'+K.col[WM.sel]+'"></i>'+esc(WM.sel)+' · ':'')+vis.length+' موقع على الخريطة';
 if(sig===WM.sig){wmChips();return}WM.sig=sig;
 if(WM.sel&&K.cons.indexOf(WM.sel)<0)WM.sel='';
 var tp=withP.filter(inT);
 var box=$('#wm_box');if(box){box.innerHTML='<h3><span>المقاولون</span><span>المواقع</span></h3>'+[['','الكل','#1a73e8',tp.length]].concat(K.cons.map(function(c){return [c,c,K.col[c],tp.filter(function(o){return o.con===c}).length]})).filter(function(it){return it[0]===''||it[3]}).map(function(it){
  return '<button data-act="wmsel:'+esc(it[0])+'" class="'+(WM.sel===it[0]?'on':'')+'"><i class="wm-dot" style="background:'+it[2]+'"></i><span>'+esc(it[1])+'</span><b>'+it[3]+'</b></button>'}).join('')}
 wmChips();if(WM.sheet==='miss')wmMissSheet();if(WM.sheet==='old')wmOldSheet();
 if(!WM.map||!WM.ready)return;
 Object.keys(WM.mk||{}).forEach(function(k){WM.mk[k].mk.remove()});WM.mk={};(WM.mk2||[]).forEach(function(x){x.remove()});WM.mk2=[];
 var addIso=function(o,no,pos,off){var e=wmIsoEl(o,no,off);WM.mk2.push(new maplibregl.Marker({element:e,anchor:'bottom'}).setLngLat([pos[1],pos[0]]).addTo(WM.map))};
 var stk={}; /* pins on the same spot (two faults on one feeder) are fanned out so none hides another (user, 08-12-2026) */
 vis.forEach(function(o){var on=WM.selId===o.f._id,pos=o.p;
  if(WM.typ==='hv'&&o.t==='hv'){
   if(o.off){addIso(o,o.from||o.f.feederNo,o.p,true);return}
   var nums=String(o.f.isoPoints||'').split(/[^0-9]+/).filter(Boolean),iso=[];nums.forEach(function(n){var g=geoNo(n);if(g){iso.push([n,g]);addIso(o,n,g,false)}});
   pos=wmFeederPos(o);var fdp=!!pos;if(!pos){if(iso.length)return;pos=o.p}}
  var el=wmPinEl(o,on);if(on)el.style.zIndex='5';
  if(WM.typ==='hv'&&o.t==='hv'&&fdp)el.insertAdjacentHTML('beforeend','<span class="wm-isl">فيدر '+esc(o.f.feederNo)+'</span>'); /* feeder pin labelled so it is told apart from the isolation points (user, 08-12-2026) */
  var sk=(+pos[0]).toFixed(5)+','+(+pos[1]).toFixed(5),si=stk[sk]=(stk[sk]||0)+1,dx=si===1?0:(si%2?-1:1)*Math.floor(si/2)*30;
  WM.mk[o.f._id]={mk:new maplibregl.Marker({element:el,anchor:'bottom',offset:[dx,0]}).setLngLat([pos[1],pos[0]]).addTo(WM.map),el:el,o:o}});
 wmLines(vis);
 if(!WM.fitted||WM.lastSel!==WM.sel+'|'+WM.typ+'|'+(WM.old?1:0)){wmFit(vis);WM.lastSel=WM.sel+'|'+WM.typ+'|'+(WM.old?1:0)}
}
function wmKm(a,b){var r=Math.PI/180,dLa=(b[0]-a[0])*r,dLo=(b[1]-a[1])*r,x=Math.pow(Math.sin(dLa/2),2)+Math.cos(a[0]*r)*Math.cos(b[0]*r)*Math.pow(Math.sin(dLo/2),2);return 12742*Math.asin(Math.sqrt(x))}
function wmLines(vis){var m=WM.map;if(!m||!WM.ready||!m.getSource('wm_ln'))return;var L=[],P=[],K=WM.K;
 var pp=function(o){return (WM.typ==='hv'&&o.t==='hv'&&!o.off&&wmFeederPos(o))||o.p}; /* in «المتوسط» the contractor lines join the feeder pins as shown (user, 07-12-2026) */
 if(WM.ln){var by={};vis.forEach(function(o){(by[o.con]=by[o.con]||[]).push(o)});
  Object.keys(by).forEach(function(c){var A=by[c].slice();if(A.length<2||c==='غير محدد')return; /* faults with no contractor are not a contractor: never chained to each other (user, 08-12-2026) */A.sort(function(a,b){return pp(a)[1]-pp(b)[1]});var path=[A.shift()];
   while(A.length){var last=path[path.length-1],bi=0,bd=1e9;A.forEach(function(o,i){var d=wmKm(pp(last),pp(o));if(d<bd){bd=d;bi=i}});path.push(A.splice(bi,1)[0])}
   for(var i=0;i+1<path.length;i++){var a=pp(path[i]),b=pp(path[i+1]),d=wmKm(a,b),pr={c:K.col[c],t:d<1?Math.round(d*1000)+' م':d.toFixed(1)+' كم'};
    L.push({type:'Feature',properties:pr,geometry:{type:'LineString',coordinates:[[a[1],a[0]],[b[1],b[0]]]}});P.push({type:'Feature',properties:pr,geometry:{type:'Point',coordinates:[(a[1]+b[1])/2,(a[0]+b[0])/2]}})}})}
 /* «المتوسط» + «المسافات»: from each feeder to each of ITS OWN isolation points only (user, 07-12-2026) */
 /* v44 (user, 15-12-2026): feeder -> isolation point = street route (OSRM, cached) drawn as a smart cable with flow pulses feeder -> station */
 var CB=[];if(WM.ln&&WM.typ==='hv')vis.forEach(function(o){if(o.t!=='hv'||o.off)return;var fp=wmFeederPos(o);if(!fp)return;
  String(o.f.isoPoints||'').split(/[^0-9]+/).filter(Boolean).forEach(function(n){var g=geoNo(n);if(g)CB.push({f:o.f,a:fp,b:g,n:n})})});
 wmCabDraw(CB);
 vis.forEach(function(o){if(o.t!=='hv')return;var sg=isoSeg(o.f);if(!sg)return;var pr={c:K.col[o.con]||'#d93025',t:'≈ '+isoTxt(sg.m)};
  L.push({type:'Feature',properties:pr,geometry:{type:'LineString',coordinates:[[sg.a[1],sg.a[0]],[sg.b[1],sg.b[0]]]}});P.push({type:'Feature',properties:pr,geometry:{type:'Point',coordinates:[(sg.a[1]+sg.b[1])/2,(sg.a[0]+sg.b[0])/2]}})}); /* distance between the two isolation points (user, 07-12-2026) */
 m.getSource('wm_ln').setData({type:'FeatureCollection',features:L});m.getSource('wm_lnm').setData({type:'FeatureCollection',features:P})}
var WMR={mem:null,pend:{},fail:{},q:[],busy:false},WMC={mk:[],raf:0,step:-1,t:0,on:false};
function wmRK(a,b){return a[0].toFixed(5)+','+a[1].toFixed(5)+';'+b[0].toFixed(5)+','+b[1].toFixed(5)}
function wmRStore(){if(WMR.mem)return WMR.mem;WMR.mem={};try{WMR.mem=JSON.parse(localStorage.getItem('pgi_mv_routes_v1')||'{}')||{}}catch(e){}return WMR.mem}
function wmRouteGet(a,b){var r=wmRStore()[wmRK(a,b)];return r&&r.c&&r.c.length>1?r:null}
function wmRSave(k,v){var m=wmRStore();m[k]=v;var ks=Object.keys(m);if(ks.length>400)ks.sort(function(x,y){return (m[x].t||0)-(m[y].t||0)}).slice(0,ks.length-400).forEach(function(x){delete m[x]});
 try{localStorage.setItem('pgi_mv_routes_v1',JSON.stringify(m))}catch(e){}}
function wmRQueue(a,b){var k=wmRK(a,b);if(WMR.pend[k]||WMR.fail[k]||wmRouteGet(a,b))return;WMR.pend[k]=1;WMR.q.push([k,a,b]);wmRNext()}
function wmRNext(){if(WMR.busy||!WMR.q.length)return;WMR.busy=true;var it=WMR.q.shift(),k=it[0],a=it[1],b=it[2];
 var ctl=window.AbortController?new AbortController():null,to=setTimeout(function(){if(ctl)ctl.abort()},9000);
 fetch('https://router.project-osrm.org/route/v1/driving/'+a[1]+','+a[0]+';'+b[1]+','+b[0]+'?overview=full&geometries=geojson&steps=false',ctl?{signal:ctl.signal}:{})
  .then(function(r){if(!r.ok)throw new Error('http '+r.status);return r.json()})
  .then(function(j){var rt=j&&j.routes&&j.routes[0],g=rt&&rt.geometry&&rt.geometry.coordinates;if(!g||g.length<2)throw new Error('no route');
   var c=g.map(function(p){return [+p[1].toFixed(6),+p[0].toFixed(6)]});c.unshift(a.slice());c.push(b.slice());
   wmRSave(k,{c:c,d:Math.round(rt.distance),t:Date.now()});WM.sig='';if(view==='map')updateMap()})
  .catch(function(){WMR.fail[k]=1})
  .then(function(){clearTimeout(to);delete WMR.pend[k];setTimeout(function(){WMR.busy=false;wmRNext()},300)})}
function wmMidPt(c){var L=[0],i;for(i=1;i<c.length;i++)L.push(L[i-1]+wmKm(c[i-1],c[i]));var h=L[L.length-1]/2;
 for(i=1;i<c.length;i++)if(L[i]>=h){var t=(h-L[i-1])/((L[i]-L[i-1])||1);return [c[i-1][0]+(c[i][0]-c[i-1][0])*t,c[i-1][1]+(c[i][1]-c[i-1][1])*t]}return c[0]}
var WMDASH=[[0,4,3],[0.5,4,2.5],[1,4,2],[1.5,4,1.5],[2,4,1],[2.5,4,0.5],[3,4,0],[0,0.5,3,3.5],[0,1,3,3],[0,1.5,3,2.5],[0,2,3,2],[0,2.5,3,1.5],[0,3,3,1],[0,3.5,3,0.5]];
function wmCabImg(m,id,w,h,draw){if(m.hasImage(id))return;var cv=document.createElement('canvas');cv.width=w;cv.height=h;var x=cv.getContext('2d');draw(x);
 m.addImage(id,{width:w,height:h,data:new Uint8Array(x.getImageData(0,0,w,h).data.buffer)},{pixelRatio:2})}
function wmCabLayers(m){var E={type:'FeatureCollection',features:[]},z=function(a,b){return ['interpolate',['exponential',1.4],['zoom'],11,a,17,b]},lay={'line-cap':'round','line-join':'round'};
 m.addSource('wm_cab',{type:'geojson',data:E,lineMetrics:true});m.addSource('wm_cabj',{type:'geojson',data:E});
 /* copper joint sleeve (as in the user's picture): copper body + dark rings + light ferrule in the middle */
 wmCabImg(m,'wm-joint',44,28,function(x){var g=x.createLinearGradient(0,4,0,24);g.addColorStop(0,'#f6c58a');g.addColorStop(.45,'#c8772f');g.addColorStop(1,'#6e3a12');
  x.fillStyle=g;x.beginPath();x.roundRect?x.roundRect(2,5,40,18,5):x.rect(2,5,40,18);x.fill();
  var gm=x.createLinearGradient(0,6,0,22);gm.addColorStop(0,'#e8edf2');gm.addColorStop(1,'#7d8894');x.fillStyle=gm;x.fillRect(16,6,12,16);
  x.strokeStyle='rgba(40,20,5,.85)';x.lineWidth=2;[9,15,29,35].forEach(function(k){x.beginPath();x.moveTo(k,6);x.lineTo(k,22);x.stroke()});
  x.strokeStyle='rgba(0,0,0,.35)';x.setLineDash([2,2]);x.lineWidth=1;x.beginPath();x.moveTo(16,10);x.lineTo(28,10);x.moveTo(16,14);x.lineTo(28,14);x.moveTo(16,18);x.lineTo(28,18);x.stroke()});
 /* glowing cyan chevron for the feed direction */
 wmCabImg(m,'wm-chev',28,28,function(x){x.shadowColor='#00E5FF';x.shadowBlur=6;x.strokeStyle='#7df3ff';x.lineWidth=4;x.lineCap='round';x.lineJoin='round';x.beginPath();x.moveTo(9,6);x.lineTo(18,14);x.lineTo(9,22);x.stroke()});
 m.addLayer({id:'wm_cabj',type:'circle',source:'wm_cabj',paint:{'circle-radius':z(10,22),'circle-color':'#00E5FF','circle-blur':.75,'circle-opacity':.45}},'wm_ln_t');
 m.addLayer({id:'wm_cab_g',type:'line',source:'wm_cab',layout:lay,paint:{'line-color':'#00E5FF','line-width':z(14,30),'line-opacity':.28,'line-blur':8}},'wm_ln_t');
 m.addLayer({id:'wm_cab_s',type:'line',source:'wm_cab',layout:lay,paint:{'line-color':'#0b0f16','line-width':z(7,17)}},'wm_ln_t');
 /* cable sheath: dark body with a lighter top edge and a cyan rim, so it reads as a round cable, not a flat line */
 m.addLayer({id:'wm_cab_r1',type:'line',source:'wm_cab',layout:lay,paint:{'line-color':'#00D4FF','line-opacity':.9,'line-width':z(.8,1.6),'line-offset':z(-3,-7.4)}},'wm_ln_t');
 m.addLayer({id:'wm_cab_r2',type:'line',source:'wm_cab',layout:lay,paint:{'line-color':'#00D4FF','line-opacity':.55,'line-width':z(.6,1.2),'line-offset':z(3,7.4)}},'wm_ln_t');
 m.addLayer({id:'wm_cab_k',type:'line',source:'wm_cab',layout:lay,paint:{'line-color':'#2a3446','line-width':z(2,5),'line-offset':z(-.8,-2)}},'wm_ln_t');
 m.addLayer({id:'wm_cab_f',type:'line',source:'wm_cab',layout:{'line-cap':'butt','line-join':'round'},paint:{'line-color':'#7df3ff','line-opacity':.95,'line-blur':1,'line-width':z(1.6,3.6),'line-dasharray':WMDASH[6]}},'wm_ln_t');
 m.addLayer({id:'wm_cab_j',type:'symbol',source:'wm_cab',minzoom:13.5,layout:{'symbol-placement':'line','symbol-spacing':160,'icon-image':'wm-joint','icon-size':z(.7,1.6),'icon-rotation-alignment':'map','icon-keep-upright':false,'icon-allow-overlap':true,'icon-ignore-placement':true}},'wm_ln_t');
 m.addLayer({id:'wm_cab_a',type:'symbol',source:'wm_cab',minzoom:13,layout:{'symbol-placement':'line','symbol-spacing':90,'icon-image':'wm-chev','icon-size':z(.6,1.1),'icon-rotation-alignment':'map','icon-keep-upright':false,'icon-allow-overlap':true,'icon-ignore-placement':true}},'wm_ln_t')}
function wmCabDraw(CB){var m=WM.map;if(!m||!m.getSource('wm_cab'))return;var F=[],J=[],seen={};
 WMC.mk.forEach(function(x){x.remove()});WMC.mk=[];
 CB.forEach(function(it){var rt=wmRouteGet(it.a,it.b);if(!rt)wmRQueue(it.a,it.b);var c=rt?rt.c:[it.a,it.b],d=rt?rt.d:Math.round(wmKm(it.a,it.b)*1000);
  F.push({type:'Feature',properties:{},geometry:{type:'LineString',coordinates:c.map(function(p){return [p[1],p[0]]})}});
  [it.a,it.b].forEach(function(p){var k=p[0].toFixed(5)+','+p[1].toFixed(5);if(seen[k])return;seen[k]=1;J.push({type:'Feature',properties:{},geometry:{type:'Point',coordinates:[p[1],p[0]]}})});
  var el=document.createElement('div');el.className='wm-cbadge';el.innerHTML='<b>'+esc(it.f.feederNo?'F '+it.f.feederNo:'فيدر')+'</b><i></i><span>13.8 kV</span><i></i><span dir="rtl">'+(rt?'':'≈ ')+isoTxt(d)+'</span>';
  el.title=rt?'المسافة بالشوارع (تقديرية) إلى المحطة '+it.n:'خط مستقيم إلى المحطة '+it.n+' (مسار الشوارع لم يُحمَّل بعد)';
  var mp=wmMidPt(c);WMC.mk.push(new maplibregl.Marker({element:el,anchor:'center'}).setLngLat([mp[1],mp[0]]).addTo(m))});
 m.getSource('wm_cab').setData({type:'FeatureCollection',features:F});m.getSource('wm_cabj').setData({type:'FeatureCollection',features:J});
 WMC.on=F.length>0;if(WMC.on)wmCabAnim()}
function wmCabAnim(){if(WMC.raf)return;var rm=window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches;if(rm)return;
 var tick=function(ts){WMC.raf=0;var m=WM.map;if(!WMC.on||!m||view!=='map'||!m.getLayer('wm_cab_f'))return;
  if(!document.hidden&&ts-WMC.t>55){WMC.t=ts;WMC.step=(WMC.step+1)%WMDASH.length;try{m.setPaintProperty('wm_cab_f','line-dasharray',WMDASH[WMC.step]);
   if(WMC.step%2===0)m.setPaintProperty('wm_cabj','circle-opacity',.3+.3*(1+Math.sin(ts/450))/2)}catch(e){}}
  WMC.raf=requestAnimationFrame(tick)};WMC.raf=requestAnimationFrame(tick)}
function wmFit(vis){if(!WM.map)return;vis=vis||wmVis();if(!vis.length)return;var b=new maplibregl.LngLatBounds(),sm=window.innerWidth<900;vis.forEach(function(o){b.extend([o.p[1],o.p[0]])});
 WM.map.fitBounds(b,{maxZoom:15.5,duration:WM.fitted?600:0,padding:{top:sm?170:110,bottom:sm?100:80,left:sm?30:110,right:sm?80:(WM.panel?300:90)}});WM.fitted=true}
function wmSheet(html,kind){var sh=$('#wm_sheet');if(!sh)return;
 if(html==null){sh.hidden=true;sh.innerHTML='';if(WM.selId)wmSetOn(WM.selId,0);WM.sheet=null;WM.selId='';wmChips();return}
 WM.sheet=kind;sh.innerHTML=html;sh.hidden=false;sh.scrollTop=0;wmChips()}
function wmShow(o){var K=WM.K,f=o.f,hv=o.t==='hv',c=K.col[o.con];
 if(WM.selId&&WM.selId!==f._id)wmSheet(null);WM.selId=f._id;wmSetOn(f._id,1);
 var g=o.p?'https://www.google.com/maps/search/?api=1&query='+o.p[0]+','+o.p[1]:'';
 var kv=[['رقم الشغل','<span class="mono">'+esc(f.taskNo||f.faultNo)+'</span>'],['الوصف',esc(f.desc||'—')],['الحي',esc(o.dist||'غير محدد')]].concat(hv?[['الرئيسية','<span class="mono">'+esc(f.feederNo||'—')+'</span>'],['نقاط العزل','<span class="mono">'+esc(f.isoPoints||'—')+'</span>']].concat(isoSeg(f)?[['المسافة بين نقطتي العزل','≈ '+isoTxt(isoSeg(f).m)+' (خط مستقيم)']]:[]):[['المحطة','<span class="mono">'+esc(f.stationNo||'—')+'</span>'],['الفيدر','<span class="mono">'+esc(f.feederNo||'—')+'</span>']]).concat([['الحالة',esc(f.actions||f.status||'—')],['التاريخ','<span class="mono">'+esc(f.date||'—')+'</span>'],['مصدر الموقع',o.p?wmSrc(o):'غير محفوظ']]);
 wmSheet('<div class="grab"></div><div class="hd"><i class="wm-dot" style="background:'+c+'"></i><b>'+esc(o.con)+'</b><span class="tg">'+(hv?'جهد متوسط':'جهد منخفض')+'</span><button class="wm-ib x" data-act="wmclose" aria-label="إغلاق">'+WMI.x+'</button></div>'+
  '<div class="wm-kv">'+kv.map(function(r){return '<span>'+r[0]+'</span><span>'+r[1]+'</span>'}).join('')+'</div>'+
  '<div class="acts"><button class="p" data-open="'+o.t+'|'+esc(f._id)+'">فتح السجل</button>'+(g?'<a href="'+esc(g)+'" target="_blank" rel="noopener">Google Maps</a>':(canWrite?'<button data-act="wmadd:'+o.t+'|'+esc(f._id)+'">إضافة موقع</button>':''))+'</div>','pin');
 var fp0=WM.typ==='hv'&&hv&&!o.off&&wmFeederPos(o);
 if(fp0&&WM.map){var pts=[fp0];String(f.isoPoints||'').split(/[^0-9]+/).filter(Boolean).forEach(function(n){var g=geoNo(n);if(g)pts.push(g)});if(pts.length===1&&o.p)pts.push(o.p);
  if(pts.length>1){var sh0=$('#wm_sheet'),sm0=window.innerWidth<900,la=pts.map(function(q){return q[0]}),lo=pts.map(function(q){return q[1]});
   WM.map.fitBounds([[Math.min.apply(null,lo),Math.min.apply(null,la)],[Math.max.apply(null,lo),Math.max.apply(null,la)]],{padding:sm0?{top:150,bottom:Math.min(window.innerHeight*0.55,(sh0?sh0.offsetHeight:0)+60),left:50,right:50}:{top:180,bottom:90,left:90,right:420},maxZoom:16.5,duration:600});return}} /* «المتوسط»: zoom out enough to show the feeder with its isolation points (user, 08-12-2026) */
 if(o.p&&WM.map){var sh=$('#wm_sheet'),sm=window.innerWidth<900;WM.map.easeTo({center:[o.p[1],o.p[0]],zoom:Math.max(WM.map.getZoom(),15.5),offset:[0,sm?-Math.max(0,(sh?sh.offsetHeight:0)/2-30):0],duration:600})}}
function wmMissSheet(){var K=WM.K;if(!K)return;var miss=K.list.filter(function(o){return !o.p&&(!WM.sel||o.con===WM.sel)&&(!WM.typ||o.t===WM.typ)});
 wmSheet('<div class="grab"></div><div class="hd"><b>أشغال بلا موقع محفوظ ('+miss.length+')</b><button class="wm-ib x" data-act="wmclose" aria-label="إغلاق">'+WMI.x+'</button></div>'+
  (miss.length?'<div style="font-size:12.5px;color:#59616a;padding-bottom:4px">'+(canWrite?'اضغط «إضافة موقع» ثم اضغط مكان الشغل على الخريطة أو الصق إحداثياته، فيُحفظ ويظهر للجميع.':'يضيف المدير أو المحرر مواقع هذه الأشغال.')+'</div><div class="wm-ml">'+miss.map(function(o){var f=o.f,hv=o.t==='hv';return '<div class="wm-mi"><i class="wm-dot" style="background:'+K.col[o.con]+'"></i><div><b class="mono">'+esc(f.taskNo||f.faultNo)+'</b> · '+esc(o.con)+' · '+(hv?'متوسط':'منخفض')+'<small>'+(hv?'نقاط العزل: '+esc(f.isoPoints||'لا يوجد'):'المحطة: '+esc(f.stationNo||'لا يوجد'))+' — '+esc(f.desc||'')+'</small></div>'+(canWrite?'<button class="btn sm pri" data-act="wmadd:'+o.t+'|'+esc(f._id)+'">إضافة موقع</button>':'')+'</div>'}).join('')+'</div>':'<div style="padding:8px 0;color:#59616a">كل الأشغال القائمة لها موقع على الخريطة.</div>'),'miss')}
function wmSearch(){var q=$('#wm_q'),r=$('#wm_res');if(!q||!r)return;var s=q.value.trim().toLowerCase();if(!s||!WM.K){r.hidden=true;r.innerHTML='';return}
 var K=WM.K,out=[],has=function(v){return v!=null&&String(v).toLowerCase().indexOf(s)>=0};
 K.cons.forEach(function(c){if(has(c))out.push('<button data-act="wmsel:'+esc(c)+'"><i class="wm-dot" style="background:'+K.col[c]+'"></i><div>'+esc(c)+'<small>مقاول · '+K.list.filter(function(o){return o.con===c&&o.p}).length+' موقع</small></div></button>')});
 Object.keys(DGEO).forEach(function(n){if(out.length<14&&has(n))out.push('<button data-act="wmdist:'+esc(n)+'"><i class="wm-dot" style="background:#fff"></i><div>'+esc(n)+'<small>حي</small></div></button>')});
 K.list.forEach(function(o){var f=o.f;if(out.length>=14)return;if(has(f.taskNo)||has(f.faultNo)||has(f.stationNo)||has(f.feederNo)||has(f.isoPoints)||has(o.dist))
  out.push('<button data-act="wmgo:'+esc(f._id)+'"><i class="wm-dot" style="background:'+K.col[o.con]+'"></i><div><span class="mono">'+esc(f.taskNo||f.faultNo)+'</span> · '+esc(o.con)+'<small>'+(o.t==='hv'?'متوسط · الرئيسية '+esc(f.feederNo||'—'):'منخفض · المحطة '+esc(f.stationNo||'—'))+(o.dist?' · '+esc(o.dist):'')+(o.p?'':' · بلا موقع')+'</small></div></button>')});
 r.innerHTML=out.length?out.join(''):'<div class="e">لا توجد نتائج لـ «'+esc(q.value.trim())+'»</div>';r.hidden=false}
function wmGo(id){var o=WM.K&&WM.K.list.filter(function(x){return x.f._id===id})[0];if(!o)return;var q=$('#wm_q'),r=$('#wm_res');if(r)r.hidden=true;if(q)q.blur();
 if(o.p&&((WM.sel&&o.con!==WM.sel)||(WM.typ&&o.t!==WM.typ))){WM.sel='';WM.typ='';WM.lastSel='|';updateMap()}wmShow(o)}
function wmMe(){if(!navigator.geolocation){toast('تحديد الموقع غير متاح في هذا المتصفح',1);return}
 navigator.geolocation.getCurrentPosition(function(p){if(!WM.map)return;var ll=[p.coords.longitude,p.coords.latitude];if(WM.me)WM.me.remove();var el=document.createElement('div');el.className='wm-me';
  WM.me=new maplibregl.Marker({element:el}).setLngLat(ll).addTo(WM.map);WM.map.flyTo({center:ll,zoom:Math.max(WM.map.getZoom(),15)})},
  function(){toast('تعذّر تحديد موقعك — اسمح للمتصفح بالوصول للموقع',1)},{enableHighAccuracy:true,timeout:10000})}
function wmBase(b){WM.base=b;var m=WM.map;if(m&&m.getLayer('wm_sat'))m.setLayoutProperty('wm_sat','visibility',b==='sat'?'visible':'none');if(m){['wm_cf','wm_cfo'].forEach(function(id){if(m.getLayer(id))m.setLayoutProperty(id,'visibility',b==='cons'?'visible':'none')})}var lg=$('#wm_leg');if(lg)lg.hidden=b!=='cons';var l=$('#wm_lay');if(l){[].forEach.call(l.children,function(x){x.classList.toggle('on',x.dataset.act==='wmbase:'+b)});l.hidden=true}}
function wmToggleFull(){WM.full=true;if(WM.map)setTimeout(function(){WM.map.resize()},60)}
function wmSetTmp(p){if(!WM.map)return;if(WM.tmp)WM.tmp.remove();var el=document.createElement('div');el.innerHTML=wmPin('#111','x',1);WM.tmp=new maplibregl.Marker({element:el,anchor:'bottom'}).setLngLat([p[1],p[0]]).addTo(WM.map)}
function wmFind(ek,id){return S[ek].filter(function(f){return f._id===id})[0]}
function wmAdd(arg){var p=arg.split('|'),ek=p[0],f=wmFind(ek,p.slice(1).join('|'));if(!f||!canWrite)return;
 wmSheet(null);WM.pick={ek:ek,id:f._id};var k=$('#wm_pick');if(!k)return;k.hidden=false;
 var lvSt=ek==='lv'&&f.stationNo;
 k.innerHTML='<b>موقع الشغل '+esc(f.taskNo||f.faultNo)+'</b><span>اضغط مكانه على الخريطة، أو الصق إحداثيات أو رابط Google Maps الكامل.'+(lvSt?' يُحفظ كموقع للمحطة '+esc(f.stationNo)+' فيظهر لكل أعطالها.':' يُحفظ لهذا الشغل.')+'</span>'+
  '<input id="wm_in" dir="ltr" placeholder="24.560974, 46.514000" autocomplete="off"><div class="ft" style="margin:0"><button class="btn sm pri" data-act="wmsave">حفظ الموقع</button><button class="btn sm" data-act="wmcancel">إلغاء</button></div><small id="wm_err"></small>';
 setTimeout(function(){var i=$('#wm_in');if(i)i.focus()},80);
 $('#wm_in').addEventListener('input',function(){var q=wmParse(this.value);if(q&&!q.err){wmSetTmp(q.p);if(WM.map)WM.map.easeTo({center:[q.p[1],q.p[0]],zoom:Math.max(WM.map.getZoom(),15)})}})}
"""

EVENTS = """
 else if(a==='wmback')go('home');
 else if(a==='wmpanel'){WM.panel=!WM.panel;var wb=$('#wm_box');if(wb)wb.hidden=!WM.panel;var wl=$('#wm_lay');if(wl)wl.hidden=true;wmChips()}
 else if(a==='wmtype'){WM.typ=WM.typ===''?'lv':WM.typ==='lv'?'hv':'';wmSheet(null);updateMap()}
 else if(a==='wmln'){WM.ln=!WM.ln;updateMap()}
 else if(a==='wmold'){WM.old=!WM.old;if(WM.old)wmOldSheet();else if(WM.sheet==='old')wmSheet(null);updateMap()}
 else if(a.indexOf('wmoldgo:')===0){var oid=a.slice(8),oo=WM.K&&WM.K.list.find(function(x){return x.f._id===oid});if(oo)wmShow(oo)}
 else if(a==='wmmiss'){if(WM.sheet==='miss')wmSheet(null);else wmMissSheet()}
 else if(a==='wmlay'){var wl2=$('#wm_lay');if(wl2)wl2.hidden=!wl2.hidden}
 else if(a.indexOf('wmbase:')===0)wmBase(a.slice(7));
 else if(a==='wmclose')wmSheet(null);
 else if(a==='wmfit')wmFit();
 else if(a==='wmme')wmMe();
 else if(a==='wmzin'){if(WM.map)WM.map.zoomIn()}
 else if(a==='wmzout'){if(WM.map)WM.map.zoomOut()}
 else if(a.indexOf('wmgo:')===0)wmGo(a.slice(5));
 else if(a.indexOf('wmdist:')===0){var dg=DGEO[a.slice(7)],wr2=$('#wm_res');if(wr2)wr2.hidden=true;if(dg&&WM.map)WM.map.flyTo({center:[dg[1],dg[0]],zoom:15})}"""


def apply(h):
    def one(old, new):
        assert h.count(old) == 1, 'site_map: not found once: ' + old[:70]
        return h.replace(old, new)
    # CSS: replace the Claude map styles
    i = h.index('.wm-wrap{position:relative;'); j = h.index('.wm-mi small{display:block;color:var(--muted);overflow-wrap:anywhere}\n', i)
    j += len('.wm-mi small{display:block;color:var(--muted);overflow-wrap:anywhere}\n')
    h = h[:i] + CSS + h[j:]
    # JS: renderMap … wmCancel's predecessor (keep wmParse, wmCancel, wmSave)
    i = h.index('function renderMap(){'); j = h.index('function wmParse(s){', i)
    js = JS.replace('__ML__', ML).replace('__RTL__', RTL).replace('__STYLE__', STYLE).replace('__SAT__', SAT)
    h = h[:i] + js + h[j:]
    # wmCancel: no auto full-screen toggle any more; remove the temp marker the MapLibre way
    h = one("function wmCancel(){WM.pick=null;if(WM.autoFull&&WM.full)wmToggleFull();WM.autoFull=false;var k=$('#wm_pick');if(k){k.hidden=true;k.innerHTML=''}if(WM.tmp&&WM.map){WM.map.removeLayer(WM.tmp);WM.tmp=null}}",
            "function wmCancel(){WM.pick=null;var k=$('#wm_pick');if(k){k.hidden=true;k.innerHTML=''}if(WM.tmp){WM.tmp.remove();WM.tmp=null}}")
    # events
    h = one(" else if(a==='wmcancel')wmCancel();", " else if(a==='wmcancel')wmCancel();" + EVENTS)
    h = one("else if(a.indexOf('wmsel:')===0){WM.sel=a.slice(6);updateMap()}",
            "else if(a.indexOf('wmsel:')===0){WM.sel=a.slice(6);wmSheet(null);var wq=$('#wm_q'),wr3=$('#wm_res');if(wr3&&!wr3.hidden){wr3.hidden=true;if(wq)wq.value=''}if(window.innerWidth<900){WM.panel=false;var wb2=$('#wm_box');if(wb2)wb2.hidden=true}updateMap()}")
    return h
