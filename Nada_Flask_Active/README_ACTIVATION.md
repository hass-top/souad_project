# نسخة Flask المفعلة — NADA

هذه النسخة **مفعّلة**: النماذج العامة، تتبع الطلبات، ولوحة الإدارة تعمل بعد تشغيل
Flask مع قاعدة PostgreSQL.

## التشغيل المحلي (Windows)

1. فك ضغط الملف.
2. أنشئ البيئة الافتراضية وثبّت المتطلبات:
   ```powershell
   py -m venv .venv
   .\.venv\Scripts\pip install -r requirements.txt
   ```
3. انسخ `.env.example` إلى `.env` وعدّل:
   - `SECRET_KEY` (قيمة طويلة عشوائية)
   - `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER`, `DB_PASSWORD`
   - `ADMIN_EMAIL`, `ADMIN_PASSWORD`
4. هيّئ قاعدة البيانات مرة واحدة:
   ```powershell
   .\.venv\Scripts\python init_db.py --yes
   ```
5. شغّل الموقع:
   ```powershell
   .\start_nada.ps1
   ```
   أو يدويًا:
   ```powershell
   .\.venv\Scripts\waitress-serve --listen=127.0.0.1:5000 app:app
   ```

- الموقع: `http://127.0.0.1:5000`
- الإدارة: `http://127.0.0.1:5000/fr/login`

## النشر الدائم

- **Render**: استخدم `render.yaml`، ثم نفّذ `python init_db.py --yes` من Shell.
- **VPS**: Gunicorn + Nginx + PostgreSQL، راجع `README_NADA.md` القسم 10.
- **Cloudflare Pages**: لا يشغّل Flask. هذه النسخة لا تعمل برفعها إلى Pages.
  Cloudflare Workers يدعم Flask لكنه يحتاج `wrangler` وPostgreSQL مستضافة وHyperdrive.

## ملاحظات

- لا تشارك `.env` ولا كلمة مرور المدير.
- الصور تخص أسرًا وأطفالًا؛ لا تنشرها إلا بموافقة أولياء الأمور.
