# 06 — قالب المقال + كتلة الصورة وزر التحميل الأزرق

> هذا هو الهيكل الإلزامي لمقال المود الواحد. **اللون الأزرق هو لون الموقع الأساسي** — كل الأزرار والصناديق في القوالب أدناه زرقاء. الالتزام بالبنية لا يعني نسخها حرفياً كل مرة — نوّع الصياغة والترتيب الجزئي بين المقالات (ملف 03)، لكن **الصورة وزر التحميل في الأعلى إلزاميان دائماً ولا يتحركان**.

## 1) الهيكل الكامل (1200-2000 كلمة)

```
[1]  شارة آخر تحديث + وقت القراءة + الكاتب
[2]  صورة المود الرئيسية البارزة + زر التحميل الأزرق الكبير تحتها مباشرة  ← إلزامي في القمة
[3]  جدول المعلومات السريعة
[4]  صندوق الخلاصة السريعة (3-4 نقاط)
[5]  فهرس المحتويات (روابط قفزة)
[6]  المقدمة (80-120 كلمة، الكلمة المفتاحية في أول سطرين)
[7]  ما هو مود {Name}؟ (فقرة تعريف 40-55 كلمة للمقتطف + تكملة طبيعية)
[8]  ماذا يضيف المود فعلياً؟ (الميزات موثقة المصدر، شرح عملي لا قائمة جافة)
[9]  شاهد المود بالحركة (فيديو رسمي — إن وجد، وإلا احذف القسم كلياً)
[10] مود {Name} مقابل البدائل (جدول مقارنة — إن وُجدت بدائل فعلية من بحثك)
[11] التحميل والتركيب خطوة بخطوة (حسب المنصة واللودر، <ol> مرقمة، المتطلبات أولاً)
[12] التوافق والمتطلبات (الإصدارات، اللودرات/الخيارات التجريبية، التبعيات)
[13] إعدادات ونصائح (من الوثائق الحقيقية للمود)
[14] الإيجابيات والسلبيات (صندوق منسق — السلبيات إلزامية)
[15] أسئلة شائعة (3-5 أسئلة حقيقية من المجتمع بإجابات موثقة)
[16] الخلاصة والتوصية (قرار واضح + زر تحميل ثانٍ)
[17] مودات ذات صلة (3 روابط داخلية)
```

الأقسام 9 و10 اختيارية بشرط واحد: لا تُدرَج إلا بمحتوى حقيقي من بحثك (فيديو رسمي موجود فعلاً / بدائل حقيقية موثقة). حذف القسم أفضل ألف مرة من حشوه.

## 2) شارة آخر تحديث + وقت القراءة (أعلى المقال)

```html
<p style="max-width:720px;margin:0 auto 12px;font-size:13.5px;color:#64748b;direction:rtl;">
  🔄 آخر تحديث: <strong>{التاريخ}</strong> — الإصدار الحالي <strong>{X.Y.Z}</strong>
  &nbsp;|&nbsp; ⏱ وقت القراءة: ~{N} دقيقة
</p>
```

التاريخ والوقت صادقان دائماً — تحديث التاريخ بلا تغيير حقيقي ممنوع (ملف 04).

## 3) كتلة الصورة + زر التحميل الأزرق (أهم جزء في القالب)

**المواضع**: أعلى المقال مباشرة — فوق الطية، يراها الزائر دون تمرير. ضع الكتلة في **وضع HTML** بمحرر Blogger.

### النسخة أ — رخصة تسمح بالاستضافة (زر "تحميل مباشر" → رابط ملف GitHub الخام المختصر)

```html
<!-- ═══ كتلة: صورة المود + زر التحميل الأزرق ═══ -->
<figure style="margin:0 auto 16px;max-width:720px;text-align:center;">
  <img src="{رابط-صورة-المود-المرفوعة-على-موقعك}"
       alt="شعار مود {Name} لماين كرافت"
       width="720" height="360"
       style="width:100%;height:auto;border-radius:14px;border:1px solid #cbd5e1;box-shadow:0 6px 24px rgba(30,64,175,.18);display:block;"/>
  <figcaption style="font-size:13px;color:#888;margin-top:8px;direction:rtl;">
    الصورة من صفحة المود الرسمية على {Modrinth/CurseForge/GitHub}
  </figcaption>
</figure>

<div style="text-align:center;margin:18px auto 8px;max-width:720px;">
  <a href="{رابط-cuty-المختصر-للملف-الخام}"
     rel="nofollow sponsored noopener"
     target="_blank"
     style="display:inline-block;background:linear-gradient(180deg,#3b82f6,#1d4ed8);
            color:#fff;text-decoration:none;font-weight:800;font-size:22px;
            padding:18px 46px;border-radius:12px;
            box-shadow:0 4px 0 #1e40af, 0 10px 26px rgba(59,130,246,.45);
            direction:rtl;line-height:1.5;">
    ⬇ تحميل مود {Name} مباشرة — الإصدار {X.Y.Z}
    <span style="display:block;font-size:14px;font-weight:600;opacity:.92;margin-top:2px;">
      رابط مباشر من مستودعنا على GitHub — رخصة {MIT} — {الحجم}
    </span>
  </a>
  <p style="font-size:13px;color:#777;margin-top:10px;direction:rtl;">
    التحميل مجاني. الملف الأصلي من المطوّر دون أي تعديل، مستضاف في مستودع موقعنا الرسمي على GitHub.
  </p>
</div>
<!-- ═══ نهاية الكتلة ═══ -->
```

### النسخة ب — الرخصة لا تسمح (زر "الصفحة الرسمية" → رابط الصفحة الرسمية المختصر)

```html
<div style="text-align:center;margin:18px auto 8px;max-width:720px;">
  <a href="{رابط-cuty-المختصر-للصفحة-الرسمية}"
     rel="nofollow sponsored noopener"
     target="_blank"
     style="display:inline-block;background:linear-gradient(180deg,#3b82f6,#1d4ed8);
            color:#fff;text-decoration:none;font-weight:800;font-size:22px;
            padding:18px 46px;border-radius:12px;
            box-shadow:0 4px 0 #1e40af, 0 10px 26px rgba(59,130,246,.45);
            direction:rtl;line-height:1.5;">
    ⬇ تحميل مود {Name} من الصفحة الرسمية
    <span style="display:block;font-size:14px;font-weight:600;opacity:.92;margin-top:2px;">
      {اللودرات أو المنصة} — آخر إصدار: {رقم} لماين كرافت {إصدار اللعبة}
    </span>
  </a>
  <p style="font-size:13px;color:#777;margin-top:10px;direction:rtl;">
    التحميل مجاني وينقلك إلى صفحة المود الرسمية على {اسم المنصة}.
  </p>
</div>
```

**قواعد الزر إلزامية**:
1. **أزرق** — التدرج `#3b82f6 → #1d4ed8` مع ظل `#1e40af` (هوية الموقع). لا تغيّر اللون بين المقالات.
2. كبير وواضح: نص 22px، حشوة مريحة للمس على الجوال.
3. النص صادق حرفياً ويطابق نوع الرابط: "مباشرة" فقط عندما يكون فعلاً ملف مستودعنا، "الصفحة الرسمية" للرابط الخارجي.
4. `rel="nofollow sponsored noopener"` + `target="_blank"` دائماً.
5. السطر الصغير تحت النص يعرض **بيانات حقيقية من ملف 01** (الإصدار/الرخصة/الحجم أو اللودر/الإصدار) — لا تتركه ثابتاً بين المقالات.
6. لا تضع أي إعلان أدسنس ملاصقاً للزر أو فوقه مباشرة (مسافة تنفس ~300px — أوصِ المالك بضبط الموضع).
7. لا أزرار وهمية إضافية ولا "تحميل بديل" — زر رئيسي واحد في القمة + زر ثانٍ في الخاتمة بنفس الرابط.
8. زر الخاتمة (نسخة أصغر، نفس الرابط واللون):

```html
<a href="{رابط-cuty-المختصر}" rel="nofollow sponsored noopener" target="_blank"
   style="display:inline-block;background:linear-gradient(180deg,#3b82f6,#1d4ed8);color:#fff;
          text-decoration:none;font-weight:800;font-size:18px;padding:13px 34px;
          border-radius:10px;box-shadow:0 3px 0 #1e40af;direction:rtl;">
  ⬇ حمّل مود {Name} الآن{ — الإصدار X.Y.Z أو (من الصفحة الرسمية)}
</a>
```

## 4) جدول المعلومات السريعة

يوضع أسفل الزر مباشرة، ببيانات ملف 01 فقط:

```html
<table style="width:100%;border-collapse:collapse;max-width:720px;margin:14px auto;font-size:15px;direction:rtl;">
  <tbody>
    <tr><td style="padding:8px 12px;border:1px solid #bfdbfe;background:#eff6ff;"><strong>اسم المود</strong></td><td style="padding:8px 12px;border:1px solid #bfdbfe;">{Name}</td></tr>
    <tr><td style="padding:8px 12px;border:1px solid #bfdbfe;background:#eff6ff;"><strong>المطوّر</strong></td><td style="padding:8px 12px;border:1px solid #bfdbfe;">{اسم/فريق}</td></tr>
    <tr><td style="padding:8px 12px;border:1px solid #bfdbfe;background:#eff6ff;"><strong>المنصة</strong></td><td style="padding:8px 12px;border:1px solid #bfdbfe;">{Java Edition / Bedrock Edition}</td></tr>
    <tr><td style="padding:8px 12px;border:1px solid #bfdbfe;background:#eff6ff;"><strong>{اللودرات / الخيارات التجريبية}</strong></td><td style="padding:8px 12px;border:1px solid #bfdbfe;">{...}</td></tr>
    <tr><td style="padding:8px 12px;border:1px solid #bfdbfe;background:#eff6ff;"><strong>آخر إصدار</strong></td><td style="padding:8px 12px;border:1px solid #bfdbfe;">{رقم} لإصدار {إصدار اللعبة} — بتاريخ {تاريخ}</td></tr>
    <tr><td style="padding:8px 12px;border:1px solid #bfdbfe;background:#eff6ff;"><strong>التحميلات</strong></td><td style="padding:8px 12px;border:1px solid #bfdbfe;">{الرقم التقريبي} (حسب {المنصة} حتى {تاريخ الفحص})</td></tr>
    <tr><td style="padding:8px 12px;border:1px solid #bfdbfe;background:#eff6ff;"><strong>الرخصة</strong></td><td style="padding:8px 12px;border:1px solid #bfdbfe;">{MIT/...}{ + إعادة نشر مسموحة ✅ / غير مسموحة — تحميل من المصدر الرسمي}</td></tr>
    <tr><td style="padding:8px 12px;border:1px solid #bfdbfe;background:#eff6ff;"><strong>المصدر الرسمي</strong></td><td style="padding:8px 12px;border:1px solid #bfdbfe;"><a href="{الرابط الأصلي}" rel="nofollow noopener" target="_blank">{المنصة}</a></td></tr>
  </tbody>
</table>
```

## 5) صندوق الخلاصة السريعة (يستهدف المقتطفات المميزة)

```html
<div style="max-width:720px;margin:14px auto;padding:14px 18px;border-right:4px solid #1d4ed8;background:#eff6ff;border-radius:8px;direction:rtl;">
  <p style="margin:0 0 6px;font-weight:800;color:#1e40af;">⚡ الخلاصة السريعة</p>
  <ul style="margin:0;padding-right:18px;line-height:1.9;">
    <li>{نقطة 1: ماذا يفعل المود بجملة واحدة}</li>
    <li>{نقطة 2: لمن يناسب}</li>
    <li>{نقطة 3: الإصدار والتوافق الحالي}</li>
    <li>{نقطة 4: ملاحظة مهمة من قسم السلبيات}</li>
  </ul>
</div>
```

## 6) فهرس المحتويات (روابط قفزة)

```html
<nav style="max-width:720px;margin:22px auto;padding:14px 20px;border:1px solid #bfdbfe;border-radius:12px;background:#f8fafc;direction:rtl;">
  <p style="margin:0 0 8px;font-weight:800;color:#1e40af;">📑 محتويات المقال</p>
  <ol style="margin:0;padding-right:20px;line-height:2;">
    <li><a href="#what">ما هو مود {Name}؟</a></li>
    <li><a href="#features">ماذا يضيف المود فعلياً؟</a></li>
    <li><a href="#video">شاهد المود بالحركة</a></li>
    <li><a href="#vs">مود {Name} مقابل البدائل</a></li>
    <li><a href="#install">التحميل والتركيب خطوة بخطوة</a></li>
    <li><a href="#compat">التوافق والمتطلبات</a></li>
    <li><a href="#proscons">الإيجابيات والسلبيات</a></li>
    <li><a href="#faq">أسئلة شائعة</a></li>
  </ol>
</nav>
```

**شرط التشغيل**: أضف `id` مطابقاً لكل H2 في وضع HTML بالمحرر: `<h2 id="install">التحميل والتركيب خطوة بخطوة</h2>` — واحذف من الفهرس أي قسم حذفته من المقال.

## 7) قسم الفيديو (إن وُجد فيديو رسمي فقط)

من بحثك (قناة المطوّر الرسمية من `creator_social_media` أو صفحة المود). **ممنوع** فيديو عشوائي أو مقطع لقناة أخرى دون موثوقية:

```html
<figure style="max-width:720px;margin:18px auto;">
  <div style="position:relative;padding-top:56.25%;border-radius:12px;overflow:hidden;">
    <iframe src="https://www.youtube-nocookie.com/embed/{VIDEO_ID}"
            style="position:absolute;top:0;left:0;width:100%;height:100%;border:0;"
            title="فيديو مود {Name}" loading="lazy" allowfullscreen></iframe>
  </div>
  <figcaption style="font-size:13px;color:#888;margin-top:8px;text-align:center;">الفيديو من قناة المطوّر الرسمية</figcaption>
</figure>
```

## 8) صندوق الإيجابيات والسلبيات

```html
<div style="display:flex;gap:14px;flex-wrap:wrap;max-width:720px;margin:16px auto;direction:rtl;">
  <div style="flex:1;min-width:260px;border:1px solid #93c5fd;background:#eff6ff;border-radius:12px;padding:14px 18px;">
    <p style="margin:0 0 8px;font-weight:800;color:#1e40af;">✅ الإيجابيات</p>
    <ul style="margin:0;padding-right:18px;line-height:1.9;">
      <li>...</li>
    </ul>
  </div>
  <div style="flex:1;min-width:260px;border:1px solid #fca5a5;background:#fef2f2;border-radius:12px;padding:14px 18px;">
    <p style="margin:0 0 8px;font-weight:800;color:#b91c1c;">⚠️ السلبيات</p>
    <ul style="margin:0;padding-right:18px;line-height:1.9;">
      <li>...</li>
    </ul>
  </div>
</div>
```

(الإيجابيات بلمسة زرقاء لهوية الموقع — السلبيات حمراء فاتحة للدلالة.)

## 9) قسم التركيب — المحتوى

القسم الأهم للقارئ والسيو معاً:
1. **المتطلبات أولاً**: إصدار ماين كرافت الصحيح + (اللودر المطابق لـ Java / هل يحتاج خيارات تجريبية لـ Bedrock) + التبعيات الإلزامية.
2. **الخطوات مرقمة** — وافصل بين Java (مجلد mods مع اللودر) وBedrock (استيراد الملف من داخل اللعبة) إن كان المود متاحاً للمنصتين، فهما عالمان مختلفان.
3. **حل أشهر مشكلة**: من صفحة Issues الرسمية، الخطأ المتكرر وحله.
4. جدول مقارنة مع البدائل (إن وُجدت): أعمدة مثل: المود | الأفضل لـ | الأداء | يدعم {المنصة}. بيانات موثقة فقط.

## 10) JSON-LD جاهز (يُضاف مع التسليم — الصقه في أول HTML المقال)

```json
<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@type": "Article",
  "headline": "{SEO Title}",
  "image": "{رابط الصورة على موقعك}",
  "datePublished": "{تاريخ النشر الفعلي}",
  "dateModified": "{تاريخ آخر تعديل فعلي}",
  "author": {"@type": "Person", "name": "{اسم الكاتب الحقيقي}"},
  "publisher": {"@type": "Organization", "name": "{SITE_NAME}"}
}
</script>
<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@type": "FAQPage",
  "mainEntity": [
    {"@type": "Question", "name": "{سؤال 1}", "acceptedAnswer": {"@type": "Answer", "text": "{الجواب 1}"}},
    {"@type": "Question", "name": "{سؤال 2}", "acceptedAnswer": {"@type": "Answer", "text": "{الجواب 2}"}}
  ]
}
</script>
```

(املأه بأسئلة المقال الحقيقية نفسها — لا تخترع أسئلة للاسكيما فقط.)

## 11) ملاحظات النشر على Blogger

- الصق كل كتل HTML في **وضع HTML** بالمحرر (وليس وضع "إنشاء/تأليف") — ثم ارجع لوضع الإنشاء للتأكد أن كل شيء يظهر سليماً.
- **في الوضع اليدوي (ب)**: تُقدَّم كل الكتل **ملتصقة دفعة واحدة** في صندوق كود واحد جاهز للصق المباشر في عارض HTML — التفصيل والخطوات في ملف 10 (القسم 10).
- **الرابط الدائم**: من إعدادات المقال → "رابط دائم مخصص" → slug الإنجليزي القصير من ملف 05.
- **وصف البحث**: فعّله من إعدادات المدونة (Meta tags) ثم املأه لكل مقال.
- **التصنيفات (Labels)**: 3-5 وسوم: اسم المود + نوعه + المنصة (Java/Bedrock).
- **الصور**: ارفع صورة المود إلى Blogger نفسه (لا تسحبها من رابط خارجي) — أسرع وأضمن.
- الفهرس يحتاج إضافة `id` يدوياً للعناوين في وضع HTML (القسم 6).

## 12) مقالات القوائم (مثل "أفضل 10 مودات...")

نفس المنظومة بتعديل: بدون زر تحميل لكل مود — رابط نصي لمقال كل مود إن وجد، أو لصفحته الرسمية/ملفه في مستودعنا (بعلامة nofollow للروابط المربحة). القائمة تُبنى على معايير معلنة (التحميلات، التحديث المستمر، التوافق) وتذكر معيار الترتيب في المقدمة بصدق.
