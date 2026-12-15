# موقع جمعية ندى — دليل التشغيل المحلي

> نسخة عاملة من مشروع Flask الموجود في هذا المجلد، تم إعدادها وفق الدليل التقني
> `docs/Guide_installation_NADA.pdf`.

## 0. فتح سريع للمشاركة (بدون تثبيت)

تحتوي هذه الحزمة على **نسخة عرض ثابتة** جاهزة للمشاركة مع الأستاذ أو أعضاء المجموعة:

- افتح الملف **`index.html`** مباشرة بنقرة مزدوجة (الصفحة الرئيسية بالعربية).
- الصفحات الفرنسية في `fr/index.html`، والعربية في `ar/index.html`.
- كل الروابط والصور والشعارات تعمل دون إنترنت (ما عدا خطوط Google).
- النماذج والتسجيل **غير مفعّلة** في النسخة الثابتة، ويظهر شريط تنبيه أعلى الصفحة.
- لتجربة الموقع كاملًا (النماذج، التتبع، لوحة الإدارة) شغّل نسخة Flask أدناه.

## 1. تشغيل الموقع

| الطريقة | الأمر |
|---|---|
| نقر مزدوج | `demarrer_nada.bat` |
| PowerShell | `.\start_nada.ps1` |
| إيقاف الموقع | `arreter_nada.bat` أو `.\stop_nada.ps1` |
| فتح الموقع على الشبكة المحلية | `.\start_nada.ps1 -Lan` |

بعد التشغيل:

- الموقع: **http://127.0.0.1:5000** (يحوّل تلقائيًا إلى `/ar/` أو `/fr/`)
- لوحة الإدارة: **http://127.0.0.1:5000/fr/login**
- البريد: `admin@nada.ma`
- كلمة المرور: `(mot de passe chang?)`

> غيّر كلمة مرور المدير من **حسابي ← إعدادات الحساب ← تغيير كلمة المرور** بعد أول دخول.

## 1.1 المشاركة مع الأستاذ أو المجموعة (رابط عام)

الرابط `http://127.0.0.1:5000` يعمل على هذا الجهاز فقط. للمشاركة مع أشخاص خارج الجهاز:

| الطريقة | الأمر | ملاحظات |
|---|---|---|
| مشاركة عامة (من أي مكان) | `partager_nada.bat` | ينشئ رابط `https://...trycloudflare.com` مؤقتًا |
| إيقاف المشاركة | `arreter_partage.bat` | يوقف النفق ويُبقي الموقع المحلي يعمل |
| مشاركة على نفس شبكة Wi-Fi فقط | `.\start_nada.ps1 -Lan` | الرابط يكون `http://عنوان-الجهاز:5000` |

> الرابط العام المؤقت يتغيّر عند إعادة تشغيل الجهاز أو النفق. للحصول على رابط ثابت
> دائم، يجب نشر الموقع على استضافة (VPS أو Render/Railway) — راجع قسم النشر.
>
> آخر رابط عام مُولَّد (يعمل فقط أثناء تشغيل هذا الجهاز والنفق):
> **https://shopping-pearl-physiology-sail.trycloudflare.com**

> ⚠️ عند تفعيل المشاركة العامة تصبح لوحة الإدارة متاحة على الإنترنت عبر `/fr/login`.
> لا تشارك كلمة مرور المدير، ويُفضّل تغييرها قبل العرض.

## 2. الصور والشعارات

### 2.1 صور الجمعية

استُبدلت الصور التوضيحية المؤقتة بصور الجمعية في `static/img/photos/`:

```
static/img/photos/
├── children.jpg     مشروع كفالة اليتيم
├── students.jpg     مشروع تميز
├── family.jpg       مشروع إسكان الأرامل + صفحة «من نحن»
├── volunteers.jpg   مشروع شباب الخير
├── gallery-1.jpg    معرض الصفحة الرئيسية
├── gallery-2.jpg    معرض الصفحة الرئيسية
└── gallery-3.jpg    معرض الصفحة الرئيسية
```

لِتغيير صورة مشروع، احتفظ بنفس اسم الملف أو عدّل القاموس `PROJECT_PHOTOS` في `app.py`.
النسخ القديمة محفوظة في `sauvegardes/photos_demo_2026-12-06/`.

> 🔒 **موافقة الصور**: لا تنشر صورًا تُظهر وجوه الأسر أو الأطفال عن قرب إلا بموافقة
> مكتوبة من أولياء الأمور. يُفضّل اختيار صور جماعية أو من زوايا بعيدة.

### 2.2 شعارات المشاريع

استُخرجت الشعارات الرسمية من ملف PDF الذي أرسلته الجمعية إلى `static/img/logos/`:

| المشروع | الملف |
|---|---|
| كفالة اليتيم | `yatim.png` |
| تميز | `tamayouz.png` |
| إسكان الأرامل (إيواء) | `iskan-aramil.png` |
| شباب الخير | `chabab-alkhair.png` |

تظهر الشعارات في: بطاقات المشاريع بالصفحة الرئيسية، قائمة المشاريع، صفحة تفاصيل
المشروع، والمشاريع المقترحة أسفل الصفحة. لتغيير شعار، استبدل الملف بنفس الاسم.

### 2.3 معرض الصفحة الرئيسية

حُذفت ملاحظة «صور توضيحية مؤقتة» وأُضيفت ثلاث صور جديدة للمعرض (الصور 5 و6 و7
التي أرسلتها الجمعية). عنوان كل صورة قابل للتعديل من `translations.py`
(`gallery_c1_title` … `gallery_c3_text`).

## 2.4 الاستمارات العامة والتتبع

- **طلب الاستفادة من الخدمات**: `/ar/beneficiaire` أو `/fr/beneficiaire` — بدون حساب،
  ويشمل الفئة المستهدفة والخدمة المطلوبة والحالة الاجتماعية.
- **التطوع والانضمام**: `/ar/join` أو `/fr/join` — بدون حساب، مع اختيار «تطوع» أو «عضوية».
- **تتبع الطلب**: `/ar/suivi` أو `/fr/suivi` — بإدخال رقم التتبع.
- كل طلب يحصل تلقائيًا على رقم تتبع مثل `BEN-2026-XXXXXX` أو `VOL-2026-XXXXXX`.
- تظهر طلبات الاستفادة في لوحة الإدارة: **طلبات الاستفادة**، مع تغيير الحالة
  (جديد / قيد الدراسة / مقبول / مرفوض) وملاحظات داخلية.

## 2.5 بيانات التواصل المعتمدة

| القناة | القيمة |
|---|---|
| الهاتف | `+212 698-885336` (رابط اتصال مباشر `tel:`) |
| فيسبوك | https://www.facebook.com/share/1GqCXe6vyD/ |
| الموقع الجغرافي | https://maps.app.goo.gl/GDrqhMz4dJHpqH2MA |

تظهر هذه البيانات في: تذييل الموقع، صفحة «اتصل بنا»، صفحة «من نحن»، ووسوم
Open Graph / JSON-LD لمحركات البحث. لتغييرها، عدّل القاموس `SITE_CONTACT` في `app.py`.
حُذف رابط «اتصل بنا» من عمود «الروابط» في التذييل، وحُذف «أرسل لنا رسالة» من عمود
«تواصل معنا» كما طُلب — مع الاحتفاظ بصفحة الاتصال في القائمة العلوية.

## 2.6 مكتب الجمعية والمسؤولات عن المشاريع

| الصفة | الاسم |
|---|---|
| الرئيسة | السيدة نادية كرم |
| نائبة الرئيسة | السيدة سناء كرم |
| المسؤولة عن مشروع كفالة اليتيم | السيدة غزلان المراحي |
| المسؤولتان عن مشروع شباب الخير | السيدة ياسمين بناني والسيدة لينة دليل |

تظهر أسماء المكتب في الصفحة الرئيسية وقسم «مكتب الجمعية» بصفحة «من نحن»،
وتظهر أسماء المسؤولات في صفحات تفاصيل المشاريع المعنية (بالعربية والفرنسية).
لتغييرها، عدّل `SITE_OFFICE` و`PROJECT_TEAM` في `app.py`.

## 3. ما تم إعداده

- **Python 3.13.14** داخل بيئة افتراضية جديدة `.venv`.
- **PostgreSQL 16.2** (نسخة محمولة تعمل دون صلاحيات المدير)، والبيانات محفوظة في:
  `%LOCALAPPDATA%\nada_pg\data`
- قاعدة البيانات `nada` والمستخدم `nada_user`، مع تنفيذ:
  `schema.sql` + `seed.sql` + `auth.sql` + `forms.sql` + إنشاء حساب المدير.
- ملف `.env` مهيأ بمفتاح `SECRET_KEY` عشوائي وكلمة مرور قاعدة بيانات.
- تشغيل الموقع عبر **Waitress** (خادم WSGI) وليس خادم التطوير.
- سكربتات بدء/إيقاف/نسخ احتياطي وملف `.gitignore` لحماية `.env`.

## 4. البنية

```
app.py             الصفحات العامة والتشغيل
auth.py            التسجيل، الدخول، الفضاء الشخصي
admin.py           لوحة الإدارة
db.py              اتصال PostgreSQL
translations.py    نصوص الواجهة بالعربية والفرنسية
init_db.py         إنشاء/ترقية قاعدة البيانات
database/          schema.sql · seed.sql · auth.sql · forms.sql
templates/         قوالب Jinja
static/            CSS · JS · الشعارات
docs/              دليل التثبيت PDF
```

## 5. الحسابات والصلاحيات

- **الزوار**: إرسال طلب استفادة أو طلب تطوع/انضمام **بدون حساب**، وتتبع الطلب برقم التتبع.
- **مستخدم مسجل** (اختياري): فضاء شخصي للرسائل والطلبات المرتبطة بحسابه.
- **مدير**: الرد على الرسائل، إدارة طلبات الاستفادة والمتطوعين والمستخدمين والمشاريع.

إنشاء أو إصلاح حساب مدير:

```powershell
.\.venv\Scripts\flask --app app create-admin
```

## 6. النسخ الاحتياطي

```powershell
.\sauvegarder_nada.ps1
```

تُحفظ النسخة في `sauvegardes\nada_YYYY-MM-DD_HH-mm.dump`.

الاستعادة (تُعيد بناء قاعدة البيانات من نسخة):

```powershell
$pg = "$env:LOCALAPPDATA\nada_pg\pgserver\pgserver\pginstall\bin"
& "$pg\pg_restore.exe" -h 127.0.0.1 -p 5432 -U nada_user -d nada --clean --if-exists "sauvegardes\nada_XXXX.dump"
```

## 7. السجلات والتشخيص

| الملف | المحتوى |
|---|---|
| `nada-server.log` | سجل خادم الويب |
| `nada-server.err.log` | أخطاء خادم الويب |
| `%LOCALAPPDATA%\nada_pg\server.log` | سجل PostgreSQL |

أوامر مفيدة:

```powershell
# حالة قاعدة البيانات
& "$env:LOCALAPPDATA\nada_pg\pgserver\pgserver\pginstall\bin\pg_isready.exe" -h 127.0.0.1 -p 5432

# إعادة تهيئة قاعدة البيانات (تحذف كل البيانات)
.\.venv\Scripts\python.exe init_db.py

# ترقية بدون حذف البيانات
.\.venv\Scripts\python.exe init_db.py --migrate
```

## 8. ملاحظات الأمان قبل النشر على الإنترنت

هذه النسخة مخصصة للاستخدام المحلي/الشبكة المحلية. قبل فتحها للعموم:

1. غيّر كلمة مرور المدير وكلمة مرور قاعدة البيانات في `.env`.
2. شغّل الموقع خلف خادم HTTPS (Nginx/IIS + شهادة Let's Encrypt) وليس مباشرة.
3. فعّل جدار الحماية وافتح المنفذ المطلوب فقط.
4. جدول النسخ الاحتياطي الدوري واحفظ النسخ خارج الجهاز.
5. لا تشارك `.env` ولا ترفعه إلى Git.

## 9. اختبارات تم تنفيذها

- الصفحات العربية (RTL) والفرنسية (LTR): الرئيسية، من نحن، المشاريع، تفاصيل مشروع، الأنشطة، الاتصال، تسجيل الدخول، التسجيل.
- تسجيل مستخدم جديد، إرسال رسالة اتصال، الرد عليها من الإدارة وحذفها.
- استمارة طلب الاستفادة (بدون حساب)، التحقق من إلزامية الموافقة، وتتبع الطلب برقمه.
- استمارة التطوع/الانضمام (بدون حساب)، وتتبع الطلب برقمه.
- لوحة الإدارة: طلبات الاستفادة (الحالة والملاحظات)، الرسائل، المتطوعون، المستخدمون، المشاريع.
- التأكد من تحميل الصور والخطوط وعدم وجود أخطاء JavaScript أو تجاوز أفقي.

## 10. النشر على استضافة دائمة (رابط ثابت)

استضافة **Hostinger المشتركة (Shared Hosting)** لا تشغّل Python/Flask ولا PostgreSQL؛
لذلك لا يمكن رفع هذا المشروع عليها كما هو. الخيارات المناسبة:

| الخيار | التكلفة | الملاحظات |
|---|---|---|
| **Render** (موصى به للتجربة) | مجاني/مدفوع | PostgreSQL مُدار + HTTPS تلقائي؛ الخطة المجانية تنام بعد خمول وتنتهي قاعدة البيانات المجانية بعد 90 يومًا |
| **Railway** | مدفوع حسب الاستهلاك | نشر سريع من GitHub + PostgreSQL |
| **PythonAnywhere** | مجاني/مدفوع | Flask + MySQL (يحتاج تحويل بسيط من PostgreSQL) |
| **Hostinger VPS** | مدفوع شهريًا | تحكم كامل: Python + PostgreSQL + Nginx + Let's Encrypt |

### 10.1 Render في خطوات

1. ارفع المشروع إلى مستودع GitHub **بدون** `.env` و`.venv` و`sauvegardes`.
2. في Render: **New → Blueprint** واختر المستودع (ملف `render.yaml` جاهز).
3. بعد إنشاء الخدمة، افتح **Shell** ونفّذ مرة واحدة لتهيئة قاعدة البيانات:
   ```bash
   python init_db.py --yes
   ```
   (يُنشئ الجداول والبيانات الأولية وحساب المدير من `ADMIN_EMAIL`/`ADMIN_PASSWORD`).
4. غيّر كلمة مرور المدير بعد أول دخول، وتأكد من المتغيرات:
   `SECRET_KEY`, `TRUST_PROXY=1`, `COOKIE_SECURE=1`, `DATABASE_URL`.

الملفات الجاهزة للنشر: `wsgi.py`, `Procfile`, `gunicorn.conf.py`, `render.yaml`,
`runtime.txt`, `.env.example`. التشغيل محليًا يبقى عبر Waitress دون تغيير.

### 10.2 VPS (Hostinger)

```bash
sudo apt update && sudo apt install -y python3-venv postgresql nginx
# أنشئ قاعدة ومستخدمًا، ثم:
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
cp .env.example .env   # عدّل القيم
.venv/bin/python init_db.py --yes
.venv/bin/gunicorn wsgi:app --config gunicorn.conf.py
```
ثم اضبط Nginx كوكيل عكسي نحو `127.0.0.1:8000` وفعّل شهادة Let's Encrypt.

## 11. اقتراحات أسماء النطاق (Hostinger)

عند شراء النطاق من Hostinger، تحقق من توفره (الأسعار تتغيّر):

| النطاق | لماذا |
|---|---|
| `nada-association.ma` | واضح ومباشر، امتداد مغربي |
| `associationnada.ma` | اسم الجمعية كاملًا |
| `nadafamille.ma` | يجمع «ندى» و«الأسرة» |
| `nada-solidarite.ma` | يوحي بالعمل التضامني |
| `nada.ma` | الأقصر والأقوى إن كان متاحًا |
| `fondation-nada.org` | بديل دولي بصيغة `.org` |

> نصيحة: احجز `.ma` من مزوّد معتمد للمغرب، واربطه بـ Render/VPS عبر سجلات DNS
> (`A` للخادم أو `CNAME` لـ Render) ثم فعّل HTTPS التلقائي.

## 12. ملفات التسليم

- **حزمة ZIP**: `C:\Users\J.P.M\Downloads\Nada\Nada_site_2026-12-07.zip` (حوالي 4 MB)
  تحتوي على الموقع كاملًا (الكود، القوالب، الصور، الشعارات، ملفات النشر والدليل)
  **زد على ذلك نسخة العرض الثابتة** (`index.html` + `ar/` + `fr/`) للفتح المباشر،
  **دون** `.env` و`.venv` والنسخ الاحتياطية وسجلات التشغيل.
- بعد فك الضغط محليًا: أنشئ `.env` من `.env.example`، ثم:
  ```powershell
  py -m venv .venv
  .\.venv\Scripts\pip install -r requirements.txt
  .\.venv\Scripts\python init_db.py --migrate
  .\start_nada.ps1
  ```
  (قاعدة البيانات المحلية PostgreSQL يجب أن تكون مثبتة أو استخدم `DATABASE_URL`.)
- للعرض السريع دون تثبيت: استعمل الرابط العام المؤقت أعلاه ما دام الجهاز والنفق يعملان.

---

# Association NADA — site local

Site Flask bilingue (arabe/français) prêt à l'emploi, installé selon le guide PDF fourni.

- **URL** : http://127.0.0.1:5000
- **Admin** : `admin@nada.ma` / (mot de passe chang?)
- **Démarrer** : double-clic sur `demarrer_nada.bat` (ou `.\start_nada.ps1`)
- **Arrêter** : `arreter_nada.bat` (ou `.\stop_nada.ps1`)
- **Réseau local** : `.\start_nada.ps1 -Lan`
- **Sauvegarde** : `.\sauvegarder_nada.ps1` → dossier `sauvegardes/`

PostgreSQL 16.2 portable est utilisé pour éviter les droits administrateur ; les données
restent dans `%LOCALAPPDATA%\nada_pg\data`. Le serveur web tourne avec Waitress.

Les photos réelles et les logos officiels des projets (extraits du PDF) sont installés.
La photo de « kafala al-yatim » et celle de « tamayouz » ont été corrigées/échangées.
Les coordonnées (téléphone, Facebook, Google Maps) sont affichées dans le pied de page,
la page Contact, la page À propos et les métadonnées SEO. Les fichiers de déploiement
(`wsgi.py`, `Procfile`, `gunicorn.conf.py`, `render.yaml`, `.env.example`) sont prêts
pour Render/Railway/VPS — voir les sections 10 et 11 du guide arabe ci-dessus.
