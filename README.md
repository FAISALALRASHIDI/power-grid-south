# POWER GRID INTELLIGENCE — الموقع

نظام أعطال الشبكة الكهربائية (الجنوب) كموقع مستقل، مبني على Firebase (تسجيل الدخول + قاعدة البيانات) ومنشور على GitHub Pages.

- `src/power-grid-intelligence.html` — كود البرنامج نفسه (نفس نسخة Claude). هو المصدر الوحيد.
- `src/shim.js` — طبقة الربط: تعطي البرنامج نفس واجهة Claude لكن فوق Firebase وGoogle Drive، مع شاشة الدخول وإدارة الموظفين.
- `src/firestore.rules` — صلاحيات قاعدة البيانات (منشورة في Firebase).
- `build.py` — يبني الموقع في `docs/`: `python3 build.py src/power-grid-intelligence.html docs`
- `docs/` — الموقع المنشور (GitHub Pages ← main ← /docs).
- `test/` — اختبار كامل للموقع في متصفح حقيقي مع Firebase وهمي.

لا توجد أي بيانات في هذا المستودع: الأعطال والمقاولون ودليل محطات GIS كلها في Firebase ومحمية بتسجيل الدخول.

عند تعديل البرنامج: عدّل `src/power-grid-intelligence.html` ثم شغّل `build.py` ثم ادفع التغييرات.
