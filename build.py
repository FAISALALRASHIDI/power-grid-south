#!/usr/bin/env python3
"""Build the website (docs/index.html) from the Claude program file.
The Claude artifact stays the single source of truth; this script only
wraps it in a full HTML page, loads Firebase + shim.js, and swaps the few
Claude-specific texts. Usage: python3 build.py <power-grid-intelligence.html> <out_dir>"""
import sys, os, shutil, re

src, out = sys.argv[1], sys.argv[2]
here = os.path.dirname(os.path.abspath(__file__))
h = open(src, encoding='utf-8').read()

def rep(old, new, count=1):
    global h
    n = h.count(old)
    if n < 1:
        sys.exit('PATCH NOT FOUND: ' + old[:80])
    h = h.replace(old, new, count)

rep('<meta name="claude:viewport-fit-sides" content="cover">\n', '')
# roles note + user management: the site manages accounts itself
rep('تُفرض الصلاحيات على الخادم بحسب مستوى المشاركة في الصفحة: المدير = «محرر» في قائمة المشاركة، المحرر = «مساهم»، المشاهد = «مشاهد» أو «معلّق». مسار النسخ الاحتياطي مغلق على الخادم أمام غير المديرين.',
    'تُفرض الصلاحيات على الخادم (قواعد Firebase) بحسب دور كل حساب. النسخ الاحتياطي وإدارة المستخدمين للمدير فقط.')
rep("<p class=\"cnt\">تُضاف الحسابات وتُغيَّر أدوارها من زر «مشاركة» في أعلى الصفحة (يتولاها المدير أو مالك الصفحة): أضف بريد الموظف واختر «مساهم» ليكون محرراً أو «مشاهد» ليكون مشاهداً، و«محرر» ليكون مديراً. لا يمكن للصفحة نفسها تغيير المشاركة.</p>",
    '<div id="siteUsers"></div>')
rep("انتهت صلاحية ربط Google Drive. أعد ربطه من إعدادات Claude ← الموصلات.", "انتهت جلسة Google Drive. اضغط الزر مرة أخرى واختر حسابك.")
rep("ربط Google Drive غير مفعّل في حسابك. فعّله من إعدادات Claude ← الموصلات.", "تعذّر الاتصال بـ Google Drive.")
rep("لم تتم الموافقة على قراءة Google Drive لهذه الصفحة. اضغط الزر مرة أخرى ثم وافق.", "لم تكتمل الموافقة على قراءة Google Drive. اضغط الزر مرة أخرى، واختر حساب Google الذي يملك ملف Excel، ثم وافق.")

# everyone (viewer too) may run «تحديث» from Excel; only adding/editing stays for editors
rep("""(canWrite?'<div class="ft"><button class="btn pri" data-act="new:lv">'+ic('plus')+'عطل منخفض</button><button class="btn" data-act="new:hv">'+ic('plus')+'عطل ضغط متوسط</button><button class="btn" data-act="qsync" title="يقرأ ملف Excel المربوط ويحدّث البرنامج">'+ic('ext')+'تحديث</button><button class="btn" data-act="sync" title="اختيار ملف التحديث أو رفع ملف">ملف التحديث</button></div>':'')+'</div>';""",
    """('<div class="ft">'+(canWrite?'<button class="btn pri" data-act="new:lv">'+ic('plus')+'عطل منخفض</button><button class="btn" data-act="new:hv">'+ic('plus')+'عطل ضغط متوسط</button>':'')+'<button class="btn" data-act="qsync" title="يقرأ ملف Excel المربوط ويحدّث البرنامج">'+ic('ext')+'تحديث</button><button class="btn" data-act="sync" title="اختيار ملف التحديث أو رفع ملف">ملف التحديث</button></div>')+'</div>';""")
rep("""(e.fault&&canWrite?'<button class="btn" data-act="qsync\"""", """(e.fault?'<button class="btn" data-act="qsync\"""")
rep("""(canWrite?'<div class="ft"><button class="btn" data-act="qsync" title=""", """(true?'<div class="ft"><button class="btn" data-act="qsync" title=""")
rep("""(canWrite?'<div class="ft"><button class="btn" data-act="qsync">""", """(true?'<div class="ft"><button class="btn" data-act="qsync">""")

# website-only work map (MapLibre vector map; see site_map.py)
sys.path.insert(0, here)
import site_map
h = site_map.apply(h)

FB = 'https://www.gstatic.com/firebasejs/10.12.2/'
head = ('<!doctype html>\n<html lang="ar" dir="rtl">\n<head>\n<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">\n'
        '<meta name="robots" content="noindex,nofollow">\n'
        '<style>:root{color-scheme:dark}body{margin:0}img{max-width:100%}[hidden]{display:none!important}</style>\n'
        f'<script src="{FB}firebase-app-compat.js"></script>\n'
        f'<script src="{FB}firebase-auth-compat.js"></script>\n'
        f'<script src="{FB}firebase-firestore-compat.js"></script>\n'
        '<script src="shim.js?v=__SHIMV__"></script>\n</head>\n<body>\n')
h = head + h + '\n</body>\n</html>\n'

os.makedirs(out, exist_ok=True)
relay = os.environ.get('PGI_RELAY') or open(os.path.join(here, 'src', 'relay.txt')).read().strip()
shim = open(os.path.join(here, 'src', 'shim.js'), encoding='utf-8').read().replace('__RELAY__', relay)
import hashlib  # cache-busting: phones must not keep an old shim.js with a new page
h = h.replace('__SHIMV__', hashlib.sha256(shim.encode('utf-8')).hexdigest()[:10], 1)
open(os.path.join(out, 'index.html'), 'w', encoding='utf-8').write(h)
open(os.path.join(out, 'shim.js'), 'w', encoding='utf-8').write(shim)
open(os.path.join(out, '.nojekyll'), 'w').close()
shutil.copy(os.path.join(here, 'src', 'riyadh-districts.json'), os.path.join(out, 'riyadh-districts.json'))  # official district boundaries (chat + map)
# any wrong address under the site (e.g. a link copied with a trailing comma) goes to the main page
open(os.path.join(out, '404.html'), 'w', encoding='utf-8').write(
    '<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8">'
    '<meta http-equiv="refresh" content="0;url=/power-grid-south/"><title>POWER GRID INTELLIGENCE</title></head>'
    '<body style="background:#090d12;color:#e6edf5;font-family:Tahoma,sans-serif;text-align:center;padding:40px">'
    '<a href="/power-grid-south/" style="color:#2d8cff">فتح POWER GRID INTELLIGENCE</a></body></html>')
print('built', os.path.join(out, 'index.html'), len(h))
