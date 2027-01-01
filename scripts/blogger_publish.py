#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
blogger_publish.py — أداة النشر الرسمية على Blogger عبر Blogger API v3
=====================================================================
مجانية بالكامل عبر واجهة جوجل الرسمية — بلا أي أداة أو خدمة خارجية.
Python 3.8+ بمكتبات النظام فقط (لا تحتاج pip install أي شيء).

الاستخدام:
  python3 blogger_publish.py setup                        # إعداد لمرة واحدة: تفويض OAuth
  python3 blogger_publish.py publish --file مقال.html \
         --title "تحميل مود JEI لماين كرافت" \
         --slug "jei-mod" --labels "مود,Java,JEI"         # نشر فوري (بحيلة الرابط النظيف)
  python3 blogger_publish.py publish ... --draft-only     # مسودة فقط
  python3 blogger_publish.py publish ... --schedule "2027-01-05T10:00:00Z"  # جدولة
  python3 blogger_publish.py update --post-id 123 --file مقال.html --title "عنوان جديد"
  python3 blogger_publish.py list                          # آخر 10 مقالات (اختبار الاتصال)

تقنية الرابط الدائم: Blogger API لا يسمح بتعيين رابط مخصص مباشرة، لذا:
  1) تُنشأ المسودة بعنوان إنجليزي (slug) فيتولد رابط نظيف منه
  2) ثم يُحدَّث العنوان إلى العربي — والرابط يبقى كما وُلِّد
  3) ثم تُنشر المسودة (فوراً أو مجدولة)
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
TOKEN_URL = "https://oauth2.googleapis.com/token"
AUTH_URL = "https://accounts.google.com/o/oauth2/v2/auth"


# ─────────────────────────── أدوات مساعدة ───────────────────────────

def load_config():
    if not os.path.exists(CONFIG_PATH):
        sys.exit("❌ blogger_config.json غير موجود.\n"
                 "   انسخ scripts/blogger_config.example.json إلى blogger_config.json واملأ بياناتك.")
    with open(CONFIG_PATH, encoding="utf-8") as f:
        cfg = json.load(f)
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
                " • أو شغّل setup من جديد لتوليد refresh_token جديد.")
        self._token = resp["access_token"]
        self._expires = time.time() + float(resp.get("expires_in", 3600))
        return self._token

    def api(self, method, path, body=None):
        """نداء Blogger API مع إعادة المحاولة الذكية (401 تجديد / 429 انتظار)."""
        url = f"{API_BASE}{path}"
        last = (0, {})
        for attempt in range(3):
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

    # تحقق فوري من الوصول للمدونة
    auth = BloggerAuth(cfg)
    status, blog = auth.api("GET", f"/blogs/{cfg['blog_id']}")
    if status == 200:
        print(f"✅ الاتصال يعمل: «{blog.get('name')}» — {blog.get('url')}")
        print("🎉 الإعداد مكتمل. جرّب: python3 blogger_publish.py list")
    else:
        print(f"⚠️ التوكن سليم لكن قراءة المدونة فشلت ({status}): {blog}")
        print("   تأكد أن blog_id صحيح وأن الحساب المصرَّح هو مالك المدونة.")


def cmd_publish(args):
    """نشر مقال: مسودة بـ slug إنجليزي → تحديث العنوان العربي → نشر/جدولة."""
    cfg = load_config()
    auth = BloggerAuth(cfg)

    with open(args.file, encoding="utf-8") as f:
        content = f.read()
    if not content.strip():
        sys.exit("❌ ملف المقال فارغ.")
    if "<html" in content[:200].lower() and "<body" in content.lower():
        print("⚠️ تنبيه: الملف يبدو صفحة HTML كاملة — المطلوب المحتوى فقط (ما بين <body>).")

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
        print(f"📝 المسودة جاهزة للمراجعة اليدوية:")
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
        print("   الحل اليدوي: محرر Blogger → إعدادات المقال → رابط دائم مخصص.")
    print("📌 وصف البحث (Meta Description) غير قابل للضبط عبر API — أضفه يدوياً من الرابط:")
    print(f"   https://www.blogger.com/blog/post/edit/{blog_id}/{post_id}")


def cmd_update(args):
    """تحديث مقال منشور/مسودة (المحتوى والعنوان والتصنيفات)."""
    cfg = load_config()
    auth = BloggerAuth(cfg)
    body = {}
    if args.file:
        with open(args.file, encoding="utf-8") as f:
            body["content"] = f.read()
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


def main():
    parser = argparse.ArgumentParser(description="النشر على Blogger عبر Blogger API v3 (رسمي ومجاني)")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("setup", help="إعداد لمرة واحدة: تفويض OAuth وحفظ refresh_token")

    p_pub = sub.add_parser("publish", help="نشر مقال جديد (مسودة → عنوان عربي → نشر)")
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

    args = parser.parse_args()
    {"setup": cmd_setup, "publish": cmd_publish,
     "update": cmd_update, "list": cmd_list}[args.command](args)


if __name__ == "__main__":
    main()
