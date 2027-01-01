#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
blogger_publish.py — أداة التحكم الكامل بمدونة Blogger (API v3 الرسمي)
======================================================================
مجانية بالكامل عبر واجهة جوجل الرسمية — بلا أي أداة أو خدمة خارجية.
Python 3.8+ بمكتبات النظام فقط (لا تحتاج pip install أي شيء).

نموذج الأمان:
  • رمز الاتصال (refresh_token) يعيش في blogger_config.json بجانب هذه الأداة
    (في المستودع الخاص) — لا يوضع في كود الموقع أبداً، فأي كود بالصفحة يراه
    كل زائر وكل أداة تحليل خارجية. الأداة تتصل بجوجل مباشرة ولا تمر عبر الموقع.
  • حارس تسرب مدمج: قبل نشر أي محتوى تُفحص المادة بحثاً عن الأسرار،
    وإن وُجد سر في المحتوى يتوقف النشر فوراً.

الأوامر:
  setup                 إعداد لمرة واحدة: تفويض OAuth وحفظ التوكن
  publish               نشر مقال (مسودة بـ slug إنجليزي ← عنوان عربي ← نشر/جدولة)
  update                تحديث مقال موجود
  list                  عرض آخر 10 مقالات
  delete                حذف مقال أو صفحة
  page                  إدارة صفحات الموقع (من نحن، اتصل بنا، DMCA...)
  comments              إدارة التعليقات (عرض/اعتماد/سبام/حذف)
  token                 إدارة رمز الاتصال: عرض الحالة / تعيين جديد / مسح
  promote               📣 الترويج للمقال على القنوات الاجتماعية عبر BulkPublish
                        (للترويج فقط — BulkPublish لا تنشر على بلوجر أبداً)

أمثلة:
  python3 blogger_publish.py setup
  python3 blogger_publish.py publish --file مقال.html --title "تحميل مود JEI" \
         --slug "jei-mod" --labels "مود,Java,JEI"
  python3 blogger_publish.py publish --file مقال.html --title "..." --schedule "2027-01-05T10:00:00+03:00"
  python3 blogger_publish.py page --file about.html --title "من نحن" --slug about
  python3 blogger_publish.py token            # حالة الرمز
  python3 blogger_publish.py token --set "1//0abc..."   # تغيير الرمز بنفسك

تقنية الرابط الدائم النظيف: Blogger يولّد الرابط من العنوان لحظة الإنشاء،
فأي عنوان عربي يولّد رابطاً مشفراً قبيحاً. الحل المدمج:
  1) تُنشأ المسودة بعنوان إنجليزي (slug) فيتولد رابط نظيف
  2) يُحدَّث العنوان إلى العربي — والرابط يبقى كما وُلِّد
  3) تُنشر المسودة (فوراً أو مجدولة)
"""
import argparse
import http.server
import json
import os
import re
import socketserver
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import webbrowser

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
CONFIG_PATH = os.path.join(SCRIPT_DIR, "blogger_config.json")
SCOPE = "https://www.googleapis.com/auth/blogger"
API_BASE = "https://www.googleapis.com/blogger/v3"
BP_API_BASE = "https://app.bulkpublish.com/api"
TOKEN_URL = "https://oauth2.googleapis.com/token"
AUTH_URL = "https://accounts.google.com/o/oauth2/v2/auth"


# ─────────────────────────── أدوات مساعدة ───────────────────────────

def load_config(strict=True):
    if not os.path.exists(CONFIG_PATH):
        sys.exit("❌ blogger_config.json غير موجود.\n"
                 "   انسخ scripts/blogger_config.example.json إلى blogger_config.json واملأ بياناتك.")
    with open(CONFIG_PATH, encoding="utf-8") as f:
        cfg = json.load(f)
    if strict:
        for key in ("blog_id", "client_id", "client_secret"):
            if "PASTE" in str(cfg.get(key, "PASTE")) or not cfg.get(key):
                sys.exit(f"❌ الحقل {key} فارغ في blogger_config.json — املأه من Google Cloud Console أولًا.")
    return cfg


def save_config(cfg):
    with open(CONFIG_PATH, "w", encoding="utf-8") as f:
        json.dump(cfg, f, ensure_ascii=False, indent=2)


def http_json(method, url, body=None, headers=None):
    """طلب HTTP يُعيد (رمز الحالة، جسم JSON)."""
    data = json.dumps(body).encode("utf-8") if body is not None else None
    req = urllib.request.Request(url, data=data, method=method)
    req.add_header("Content-Type", "application/json; charset=utf-8")
    for k, v in (headers or {}).items():
        req.add_header(k, v)
    try:
        with urllib.request.urlopen(req, timeout=40) as resp:
            raw = resp.read().decode("utf-8")
            return resp.status, (json.loads(raw) if raw.strip() else {})
    except urllib.error.HTTPError as err:
        try:
            payload = json.loads(err.read().decode("utf-8") or "{}")
        except Exception:
            payload = {"raw": str(err)}
        return err.code, payload


def slugify(text):
    """تحويل نص إلى slug إنجليزي نظيف للرابط الدائم."""
    s = str(text).lower().strip()
    s = re.sub(r"[^a-z0-9]+", "-", s)
    s = re.sub(r"-{2,}", "-", s).strip("-")
    return s[:60] or "post"


def read_content(path):
    """قراءة ملف محتوى مع تحذير إن كان صفحة HTML كاملة."""
    with open(path, encoding="utf-8") as f:
        content = f.read()
    if not content.strip():
        sys.exit("❌ ملف المحتوى فارغ.")
    if "<html" in content[:200].lower() and "<body" in content.lower():
        print("⚠️ تنبيه: الملف يبدو صفحة HTML كاملة — المطلوب المحتوى فقط (ما بين <body>).")
    return content


def guard_secrets(cfg, content):
    """🚨 حارس التسرب: يمنع نشر أي محتوى يحتوي أسرار الاتصال."""
    secrets = {
        "refresh_token": cfg.get("refresh_token"),
        "client_secret": cfg.get("client_secret"),
        "client_id": cfg.get("client_id"),
    }
    for name, value in secrets.items():
        if value and len(str(value)) > 10 and str(value) in content:
            sys.exit(f"🚨 أُوقف النشر: وُجد {name} داخل المحتوى! لا يُنشر أي سر على الموقع أبداً.")


# ─────────────────────────── المصادقة ───────────────────────────

class BloggerAuth:
    """يدير توكن الوصول ويتجدده تلقائياً من refresh_token."""

    def __init__(self, cfg):
        self.cfg = cfg
        self._token = None
        self._expires = 0.0

    def access_token(self):
        if self._token and time.time() < self._expires - 60:
            return self._token
        if not self.cfg.get("refresh_token"):
            sys.exit("❌ لا يوجد refresh_token — شغّل أولاً:\n"
                     "   python3 blogger_publish.py setup")
        status, resp = http_json("POST", TOKEN_URL, {
            "client_id": self.cfg["client_id"],
            "client_secret": self.cfg["client_secret"],
            "refresh_token": self.cfg["refresh_token"],
            "grant_type": "refresh_token",
        })
        if status != 200:
            sys.exit(
                f"❌ فشل تجديد التوكن ({status}): {resp}\n"
                "── إن ظهر invalid_grant: ──\n"
                " • التوكن عمره 7 أيام إن كان تطبيق OAuth في وضع Testing\n"
                "   → الحل الدائم: Google Cloud Console → OAuth consent screen → PUBLISH APP\n"
                " • أو غيّر الرمز بنفسك: python3 blogger_publish.py token --set <التوكن-الجديد>")
        self._token = resp["access_token"]
        self._expires = time.time() + float(resp.get("expires_in", 3600))
        return self._token

    def api(self, method, path, body=None):
        """نداء Blogger API مع إعادة المحاولة الذكية (401 تجديد / 429 انتظار)."""
        url = f"{API_BASE}{path}"
        last = (0, {})
        for _attempt in range(3):
            token = self.access_token()
            last = http_json(method, url, body, {"Authorization": f"Bearer {token}"})
            status, resp = last
            if status == 401:          # انتهت صلاحية التوكن → جدِّد وأعد
                self._token = None
                continue
            if status == 429:          # حد المعدل → انتظر ثم أعد
                time.sleep(30)
                continue
            if status >= 500:          # خطأ خادم → مهلة قصيرة وأعد
                time.sleep(10)
                continue
            return status, resp
        return last


# ─────────────────────────── الأوامر ───────────────────────────

def cmd_setup(_args):
    """إعداد لمرة واحدة: فتح المتصفح للتفويض وحفظ refresh_token."""
    cfg = load_config()
    port = int(cfg.get("redirect_port", 8917))
    redirect_uri = f"http://localhost:{port}"
    params = urllib.parse.urlencode({
        "client_id": cfg["client_id"],
        "redirect_uri": redirect_uri,
        "response_type": "code",
        "scope": SCOPE,
        "access_type": "offline",
        "prompt": "consent",
    })
    result = {}

    class Handler(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            query = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
            if "code" in query:
                result["code"] = query["code"][0]
                self.send_response(200)
                self.end_headers()
                self.wfile.write("✅ تم التفويض بنجاح — يمكنك إغلاق هذه الصفحة والعودة إلى الطرفية.".encode())
            else:
                result["error"] = query.get("error", ["unknown"])[0]
                self.send_response(400)
                self.end_headers()
                self.wfile.write("❌ فشل التفويض — أعد المحاولة.".encode())

        def log_message(self, *_):
            pass

    print(f"➡️  سيفتح المتصفح الآن. سجّل الدخول بحساب جوجل المالك للمدونة: {cfg.get('blog_url', '')}")
    print("   اضغط «متابعة/سماح» في شاشة الموافقة، ثم ستُعاد تلقائياً لصفحة النجاح.")
    webbrowser.open(f"{AUTH_URL}?{params}")
    with socketserver.TCPServer(("127.0.0.1", port), Handler) as httpd:
        httpd.handle_request()

    if "error" in result:
        sys.exit(f"❌ رُفض التفويض: {result['error']}")
    if "code" not in result:
        sys.exit("❌ لم يصل رمز التفويض. أعد المحاولة.")

    status, resp = http_json("POST", TOKEN_URL, {
        "client_id": cfg["client_id"],
        "client_secret": cfg["client_secret"],
        "code": result["code"],
        "grant_type": "authorization_code",
        "redirect_uri": redirect_uri,
    })
    if status != 200 or "refresh_token" not in resp:
        sys.exit(f"❌ فشل تبادل الرمز ({status}): {resp}\n"
                 "   تأكد أن نوع عميل OAuth هو «Desktop app» وأن Blogger API مُفعّلة في المشروع.")
    cfg["refresh_token"] = resp["refresh_token"]
    save_config(cfg)
    print("✅ حُفظ refresh_token في blogger_config.json")

    auth = BloggerAuth(cfg)
    status, blog = auth.api("GET", f"/blogs/{cfg['blog_id']}")
    if status == 200:
        print(f"✅ الاتصال يعمل: «{blog.get('name')}» — {blog.get('url')}")
        print("🎉 الإعداد مكتمل — من الآن الوكيل يتحكم بالمدونة كاملة دون أي خطوة يدوية.")
        print("   جرّب: python3 blogger_publish.py list")
    else:
        print(f"⚠️ التوكن سليم لكن قراءة المدونة فشلت ({status}): {blog}")
        print("   تأكد أن blog_id صحيح وأن الحساب المصرَّح هو مالك المدونة.")


def cmd_publish(args):
    """نشر مقال: مسودة بـ slug إنجليزي ← تحديث العنوان العربي ← نشر/جدولة."""
    cfg = load_config()
    auth = BloggerAuth(cfg)
    content = read_content(args.file)
    guard_secrets(cfg, content)  # 🚨 لا سر ينشر على الموقع أبداً

    slug = slugify(args.slug or args.title)
    labels = [l.strip() for l in (args.labels or "").split(",") if l.strip()]
    blog_id = cfg["blog_id"]

    # الخطوة 1: مسودة بعنوان slug إنجليزي — ليولد Blogger رابطاً دائماً نظيفاً منه
    status, post = auth.api("POST", f"/blogs/{blog_id}/posts?isDraft=true", {
        "kind": "blogger#post",
        "title": slug,
        "content": content,
        "labels": labels,
    })
    if status not in (200, 201):
        sys.exit(f"❌ فشل إنشاء المسودة ({status}): {post}\n"
                 "── إن كان 403: تأكد أن النطاق مفوَّض هو auth/blogger (الكامل وليس readonly) ──")
    post_id = post["id"]
    print(f"✔️  أُنشئت المسودة (post_id={post_id})")

    # الخطوة 2: تحديث العنوان إلى العربي — الرابط يبقى كما تولد من الـ slug
    status, post = auth.api("PATCH", f"/blogs/{blog_id}/posts/{post_id}", {
        "title": args.title,
        "content": content,
        "labels": labels,
    })
    if status != 200:
        sys.exit(f"❌ فشل تحديث العنوان ({status}): {post}")
    print(f"✔️  حُدِّث العنوان إلى: {args.title}")

    if args.draft_only:
        print("📝 المسودة جاهزة للمراجعة اليدوية:")
        print(f"   https://www.blogger.com/blog/post/edit/{blog_id}/{post_id}")
        return

    # الخطوة 3: النشر — فوري أو مجدول عبر publishDate
    path = f"/blogs/{blog_id}/posts/{post_id}/publish"
    if args.schedule:
        path += "?" + urllib.parse.urlencode({"publishDate": args.schedule})
    status, published = auth.api("POST", path)
    if status != 200:
        sys.exit(f"❌ فشل النشر ({status}): {published}")

    final_url = published.get("url", "")
    print(f"{'📅 جُدول للنشر في ' + args.schedule if args.schedule else '🎉 تم النشر'}")
    print(f"🔗 الرابط: {final_url}")
    if slug not in final_url:
        print(f"⚠️ الرابط النهائي لا يحتوي الـ slug المطلوب ({slug}).")
        print("   الحل اليدوي: محرر Blogger ← إعدادات المقال ← رابط دائم مخصص.")
    print("📌 وصف البحث (Meta Description) غير قابل للضبط عبر API — أضفه يدوياً من الرابط:")
    print(f"   https://www.blogger.com/blog/post/edit/{blog_id}/{post_id}")


def cmd_update(args):
    """تحديث مقال منشور/مسودة (المحتوى والعنوان والتصنيفات)."""
    cfg = load_config()
    auth = BloggerAuth(cfg)
    body = {}
    if args.file:
        body["content"] = read_content(args.file)
        guard_secrets(cfg, body["content"])
    if args.title:
        body["title"] = args.title
    if args.labels is not None:
        body["labels"] = [l.strip() for l in args.labels.split(",") if l.strip()]
    if not body:
        sys.exit("❌ لا شيء لتحديثه — مرر --file و/أو --title و/أو --labels")
    status, post = auth.api("PATCH", f"/blogs/{cfg['blog_id']}/posts/{args.post_id}", body)
    if status != 200:
        sys.exit(f"❌ فشل التحديث ({status}): {post}")
    print(f"✅ حُدِّث المقال: {post.get('url')}")


def cmd_list(_args):
    """عرض آخر 10 مقالات — أسرع اختبار أن الاتصال يعمل."""
    cfg = load_config()
    auth = BloggerAuth(cfg)
    status, res = auth.api("GET", f"/blogs/{cfg['blog_id']}/posts?maxResults=10&fetchBody=false")
    if status != 200:
        sys.exit(f"❌ فشل الاتصال ({status}): {res}")
    items = res.get("items", [])
    if not items:
        print("المدونة تعمل لكن لا مقالات بعد.")
        return
    print(f"{'post_id':<22} {'الحالة':<8} العنوان")
    for p in items:
        state = "مسودة" if p.get("isDraft") else "منشور"
        print(f"{p['id']:<22} {state:<8} {p.get('title','')}")


def cmd_delete(args):
    """حذف مقال أو صفحة من المدونة."""
    cfg = load_config()
    auth = BloggerAuth(cfg)
    kind = "pages" if args.type == "page" else "posts"
    item = "الصفحة" if args.type == "page" else "المقال"
    status, resp = auth.api("DELETE", f"/blogs/{cfg['blog_id']}/{kind}/{args.id}")
    if status not in (200, 204):
        sys.exit(f"❌ فشل حذف {item} ({status}): {resp}")
    print(f"🗑️ حُذف {item} بنجاح ({args.id})")


def cmd_page(args):
    """إدارة صفحات الموقع (من نحن، اتصل بنا، سياسة الخصوصية، DMCA...)."""
    cfg = load_config()
    auth = BloggerAuth(cfg)
    blog_id = cfg["blog_id"]

    if args.list:
        status, res = auth.api("GET", f"/blogs/{blog_id}/pages?maxResults=20&fetchBody=false")
        if status != 200:
            sys.exit(f"❌ فشل جلب الصفحات ({status}): {res}")
        items = res.get("items", [])
        if not items:
            print("لا صفحات بعد — أنشئ أولى صفحات E-E-A-T (من نحن / اتصل بنا / DMCA).")
            return
        print(f"{'page_id':<22} العنوان")
        for p in items:
            print(f"{p['id']:<22} {p.get('title','')}")
        return

    if args.update:
        if not args.page_id:
            sys.exit("❌ التحديث يتطلب --page-id (يظهر في: page --list)")
        body = {}
        if args.file:
            body["content"] = read_content(args.file)
            guard_secrets(cfg, body["content"])
        if args.title:
            body["title"] = args.title
        if not body:
            sys.exit("❌ لا شيء لتحديثه — مرر --file و/أو --title")
        status, page = auth.api("PATCH", f"/blogs/{blog_id}/pages/{args.page_id}", body)
        if status != 200:
            sys.exit(f"❌ فشل تحديث الصفحة ({status}): {page}")
        print(f"✅ حُدِّثت الصفحة: {page.get('url')}")
        return

    if not args.file or not args.title:
        sys.exit("❌ الإنشاء يتطلب --file و--title (أو استخدم --list / --update --page-id)")
    content = read_content(args.file)
    guard_secrets(cfg, content)
    slug = slugify(args.slug or args.title)

    # نفس حيلة الرابط النظيف: إنشاء بعنوان slug ثم تحديث للعنوان العربي
    status, page = auth.api("POST", f"/blogs/{blog_id}/pages", {
        "kind": "blogger#page",
        "title": slug,
        "content": content,
    })
    if status not in (200, 201):
        sys.exit(f"❌ فشل إنشاء الصفحة ({status}): {page}")
    page_id = page["id"]
    status, page = auth.api("PATCH", f"/blogs/{blog_id}/pages/{page_id}", {
        "title": args.title,
        "content": content,
    })
    if status != 200:
        sys.exit(f"❌ فشل تحديث عنوان الصفحة ({status}): {page}")
    print(f"✅ أُنشئت الصفحة: {page.get('url')}")
    if slug not in (page.get("url") or ""):
        print(f"⚠️ رابط الصفحة لا يحتوي {slug} — صحّحه يدوياً من محرر الصفحة إن لزم.")


def cmd_comments(args):
    """إدارة التعليقات: عرض / اعتماد / وسم كسبام / حذف (متطلب أدسنس)."""
    cfg = load_config()
    auth = BloggerAuth(cfg)
    blog_id = cfg["blog_id"]

    if args.approve or args.spam or args.delete:
        if not args.id:
            sys.exit("❌ الإجراء يتطلب --id (يظهر في قائمة التعليقات)")
        if sum(bool(x) for x in (args.approve, args.spam, args.delete)) != 1:
            sys.exit("❌ اختر إجراءً واحداً فقط: --approve أو --spam أو --delete")
        if args.approve:
            status, resp = auth.api("PUT", f"/blogs/{blog_id}/comments/{args.id}/approve")
            action = "اعتماد"
        elif args.spam:
            status, resp = auth.api("PUT", f"/blogs/{blog_id}/comments/{args.id}/spam")
            action = "وسم كسبام"
        else:
            status, resp = auth.api("DELETE", f"/blogs/{blog_id}/comments/{args.id}")
            action = "حذف"
        if status not in (200, 204):
            sys.exit(f"❌ فشل {action} ({status}): {resp}")
        print(f"✅ نُفِّذ {action} على التعليق {args.id}")
        return

    status, res = auth.api("GET", f"/blogs/{blog_id}/comments?maxResults=20")
    if status != 200:
        sys.exit(f"❌ فشل جلب التعليقات ({status}): {res}")
    items = res.get("items", [])
    if not items:
        print("لا تعليقات بعد.")
        return
    print(f"{'comment_id':<22} {'الحالة':<8} الكاتب — مقتطف")
    for c in items:
        author = (c.get("author") or {}).get("displayName", "؟")
        snippet = (c.get("content") or "")[:40].replace("\n", " ")
        print(f"{c['id']:<22} {c.get('status','?'):<8} {author} — {snippet}")
    print("\nالإجراءات: --approve --id X | --spam --id X | --delete --id X")


def bp_headers(cfg):
    """ترويسات BulkPublish — خدمة ترويج اجتماعي فقط (لا تنشر على بلوجر أبداً)."""
    key = str(cfg.get("bulkpublish_api_key") or "")
    if not key or "PASTE" in key:
        sys.exit("❌ bulkpublish_api_key غير مضبوط في blogger_config.json.\n"
                 "   انسخه من لوحة BulkPublish — وهو للترويج الاجتماعي فقط.")
    return {"Authorization": f"Bearer {key}"}


def cmd_promote(args):
    """📣 الترويج للمقال على القنوات الاجتماعية عبر BulkPublish (ليس لنشر بلوجر)."""
    cfg = load_config(strict=False)
    headers = bp_headers(cfg)

    if args.list:
        status, res = http_json("GET", f"{BP_API_BASE}/channels", headers=headers)
        if status == 429:
            sys.exit("⏳ حصة BulkPublish اليومية انتهت (10/10 على الخطة المجانية).\n"
                     "   تتجدد منتصف الليل UTC — أعد المحاولة غداً أو رقِّ الخطة.")
        if status != 200:
            sys.exit(f"❌ فشل جلب القنوات ({status}): {res}")
        items = res if isinstance(res, list) else (res.get("items") or res.get("data") or [])
        if not items:
            print("لا قنوات متصلة بهذا المفتاح بعد — اربطها من لوحة BulkPublish.")
            return
        print(f"{'channelId':<12} {'المنصة':<13} الاسم")
        for ch in items:
            cid = ch.get("id") or ch.get("channelId")
            platform = ch.get("platform") or ch.get("network") or "؟"
            name = ch.get("name") or ch.get("username") or "؟"
            print(f"{str(cid):<12} {str(platform):<13} {name}")
        print("\nاستخدم المعرفات في: promote --channel-ids 1,2")
        return

    if not args.title or not args.url:
        sys.exit("❌ الترويج يتطلب --title و--url (رابط المقال الكامل)")
    if not args.channel_ids:
        sys.exit("❌ حدد القنوات: --channel-ids 1,2 (المعرفات من: promote --list)")
    if not str(args.url).startswith("http"):
        sys.exit("❌ --url يجب أن يكون رابطاً كاملاً يبدأ بـ https://")

    guard_secrets(cfg, f"{args.title} {args.url} {args.content or ''}")  # لا سر في المنشور

    channels = []
    for part in args.channel_ids.split(","):
        part = part.strip()
        if not part:
            continue
        try:
            channels.append({"channelId": int(part)})
        except ValueError:
            sys.exit(f"❌ معرف قناة غير صالح: {part} (أرقام فقط — من promote --list)")

    body = {
        "content": args.content or f"{args.title}\n🔗 {args.url}",
        "channels": channels,
        "status": "scheduled" if args.schedule else "published",
    }
    if args.schedule:
        body["scheduledAt"] = args.schedule

    status, resp = http_json("POST", f"{BP_API_BASE}/posts", body, headers)
    if status == 429:
        sys.exit("⏳ حصة BulkPublish اليومية انتهت (10/10 مجاناً) — تتجدد منتصف الليل UTC.\n"
                 "   روج لمقال واحد اليوم، أو رقِّ الخطة ($13.99/شهر = 5000 طلب/يوم).")
    if status not in (200, 201):
        sys.exit(f"❌ فشل إنشاء منشور الترويج ({status}): {resp}\n"
                 "   لو الخطأ يتعلق بقيمة status جرّب --schedule بتوقيت ISO بدل النشر الفوري.")
    print("📣 نُشر/جُدول منشور الترويج بنجاح:")
    print("   " + json.dumps(resp, ensure_ascii=False)[:600])
    print("⚠️ تذكير الحصة: كل ترويج يستهلك ~2 طلبات (قائمة + منشور) من 10/يوم على الخطة المجانية —")
    print("   وحصة OmniCast (فيديوهات) تُخصم من نفس المفتاح إن كان نفس الحساب.")


def cmd_token(args):
    """إدارة رمز الاتصال: عرض الحالة / تعيين جديد / مسح — أنت تتحكم به بنفسك."""
    cfg = load_config()

    if args.set:
        cfg["refresh_token"] = args.set.strip()
        save_config(cfg)
        print("✅ حُفظ التوكن الجديد — جارٍ اختباره...")
        auth = BloggerAuth(cfg)
        status, blog = auth.api("GET", f"/blogs/{cfg['blog_id']}")
        if status == 200:
            print(f"✅ التوكن الجديد يعمل: «{blog.get('name')}» — {blog.get('url')}")
        else:
            print(f"❌ التوكن الجديد لا يعمل ({status}): {blog}")
            print("   تأكد من نسخ refresh_token كاملاً وصحة client_id/client_secret.")
        return

    if args.clear:
        cfg["refresh_token"] = ""
        save_config(cfg)
        print("🗑️ مُسح التوكن من الإعدادات.")
        print("   لتعطيله نهائياً عند جوجل: Cloud Console ← Credentials ← احذف عميل OAuth"
              " (يبطل كل التوكنات المشتقة منه فوراً).")
        return

    present = bool(cfg.get("refresh_token"))
    print(f"🔐 حالة رمز الاتصال (refresh_token): {'موجود ✓' if present else 'غير موجود ✗'}")
    if present:
        tok = cfg["refresh_token"]
        masked = (tok[:6] + "…" + tok[-4:]) if len(tok) > 12 else "…"
        print(f"   بصمة آمنة للمعاينة: {masked}")
        auth = BloggerAuth(cfg)
        status, blog = auth.api("GET", f"/blogs/{cfg['blog_id']}")
        if status == 200:
            print(f"✅ الاتصال بالمدونة يعمل: «{blog.get('name')}»")
        else:
            print(f"⚠️ الاتصال فشل ({status}) — التوكن منتهٍ؟ أعد setup أو: token --set <جديد>")
    else:
        print("   لا يوجد توكن بعد — شغّل: python3 blogger_publish.py setup")
    print("\n🔒 مكان التوكن: scripts/blogger_config.json (مستودعك الخاص، بجانب كود الأداة).")
    print("   لا يُوضع التوكن في كود الموقع أبداً — الأداة تتصل بجوجل مباشرة ولا تمر عبر الموقع،")
    print("   لذا تحليل الموقع بأي أداة خارجية لا يكشف أي سر.")
    print("   للتغيير: python3 blogger_publish.py token --set <التوكن-الجديد>")
    print("   للمسح:   python3 blogger_publish.py token --clear")


def main():
    parser = argparse.ArgumentParser(
        description="التحكم الكامل بمدونة Blogger عبر Blogger API v3 (رسمي ومجاني، بلا أدوات خارجية)")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("setup", help="إعداد لمرة واحدة: تفويض OAuth وحفظ refresh_token")

    p_pub = sub.add_parser("publish", help="نشر مقال جديد (مسودة ← عنوان عربي ← نشر)")
    p_pub.add_argument("--file", required=True, help="ملف HTML الخاص بالمقال (المحتوى فقط)")
    p_pub.add_argument("--title", required=True, help="العنوان النهائي (عربي)")
    p_pub.add_argument("--slug", help="الرابط الدائم الإنجليزي (مثل: jei-mod) — يُشتق من العنوان إن حُذف")
    p_pub.add_argument("--labels", help="التصنيفات مفصولة بفواصل (مثل: مود,Java,JEI)")
    p_pub.add_argument("--draft-only", action="store_true", help="إنشاء مسودة دون نشر")
    p_pub.add_argument("--schedule", help="جدولة النشر بتوقيت ISO (مثل: 2027-01-05T10:00:00Z)")

    p_upd = sub.add_parser("update", help="تحديث مقال موجود")
    p_upd.add_argument("--post-id", required=True, help="معرف المقال (يظهر في أمر list)")
    p_upd.add_argument("--file", help="ملف HTML الجديد للمحتوى")
    p_upd.add_argument("--title", help="عنوان جديد")
    p_upd.add_argument("--labels", help="تصنيفات جديدة مفصولة بفواصل")

    sub.add_parser("list", help="عرض آخر 10 مقالات (اختبار الاتصال)")

    p_del = sub.add_parser("delete", help="حذف مقال أو صفحة")
    p_del.add_argument("--id", required=True, help="معرف المقال/الصفحة")
    p_del.add_argument("--type", choices=["post", "page"], default="post",
                       help="نوع العنصر: post (افتراضي) أو page")

    p_page = sub.add_parser("page", help="إدارة صفحات الموقع (من نحن، اتصل بنا، DMCA...)")
    p_page.add_argument("--file", help="ملف HTML لمحتوى الصفحة")
    p_page.add_argument("--title", help="عنوان الصفحة")
    p_page.add_argument("--slug", help="الرابط الإنجليزي للصفحة (مثل: about)")
    p_page.add_argument("--page-id", help="معرف الصفحة (للتحديث)")
    p_page.add_argument("--update", action="store_true", help="تحديث صفحة موجودة")
    p_page.add_argument("--list", action="store_true", help="عرض صفحات الموقع")

    p_com = sub.add_parser("comments", help="إدارة التعليقات: عرض/اعتماد/سبام/حذف")
    p_com.add_argument("--approve", action="store_true", help="اعتماد تعليق")
    p_com.add_argument("--spam", action="store_true", help="وسم تعليق كسبام")
    p_com.add_argument("--delete", action="store_true", help="حذف تعليق")
    p_com.add_argument("--id", help="معرف التعليق (يظهر في القائمة)")

    p_tok = sub.add_parser("token", help="إدارة رمز الاتصال: عرض/تعيين/مسح")
    p_tok.add_argument("--set", help="تعيين توكن جديد (refresh_token) — ضعه بين علامتي اقتباس")
    p_tok.add_argument("--clear", action="store_true", help="مسح التوكن من الإعدادات")

    p_pro = sub.add_parser("promote", help="📣 الترويج للمقال على القنوات الاجتماعية عبر BulkPublish (ليس لنشر بلوجر)")
    p_pro.add_argument("--list", action="store_true", help="عرض القنوات الاجتماعية المتصلة بالمفتاح")
    p_pro.add_argument("--title", help="عنوان منشور الترويج")
    p_pro.add_argument("--url", help="رابط المقال الكامل (https://...)")
    p_pro.add_argument("--content", help="نص المنشور (افتراضياً: العنوان + الرابط)")
    p_pro.add_argument("--channel-ids", help="معرفات القنوات مفصولة بفواصل (من --list)")
    p_pro.add_argument("--schedule", help="جدولة بتوقيت ISO (مثل: 2027-01-05T09:00:00Z)")

    args = parser.parse_args()
    {"setup": cmd_setup, "publish": cmd_publish, "update": cmd_update,
     "list": cmd_list, "delete": cmd_delete, "page": cmd_page,
     "comments": cmd_comments, "token": cmd_token, "promote": cmd_promote}[args.command](args)


if __name__ == "__main__":
    main()
