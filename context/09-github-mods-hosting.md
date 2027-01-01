# 09 — استضافة ملفات المودات في مستودع GitHub (مشروطة ببوابة الرخصة)

> هذا الملف ينفّذ القاعدة الأهم في المنظومة: **ملف المود يُستضاف في مستودعنا الخاص فقط عندما تسمح رخصته الموثقة بإعادة النشر**. نجاح البوابة → تحميل ورفع ورابط GitHub مباشر. فشلها → رابط خارجي رسمي + توثيق الحالة. لا منطقة رمادية.

## 1) المستودع ونظامه

المستودع: `gpdosss-crypto/All-modetaris-mods` — كتالوج مودات ماين كرافت موثّقة (حالياً Bedrock، والبنية نفسها تصلح لملفات Java).

سياسته الرسمية (من README الخاص به): يستضيف **فقط** المودات ذات رخصة موثّقة (MIT أو ما يعادلها) تسمح صراحةً بإعادة التوزيع والاستخدام التجاري. أي مود بلا رخصة لا يُرفع ملفه أبداً — يُدرج كرابط خارجي بانتظار إذن المطوّر.

## 2) بنية المستودع (اتبعها حرفياً)

```
All-modetaris-mods/
├── README.md                  ← فهرس الكتالوج (جدول المودات الموثقة + جدول بانتظار الإذن)
├── data/mods.json             ← قاعدة البيانات (verified_mods + pending_permission)
├── scripts/publish-mods.sh    ← سكربت أتمتة النسخ والنشر (مرجع — اقرأه)
└── mods/<slug>/               ← مجلد خاص لكل مود
    ├── README.md              ← وصف المود فعلياً + المطوّر + روابطه + التثبيت (عربي/إنجليزي)
    ├── LICENSE                ← نص الرخصة الكامل من المصدر (إلزامي مع كل نسخة موزّعة — شرط MIT)
    ├── info.json              ← البيانات الوصفية القابلة للقراءة آلياً
    └── <Name>-v<X.Y.Z>.mcaddon ← ملف المود الثنائي (أو .mcpack / .jar)
```

## 3) سير الاستضافة خطوة بخطوة (عند نجاح بوابة الرخصة)

### الخطوة 1: تحميل الملف الرسمي الأصلي

- من Modrinth: الملف الأساسي (`"primary": true`) من endpoint‏ `/version`.
- من GitHub: رابط أصل الإصدار (Release Asset) الرسمي.
- احتفظ باسم الملف الرسمي كما هو مع رقم الإصدار: `Canopy-v1.6.4.mcaddon`.
- **الحجم**: GitHub يحجب الملفات فوق 100MB (المودات عادة KB إلى بضعة MB). لو تجاوز الملف 100MB: لا ترفعه في المستودع — اجعل الزر يوجه للصفحة الرسمية وأبلغ المالك.
- **قاعدة ذهبية**: الملف يُرفع كما أنزله المطوّر — لا تعديل، لا إعادة ضغط، لا إعادة حزم.

### الخطوة 2: جهّز محتويات مجلد المود

1. **الملف الثنائي** بالاسم الرسمي.
2. **LICENSE**: انسخ نص الرخصة الكامل من مستودع المطوّر — شرط قانوني في MIT نفسه (إبقاء الإشعار مع كل نسخة موزّعة).
3. **README.md ثنائي اللغة** (عربي/إنجليزي): ماذا يفعل المود فعلياً، المطوّر وروابطه الرسمية، خطوات التثبيت، رابط المصدر الرسمي.
4. **info.json** بالمخطط أدناه.

### الخطوة 3: مخطط info.json (اتبع حقول الكتالوج الحرفية)

مخطط مجرّب من مجلد Canopy — املأه ببيانات بحثك الموثقة:

```json
{
  "slug": "canopy",
  "name": "Canopy",
  "version": "v1.6.4",
  "category": "Technical / Utilities",
  "size": "567 KB",
  "size_bytes": 580356,
  "file": "Canopy-v1.6.4.mcaddon",
  "description": "...",
  "description_ar": "...",
  "creator_name": "ForestOfLight",
  "creator_profile_url": "https://github.com/ForestOfLight",
  "page_url": "https://github.com/ForestOfLight/Canopy",
  "upstream_download_url": "https://github.com/.../Canopy-v1.6.4.mcaddon",
  "primary_image_url": "...",
  "image_urls": ["..."],
  "creator_social_media": {"github": "...", "youtube": "..."},
  "creator_other_mods": {},
  "target_game_version": "1.26.50+ (tested 26.70)",
  "badge_type": "verified",
  "is_featured": false,
  "is_popular": false,
  "is_free_addon": true,
  "source_db": "github",
  "source_id": "ForestOfLight/Canopy",
  "license": "MIT",
  "redistribution_allowed": true,
  "commercial_use_allowed": true,
  "verification": "License text read directly from the upstream repository LICENSE file (MIT).",
  "mirror_url_future": "https://raw.githubusercontent.com/gpdosss-crypto/All-modetaris-mods/main/mods/canopy/Canopy-v1.6.4.mcaddon"
}
```

قواعد الحقول: `verification` يوثق أين ومتى قرأت نص الرخصة. `redistribution_allowed` و`commercial_use_allowed` لا تكونان `true` إلا بعد قراءة فعلية للنص. `upstream_download_url` يبقى محفوظاً للعودة للمصدر عند كل تحديث.

### الخطوة 4: حدّث data/mods.json

- **مود جديد مسموح**: أضف كائناً كاملاً إلى مصفوفة `verified_mods` بنفس بنية الكائنات الموجودة (انسخ حقول Canopy حرفياً) مع:
  - `download_url` = الرابط الخام (الخطوة 6)
  - `is_active: true`, `is_verified: true`, `verification_status: "verified"`, `badge_type: "verified"`, `is_external_link: false`
- **مود فشلت بوابته**: أضف إلى `pending_permission` مع `is_active: false`, `is_external_link: true`, و`verification_note` بالإنجليزية يشرح سبب الرفض بدقة.

مثالان حقيقيان من الكتالوج — حاكِ أسلوبهما حرفياً:
- توثيق مقبول (Canopy): `License text read directly from the upstream repository LICENSE file (MIT).`
- توثيق مرفوض (The Sky Predator): `NO PERMISSION FOUND: published on CurseForge only (2026-12-29). License field unreadable (Cloudflare-protected page). No redistribution statement anywhere. Uploading the file here would violate copyright — kept as external link only. Ask the author for written permission first.`

### الخطوة 5: حدّث README.md الرئيسي للمستودع

أضف صفاً في جدول المودات الموثقة (أو جدول "بانتظار إذن المطوّرين" للمرفوضة) بنفس الأعمدة: # | المود | الوصف | المطوّر | الرخصة | الحجم | التحميل المباشر.

### الخطوة 6: الرابط المباشر واختباره

```
https://raw.githubusercontent.com/gpdosss-crypto/All-modetaris-mods/main/mods/{slug}/{filename}
```

اختبره قبل أي استخدام:

```bash
curl -sI "{الرابط-الخام}" --max-time 20 | head -1
# المتوقع: HTTP/2 200
```

ثم اختصره عبر cuty.io (ملف 07) واستخدم الرابط المختصر في زر المقال.

## 4) طريقة الرفع التقنية (اختر ما يتوفر لديك)

أ) **أدوات GitHub المتصلة (MCP)**: الملفات النصية (README, LICENSE, info.json، وتحديث mods.json) عبر إنشاء/تحديث ملف — للتحديث مرّر `sha` للملف الموجود. ولعدة ملفات نصية في commit واحد استخدم push_files.

ب) **REST API للملف الثنائي** (curl مع base64 — مناسب لأحجام المودات المعتادة):

```bash
base64 -w0 "mods/{slug}/{filename}" > /tmp/b64.txt
curl -X PUT \
  -H "Authorization: token {GITHUB_TOKEN}" \
  -H "Accept: application/vnd.github+json" \
  https://api.github.com/repos/gpdosss-crypto/All-modetaris-mods/contents/mods/{slug}/{filename} \
  -d "{\"message\":\"Add {filename} (MIT, licensed for redistribution)\",\"branch\":\"main\",\"content\":\"$(cat /tmp/b64.txt)\"}"
```

ج) **git سطر الأوامر**: clone → انسخ الملفات → commit → push (نفس منطق `scripts/publish-mods.sh` الموجود في المستودع).

بعد كل رفع: تأكد أن الرابط الخام يعيد 200 قبل استخدامه في أي مكان.

## 5) التحديث لإصدار أحدث

1. حمّل الإصدار الجديد من مصدره الرسمي و**أعد قراءة LICENSE** — الرخصة قد تتغير بين الإصدارات.
2. ارفع الملف الجديد (اسمه يحمل الإصدار الجديد → رابط خام جديد).
3. حدّث `info.json`: `version`, `file`, `size`, `size_bytes`, `upstream_download_url`, `mirror_url_future`.
4. حدّث `download_url` في `data/mods.json` وصف الجدول في README الرئيسي.
5. احذف ملف الإصدار القديم من المجلد (لإبقاء المستودع خفيفاً).
6. **أنشئ رابطاً مختصراً جديداً** للرابط الخام الجديد وحدّث زر المقال — روابط cuty ثابتة لا تتغير، لذا كل إصدار جديد = رابط خام جديد = رابط مختصر جديد.
7. حدّث المقال نفسه: رقم الإصدار، تاريخ آخر تحديث، والميزات الجديدة من changelog الرسمي.

## 6) عند فشل البوابة (الرخصة لا تسمح)

1. لا تحمّل الملف ولا ترفع شيئاً.
2. وثّق في `pending_permission` (الخطوة 4 أعلاه) + صف في جدول "بانتظار الإذن" في README الرئيسي.
3. زر تحميل المقال → رابط الصفحة الرسمية مختصراً عبر cuty.io.
4. في ملاحظات التسليم: اقترح على المالك مراسلة المطوّر عبر قنواته الموثقة (`creator_social_media`) لطلب **إذن كتابي صريح بإعادة النشر والاستخدام التجاري معاً** — الموقع مربح بإعلانات أدسنس، فالإذن بلا ذكر تجاري لا يكفي.
5. عند الحصول على إذن موثق: نفّذ سير الاستضافة كاملاً، وأرفق نص الإذن في مجلد المود (ملف PERMISSION أو قسم في README) وحدّث `verification`.

## 7) محظورات هذا الملف

- رفع أي ملف قبل توثيق قراءة نص الرخصة فعلياً من المصدر.
- تعديل ملف المود أو إعادة حزمه أو "تحسينه" قبل الرفع.
- رفع ملف من مصدر غير رسمي (نسخ معاد رفعها على مواقع الملفات) حتى لو كانت الرخصة متساهلة — المصدر دائماً الإصدار الرسمي للمطوّر.
- استضافة ملف يتجاوز 100MB في المستودع.
- اعتبار غياب ذكر الرخصة "سماحاً" — الغياب يعني كل الحقوق محفوظة.
