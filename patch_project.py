from pathlib import Path
import sys
root=Path(sys.argv[1])
html=root/'app/src/main/assets/index.html'
s=html.read_text(encoding='utf-8')
repls={
'<title>حاسبة تخطيط المسالك العسكرية (نموذج أولي)</title>':'<title>منصة تقييم سلامة الطرق</title>',
'<h1>حاسبة تخطيط المسالك العسكرية</h1>':'<h1>منصة تقييم سلامة الطرق</h1>',
'نموذج أولي مرافق للبحث: يحسب درجة خطورة كل مقطع (S) وكلفة كل مسلك (C) ويقارن بين المسالك.':'نموذج تجريبي لدعم دراسة سلامة الطرق: يحسب مؤشرات المخاطر ويقارن بيانات طرق افتراضية.',
'الأرقام الظاهرة بيانات وهمية للتوضيح فقط، والأوزان أولية غير مُعايَرة. لا تُدخل هنا أي مسلك أو معطى عسكري حقيقي.':'البيانات المعروضة افتراضية لأغراض البحث والتعليم وليست بيانات مرور مباشرة أو توصية تشغيلية. لا تُدخل معلومات حساسة أو مواقع فعلية.',
'العوامل الأمنية':'الحوادث والإغلاقات المسجلة','تآكل العتاد':'تآكل المركبة','أولويات المهمة (أوزان الكلفة C)':'أولويات المقارنة (أوزان الكلفة C)','المسالك ومقاطعها':'الطرق ومقاطعها',
'النتيجة دعم للقرار وليست قرارًا: يبقى للمخطط والقائد تقدير الظروف الميدانية.':'النتيجة مؤشر بحثي تقريبي وليست قرارًا آليًا أو بديلاً عن التقييم الميداني المختص.'}
for a,b in repls.items(): s=s.replace(a,b)
s=s.replace('</style>','@media print{button{display:none!important}body{background:#fff;color:#111}section{break-inside:avoid}#map{height:220px!important}}\n</style>')
s=s.replace('</head>','<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" crossorigin=""/>\n</head>')
map_html='''<section>
<h2>الخريطة التفاعلية — OpenStreetMap</h2>
<p class="mut">خريطة عامة للعرض والاستكشاف فقط. العلامات أمثلة تعليمية ولا تمثل حوادث أو مخاطر حقيقية.</p>
<div id="map" style="height:300px;border:1px solid var(--line);border-radius:6px;overflow:hidden;background:var(--soft)"></div>
<p class="mut">مصدر الخريطة: © OpenStreetMap contributors. يلزم اتصال بالإنترنت لعرض الخريطة.</p>
<div class="pre"><button class="p" data-a="save">حفظ البيانات</button><button data-a="export">تصدير تقرير CSV</button><button data-a="print">طباعة النتائج / PDF</button><span id="saveStatus" class="mut" aria-live="polite"></span></div>
</section>
<section>
<h2>1. أوزان عوامل الخطورة (S)</h2>'''
s=s.replace('<section>\n<h2>1. أوزان عوامل الخطورة (S)</h2>',map_html)
s=s.replace('<script>\nconst F=', '<script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js" crossorigin=""></script>\n<script>\nconst F=')
js='''function saveState(show=true){try{localStorage.setItem("roadSafetyDemoState",JSON.stringify({W,CW,R}));if(show)$("#saveStatus").textContent="تم الحفظ على هذا الجهاز"}catch(e){$("#saveStatus").textContent="تعذر الحفظ"}}
function loadState(){try{const v=JSON.parse(localStorage.getItem("roadSafetyDemoState")||"null");if(v&&Array.isArray(v.W)&&v.CW&&Array.isArray(v.R)){W=v.W;CW=v.CW;R=v.R}}catch(e){}}
function exportCSV(){const lines=[["الطريق","الطول كم","الزمن دقيقة","الوقود لتر","مؤشر الخطورة","تآكل المركبة","الكلفة"]];const sw=W.reduce((a,b)=>a+b,0)||1,w=W.map(v=>v/sw),cs=CW.a+CW.b+CW.g+CW.d||1;const A=R.map(r=>{let L=0,T=0,F=0,Q=0,V=0;r.segs.forEach(s=>{let d=+s.len||0;L+=d;T+=d/Math.max(+s.spd||1,1)*60;F+=d*(+s.rate||0)/100;Q+=d*s.x.reduce((a,v,i)=>a+v*w[i],0);V+=d*(+s.wear||0)});return{name:r.name,L,T,F,Q:L?Q/L:0,V:L?V/L:0}});const mt=Math.max(...A.map(x=>x.T),1),mf=Math.max(...A.map(x=>x.F),1);A.forEach(x=>lines.push([x.name,x.L.toFixed(2),x.T.toFixed(1),x.F.toFixed(2),x.Q.toFixed(3),x.V.toFixed(3),((CW.a*x.T/mt+CW.b*x.Q+CW.g*x.F/mf+CW.d*x.V)/cs).toFixed(3)]));const csv="\uFEFF"+lines.map(r=>r.map(v=>'"'+String(v).replace(/"/g,'""')+'"').join(",")).join("\n"),u=URL.createObjectURL(new Blob([csv],{type:"text/csv;charset=utf-8"})),a=document.createElement("a");a.href=u;a.download="road-safety-report.csv";a.click();setTimeout(()=>URL.revokeObjectURL(u),1200)}
function initMap(){if(!window.L){$("#map").textContent="تعذر تحميل الخريطة؛ تحقق من الإنترنت.";return}const m=L.map("map").setView([35.8,10.2],7);L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png",{maxZoom:19,attribution:"&copy; OpenStreetMap contributors"}).addTo(m);[[36.8065,10.1815,"تونس — مثال توضيحي"],[35.8256,10.637,"سوسة — مثال توضيحي"],[35.6781,10.096,"القيروان — مثال توضيحي"]].forEach((p,i)=>L.circleMarker([p[0],p[1]],{radius:8,color:i===0?"#287a49":"#b47a18",fillOpacity:.75}).addTo(m).bindPopup(p[2]+"<br>بيانات افتراضية فقط"))}
'''
s=s.replace('function calc(){',js+'function calc(){')
s=s.replace('$("#res").innerHTML=h}', '$("#res").innerHTML=h;saveState(false)}')
s=s.replace('if(d.a==="pre"){CW={...PRE[d.k]};drawC()}','if(d.a==="save"){saveState(true);return}\nelse if(d.a==="export"){exportCSV();return}\nelse if(d.a==="print"){window.print();return}\nelse if(d.a==="pre"){CW={...PRE[d.k]};drawC()}')
s=s.replace('drawW();drawC();drawR();calc();','loadState();drawW();drawC();drawR();calc();initMap();')
html.write_text(s,encoding='utf-8')
manifest=root/'app/src/main/AndroidManifest.xml'; m=manifest.read_text(encoding='utf-8')
m=m.replace('<manifest xmlns:android="http://schemas.android.com/apk/res/android">','<manifest xmlns:android="http://schemas.android.com/apk/res/android">\n    <uses-permission android:name="android.permission.INTERNET" />').replace('android:label="حاسبة تخطيط المسالك"','android:label="منصة تقييم سلامة الطرق"'); manifest.write_text(m,encoding='utf-8')
build=root/'app/build.gradle'; b=build.read_text().replace('versionCode 1','versionCode 2').replace("versionName '1.0'","versionName '1.1'"); build.write_text(b)
(root/'README_AR.txt').write_text('''منصة تقييم سلامة الطرق — نسخة تجريبية 1.1

- خريطة تفاعلية عامة من OpenStreetMap ونقاط عرض افتراضية.
- تقييم عوامل مخاطر الطرق ومقارنة مؤشرات الزمن والوقود والخطورة وتآكل المركبة.
- حفظ البيانات محلياً على الجهاز وتصدير CSV والطباعة.
- الخريطة تحتاج الإنترنت؛ الحسابات تعمل محلياً.
- البيانات افتراضية وليست بيانات مرور مباشرة. لا تُدخل بيانات حساسة أو مواقع فعلية.
- نموذج بحثي عام لسلامة الطرق، وليس أداة لتخطيط تحركات أو عمليات ميدانية.
- يجب الالتزام بسياسة خوادم OpenStreetMap وإظهار نسب المصدر.
''',encoding='utf-8')

main_java=root/'app/src/main/java/com/example/routeplanner/MainActivity.java'
if main_java.exists():
    j=main_java.read_text(encoding='utf-8')
    j=j.replace('webView.getSettings().setDomStorageEnabled(true);','webView.getSettings().setDomStorageEnabled(true);\n        webView.getSettings().setUserAgentString(webView.getSettings().getUserAgentString() + " RoadSafetyDemo/1.1");')
    main_java.write_text(j,encoding='utf-8')

import re
gradle_text=build.read_text(encoding='utf-8')
match=re.search(r'applicationId\s+["\']([^"\']+)["\']',gradle_text)
if match:
    new_id=match.group(1)+'.osmprototype'
    gradle_text=gradle_text[:match.start(1)]+new_id+gradle_text[match.end(1):]
else:
    ns=re.search(r'namespace\s+["\']([^"\']+)["\']',gradle_text)
    old_manifest=manifest.read_text(encoding='utf-8')
    mp=re.search(r'package=["\']([^"\']+)["\']',old_manifest)
    base=(ns.group(1) if ns else (mp.group(1) if mp else 'org.example.roadsafety'))
    new_id=base+'.osmprototype'
    gradle_text=re.sub(r'(defaultConfig\s*\{)',r'\1\n        applicationId "'+new_id+r'"',gradle_text,count=1)
build.write_text(gradle_text,encoding='utf-8')


# Reliability update: avoid external Leaflet JavaScript and make navigation explicit.
html_text=html.read_text(encoding='utf-8')
html_text=html_text.replace('<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" integrity="sha256-p4NxAoJBhIIN+hmNHrzRCf9tD/miZyoHS5obTRR9BMY=" crossorigin=""/>','')
html_text=html_text.replace('<script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js" integrity="sha256-20nQCchB9co0qIjJZRGuk2/Z9VM+kNiyxNV1lvTlZBo=" crossorigin=""></script>','')
html_text=re.sub(r'<div id="map" style="height:300px;border:1px solid var\(--line\);border-radius:6px;overflow:hidden;background:var\(--soft\)"></div>',
'''<iframe id="mapFrame" title="خريطة OpenStreetMap لتونس" src="https://www.openstreetmap.org/export/embed.html?bbox=8.8%2C33.0%2C12.0%2C37.6&layer=mapnik&marker=35.8%2C10.2" style="width:100%;height:300px;border:1px solid var(--line);border-radius:6px;background:var(--soft)" loading="eager" referrerpolicy="strict-origin-when-cross-origin"></iframe>''',html_text)
html_text=html_text.replace('<section>\n<h2>1. أوزان عوامل الخطورة (S)</h2>','<section id="weights">\n<h2>1. أوزان عوامل الخطورة (S)</h2>')
html_text=html_text.replace('<section>\n<h2>2. أولويات المقارنة (أوزان الكلفة C)</h2>','<section id="priorities">\n<h2>2. أولويات المقارنة (أوزان الكلفة C)</h2>')
html_text=html_text.replace('<section>\n<h2>3. الطرق ومقاطعها</h2>','<section id="routes">\n<h2>3. الطرق ومقاطعها</h2>')
html_text=html_text.replace('<div id="wbox"></div>','<div id="wbox"></div><div class="pre"><button type="button" data-go="priorities" class="p">التالي: الأولويات</button></div>')
html_text=html_text.replace('<div id="cbox"></div>','<div id="cbox"></div><div class="pre"><button type="button" data-go="routes" class="p">التالي: الطرق والمقاطع</button></div>')
html_text=html_text.replace('<button class="p" data-a="addr">إضافة مسلك</button><button data-a="reset">استرجاع المثال</button>','<button class="p" data-a="addr">إضافة طريق</button><button data-a="reset">استرجاع المثال</button><div class="pre"><button type="button" data-go="res" class="p">عرض النتائج والحساب</button></div>')
html_text=html_text.replace('<div class="pre"><button class="p" data-a="save">حفظ البيانات</button>','<div class="pre"><button type="button" data-go="weights">ابدأ تقييم الأوزان</button><button class="p" data-a="save">حفظ البيانات</button>')
html_text=html_text.replace('function initMap(){if(!window.L){$("#map").textContent="تعذر تحميل الخريطة؛ تحقق من الاتصال بالإنترنت.";return}const map=L.map("map").setView([35.8,10.2],7);L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png",{maxZoom:19,attribution:"&copy; <a href=\\"https://www.openstreetmap.org/copyright\\">OpenStreetMap contributors</a>"}).addTo(map);const demoPoints=[[36.8065,10.1815,"نقطة عرض تجريبية — تونس"],[35.8256,10.63699,"نقطة عرض تجريبية — سوسة"],[35.6781,10.0963,"نقطة عرض تجريبية — القيروان"]];demoPoints.forEach((p,i)=>L.circleMarker([p[0],p[1]],{radius:8,color:i===0?"#287a49":"#b47a18",fillOpacity:.75}).addTo(map).bindPopup(p[2]+"<br>بيانات افتراضية فقط"));}',
'function initMap(){/* الخريطة محمّلة داخل إطار OpenStreetMap لتفادي الاعتماد على مكتبات خارجية */}')
html_text=html_text.replace('loadState();drawW();drawC();drawR();calc();initMap();','''loadState();drawW();drawC();drawR();calc();
document.addEventListener("click",e=>{const b=e.target.closest("button[data-go]");if(b){const target=document.getElementById(b.dataset.go);if(target)target.scrollIntoView({behavior:"smooth",block:"start"});}});
document.addEventListener("change",e=>{if(e.target.matches('input[type="range"],input[type="number"],input[type="text"]'))calc();});''')
html.write_text(html_text,encoding='utf-8')

# Explicitly allow HTTPS content and network images in Android WebView.
if main_java.exists():
    j=main_java.read_text(encoding='utf-8')
    j=j.replace('webView.getSettings().setDomStorageEnabled(true);','''webView.getSettings().setDomStorageEnabled(true);
        webView.getSettings().setLoadsImagesAutomatically(true);
        webView.getSettings().setBlockNetworkLoads(false);
        webView.getSettings().setBlockNetworkImage(false);''')
    main_java.write_text(j,encoding='utf-8')


# Remove any leftover CDN references after switching the map to the OSM embed.
html_text=html.read_text(encoding='utf-8')
html_text=re.sub(r'<link\b[^>]*leaflet[^>]*>\s*','',html_text,flags=re.I)
html_text=re.sub(r'<script\b[^>]*leaflet[^>]*>\s*</script>\s*','',html_text,flags=re.I)
html.write_text(html_text,encoding='utf-8')

# Give this build a distinct package name so it can coexist with the previous APK.
gradle_text=build.read_text(encoding='utf-8')
gradle_text=re.sub(r'applicationId\s+["\']([^"\']+)["\']',
                   lambda m: 'applicationId "'+m.group(1)+'.v2"',gradle_text,count=1)
gradle_text=re.sub(r'versionCode\s+\d+','versionCode 3',gradle_text,count=1)
gradle_text=re.sub(r'versionName\s+["\'][^"\']+["\']','versionName "1.1.2"',gradle_text,count=1)
build.write_text(gradle_text,encoding='utf-8')


# Repair the CSV newline literal: Python must not turn the JS "\n" into a real line break.
html_text=html.read_text(encoding='utf-8')
html_text=html_text.replace('.join("'+chr(10)+'")','.join(String.fromCharCode(10))')
html.write_text(html_text,encoding='utf-8')
