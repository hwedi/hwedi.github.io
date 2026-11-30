#!/usr/bin/env python3
"""
Builds the Tafani corporate site.

    python3 _build/build.py

Arabic pages are written to the project root, English pages to /en.
Every text appears twice, side by side, as  t("arabic", "english")  so the two
languages stay in step. Edit the text here, run the script, and publish the
generated .html files. The folder name starts with "_", so GitHub Pages does not
publish it.
"""
import html
import json
import os
import posixpath
import re
import shutil

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# ---- facts reused from the original site ---------------------------------
EMAIL = "hello@tafani.ly"                      # the old site used both .ly and .com: confirm which is right
MAPS = "https://www.google.com/maps/search/?api=1&query=32.9055595,13.2557411"   # head-office position from the old map script
FACEBOOK = "https://www.facebook.com/profile.php?id=109671462085817"            # page id from the old Messenger plugin
YEAR = "2026"
DEMO = True   # portfolio copy: says "not the official site" in the footer and asks search engines not to index it. Set False for a real launch.

LANG = "ar"
CUR = "index.html"


def t(ar, en):
    return ar if LANG == "ar" else en


E = html.escape


# ---- paths ---------------------------------------------------------------
PAGES = {
    "home": "index.html", "services": "services.html", "about": "about.html",
    "blog": "blog.html", "careers": "careers.html", "contact": "contact.html", "404": "404.html",
}


def path_of(lang, key, slug=None):
    base = "blog/%s.html" % slug if key == "article" else PAGES[key]
    return ("en/" if lang == "en" else "") + base


def rel(cur, target):
    return posixpath.relpath(target, posixpath.dirname(cur) or ".")


def href(key, slug=None, frag=""):
    return rel(CUR, path_of(LANG, key, slug)) + frag


def A(p):
    return "../" * CUR.count("/") + p


# ---- images --------------------------------------------------------------
_dims = {}


def dims(p):
    if p in _dims:
        return _dims[p]
    full = os.path.join(ROOT, p)
    if p.endswith(".svg"):
        s = open(full, encoding="utf-8").read(3000)
        m = re.search(r'viewBox="[-\d.]+ [-\d.]+ ([\d.]+) ([\d.]+)"', s)
        w, h = (float(m.group(1)), float(m.group(2))) if m else (500, 500)
    else:
        from PIL import Image
        w, h = Image.open(full).size
    _dims[p] = (round(w), round(h))
    return _dims[p]


def img(p, alt="", cls=""):
    w, h = dims(p)
    c = ' class="%s"' % cls if cls else ""
    return '<img%s src="%s" alt="%s" width="%d" height="%d" decoding="async">' % (c, A(p), E(alt), w, h)


# ---- icons ---------------------------------------------------------------
ICONS = {
    "arrow": '<path d="M5 12h14"/><path d="m12 5 7 7-7 7"/>',
    "check": '<path d="M20 6 9 17l-5-5"/>',
    "mail": '<rect x="2" y="4" width="20" height="16" rx="2"/><path d="m22 7-8.97 5.7a1.94 1.94 0 0 1-2.06 0L2 7"/>',
    "pin": '<path d="M20 10c0 6-8 12-8 12s-8-6-8-12a8 8 0 0 1 16 0Z"/><circle cx="12" cy="10" r="3"/>',
    "menu": '<path d="M4 6h16M4 12h16M4 18h16"/>',
    "close": '<path d="M18 6 6 18M6 6l12 12"/>',
    "shield": '<path d="M20 13c0 5-3.5 7.5-7.66 8.95a1 1 0 0 1-.67-.01C7.5 20.5 4 18 4 13V6a1 1 0 0 1 1-1c2 0 4.5-1.2 6.24-2.72a1.17 1.17 0 0 1 1.52 0C14.51 3.81 17 5 19 5a1 1 0 0 1 1 1z"/><path d="m9 12 2 2 4-4"/>',
    "bolt": '<path d="M13 2 3 14h9l-1 8 10-12h-9z"/>',
    "cloud": '<path d="M17.5 19H9a7 7 0 1 1 6.71-9h1.79a4.5 4.5 0 1 1 0 9Z"/>',
    "card": '<rect x="2" y="5" width="20" height="14" rx="2"/><path d="M2 10h20"/>',
    "phone": '<rect x="5" y="2" width="14" height="20" rx="2"/><path d="M12 18h.01"/>',
    "chart": '<path d="M3 3v16a2 2 0 0 0 2 2h16"/><path d="m19 9-5 5-4-4-3 3"/>',
    "chat": '<path d="M7.9 20A9 9 0 1 0 4 16.1L2 22Z"/>',
    "users": '<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/>',
    "globe": '<circle cx="12" cy="12" r="10"/><path d="M2 12h20"/><path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"/>',
    "lock": '<rect x="3" y="11" width="18" height="11" rx="2"/><path d="M7 11V7a5 5 0 0 1 10 0v4"/>',
    "case": '<rect x="2" y="7" width="20" height="14" rx="2"/><path d="M16 21V5a2 2 0 0 0-2-2h-4a2 2 0 0 0-2 2v16"/>',
    "plus": '<path d="M5 12h14M12 5v14"/>',
    "facebook": '<path d="M18 2h-3a5 5 0 0 0-5 5v3H7v4h3v8h4v-8h3l1-4h-4V7a1 1 0 0 1 1-1h3z"/>',
    "send": '<path d="m22 2-7 20-4-9-9-4Z"/><path d="M22 2 11 13"/>',
    "lang": '<circle cx="12" cy="12" r="10"/><path d="M2 12h20"/><path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"/>',
}


def sprite():
    inner = "".join('<symbol id="i-%s" viewBox="0 0 24 24">%s</symbol>' % (k, v) for k, v in ICONS.items())
    return '<svg xmlns="http://www.w3.org/2000/svg" width="0" height="0" style="position:absolute" aria-hidden="true" focusable="false">%s</svg>' % inner


def ic(name, cls=""):
    c = "i %s" % cls if cls else "i"
    return '<svg class="%s" aria-hidden="true" focusable="false"><use href="#i-%s"/></svg>' % (c, name)


def arrow():
    return ic("arrow", "i-flip")


# ---- shared content -------------------------------------------------------
COMPANY = lambda: t("شركة التفاني للاتصالات والتقنية", "Tafani Telecommunications & Technology")

NAV = [
    ("home", ("الرئيسية", "Home")),
    ("services", ("الخدمات", "Services")),
    ("about", ("من نحن", "About")),
    ("blog", ("المدونة", "Blog")),
    ("careers", ("الوظائف", "Careers")),
]

PARTNERS = [
    ("1stnet", "1st Net"), ("primo-tech", "Primo Tech"), ("alkafaa", "Alkafaa"), ("digital-impulse", "Digital Impulse"),
    ("almadar", "Almadar"), ("alriyada", "Alriyada"), ("giga", "Giga"), ("libya-phone", "Libya Phone"),
    ("libyana", "Libyana"), ("zajel", "Zajel"), ("ltt", "LTT"), ("connectly", "Connectly"),
]

STATS = [  # number, suffix, label (taken from the old About page: 9 / 4000+ / 22 / 12000+)
    (9, "", ("مشاريع", "Projects")),
    (4000, "+", ("عملاء", "Customers")),
    (22, "", ("شركات", "Companies")),
    (12000, "+", ("مستخدمون", "Users")),
]

SERVICES = [
    {
        "id": "e-voucher", "tag": "E-Voucher", "img": "assets/img/pos-machine.webp",
        "title": ("القسائم الإلكترونية", "Electronic vouchers"),
        "text": ("خدمات مبتكرة توفر وقت وجهد العملاء، وتتماشى مع تطلعاتهم المتجددة واحتياجاتهم المتنوعة.",
                 "Innovative services that save customers time and effort and keep pace with their changing expectations and varied needs."),
        "ticks": [("قسائم وشحن رقمي لمزوّدي الاتصالات والإنترنت", "Digital vouchers and top-ups for telecom and internet providers"),
                  ("تسليم سريع وسهل الاستخدام", "Fast, easy-to-use delivery"),
                  ("وصول واسع عبر شبكة من الموزعين", "Wide reach through a network of distributors")],
        "feats": [("phone", "f-purple", ("قسائم رقمية", "Digital vouchers"), ("قسائم وشحن لمزوّدي الخدمة بصيغة رقمية.", "Vouchers and top-ups for service providers, in digital form.")),
                  ("bolt", "f-cyan", ("تسليم سريع", "Fast delivery"), ("يصل الرصيد أو القسيمة إلى العميل بسهولة.", "The balance or voucher reaches the customer with ease.")),
                  ("users", "f-green", ("شبكة موزعين", "Distributor network"), ("موزعون يقرّبون الخدمة من العملاء.", "Distributors who bring the service closer to customers.")),
                  ("chart", "f-pink", ("سجل وتقارير", "Records and reports"), ("سجل واضح لكل عملية يسهل مراجعته.", "A clear record of every transaction, easy to review."))],
    },
    {
        "id": "e-payment", "tag": "E-Payment", "img": "assets/img/card-notes-coins.webp",
        "title": ("الدفع الإلكتروني", "Electronic payments"),
        "text": ("إن كنت تحتاج إلى تسديد فاتورة أو شراء منتجات لتفعيل متجرك الإلكتروني وزيادة مبيعاتك، فبإمكانك اختيار إحدى بوابات الدفع المناسبة.",
                 "Whether you need to pay a bill or buy products to launch your online store and grow your sales, you can choose a suitable payment gateway."),
        "ticks": [("تسديد الفواتير بسهولة", "Pay bills with ease"),
                  ("بوابات دفع للمتاجر الإلكترونية", "Payment gateways for online stores"),
                  ("حلول آمنة وموثوقة", "Secure, dependable solutions")],
        "feats": [("card", "f-purple", ("تسديد الفواتير", "Bill payment"), ("ادفع فواتيرك من مكان واحد.", "Pay your bills from one place.")),
                  ("globe", "f-cyan", ("بوابات للمتاجر", "Store gateways"), ("بوابات دفع تناسب المتاجر الإلكترونية.", "Payment gateways that suit online stores.")),
                  ("lock", "f-green", ("الأمان", "Security"), ("حلول مبنية على الأمان والموثوقية.", "Solutions built on security and reliability.")),
                  ("chart", "f-pink", ("متابعة المدفوعات", "Payment tracking"), ("رؤية واضحة للمدفوعات والطلبات.", "A clear view of payments and orders."))],
    },
    {
        "id": "it-solutions", "tag": "IT solutions", "img": "assets/img/charts-stats.webp",
        "title": ("الحلول التقنية", "IT solutions"),
        "text": ("تقديم حلول آمنة لإدارة البيانات السحابية وحلول الاتصالات لمساعدة أعمالكم التجارية على أداء مهامها الأساسية على أكمل وجه.",
                 "Secure cloud data management and communications solutions that help your business perform its core tasks at their best."),
        "ticks": [("إدارة آمنة للبيانات السحابية", "Secure cloud data management"),
                  ("حلول الاتصالات", "Communications solutions"),
                  ("دعم لمهام عملك الأساسية", "Support for your core business tasks")],
        "feats": [("cloud", "f-purple", ("بيانات سحابية", "Cloud data"), ("إدارة بيانات شركتك على السحابة بأمان.", "Manage your company's data in the cloud, securely.")),
                  ("chat", "f-cyan", ("حلول الاتصالات", "Communications"), ("حلول تربط فريقك بعملائك.", "Solutions that connect your team and your customers.")),
                  ("shield", "f-green", ("حماية البيانات", "Data protection"), ("ضوابط تحمي معلومات عملك.", "Controls that protect your business information.")),
                  ("case", "f-pink", ("دعم الأعمال", "Business support"), ("تقنية تخدم مهامك الأساسية.", "Technology that serves your core tasks."))],
    },
]

ARTICLES = [
    {
        "slug": "cloud-data-checklist", "cat": "it", "tag": "IT Solutions", "cv": "cv-it",
        "title": ("خمسة أسئلة قبل نقل بياناتك إلى السحابة", "Five questions to ask before moving your data to the cloud"),
        "excerpt": ("قائمة قصيرة تجيب عنها قبل اختيار المزوّد أو نقل أي ملف.", "A short checklist to work through before you choose a provider or move a single file."),
        "intro": ("يمكن للتخزين السحابي أن يجعل بياناتك أسهل في الوصول وأسهل في الحماية، لكن ذلك لا يتحقق إلا بخطة واضحة. قبل أن تختار مزوّداً أو تنقل أي ملف، أجب عن هذه الأسئلة الخمسة.",
                  "Cloud storage can make your data easier to reach and easier to protect, but only when the move is planned. Before you choose a provider or move a single file, answer these five questions."),
        "list": [("ما البيانات التي ستنقلها، وما مدى حساسيتها؟ فسجلات العملاء تحتاج عناية أكبر من صور الإعلانات.", "What data are you moving, and how sensitive is it? Customer records need more care than marketing images."),
                 ("من يحتاج إلى الوصول، وإلى ماذا؟ امنح كل شخص الصلاحيات التي تتطلبها مهمته فقط.", "Who needs access, and to what? Give each person only the access their job requires."),
                 ("كيف ستُحفظ نسخ احتياطية من البيانات، وبأي سرعة يمكنك استعادتها إذا حدث خلل؟", "How will the data be backed up, and how quickly can you restore it if something goes wrong?"),
                 ("ماذا يحدث عند انقطاع الاتصال بالإنترنت؟ حدّد المهام التي يجب أن تستمر في العمل.", "What happens when the internet connection drops? Decide which tasks must keep working."),
                 ("من المسؤول عن الأمان يومياً؟ سمِّ شخصاً بعينه، لا فريقاً فقط.", "Who is responsible for security day to day? Name a person, not just a team.")],
        "after": None,
        "callout": ("دوّن الإجابات؛ فهي تصبح قائمة تقارن بها المزوّدين وتدرّب عليها فريقك.", "Write the answers down. They become the checklist you use to compare providers and to train your team."),
        "closing": ("وإن رغبت في مناقشة ذلك، يسعد فريقنا بمساعدتك في التفكير في حلول إدارة البيانات السحابية وحلول الاتصالات المناسبة لعملك.",
                    "If you would like to talk it through, our team can help you think about the cloud data management and communications solutions that suit your business."),
    },
    {
        "slug": "how-e-vouchers-work", "cat": "ev", "tag": "E-Voucher", "cv": "cv-ev",
        "title": ("كيف تعمل القسائم الإلكترونية خطوة بخطوة", "How e-vouchers work, step by step"),
        "excerpt": ("من المزوّد إلى هاتف العميل، دون بطاقات تُطبع ولا شحنات.", "From the provider to the customer's phone, with no cards to print and nothing to ship."),
        "intro": ("القسيمة الإلكترونية رمز أو رصيد يُباع ويُسلَّم رقمياً. تؤدي عمل بطاقة الشحن المطبوعة، من دون طباعة أو شحن أو تخزين.",
                  "An e-voucher is a code or a balance that is sold and delivered digitally. It does the job of a printed scratch card without the printing, shipping or storage."),
        "list": [("يصدر المزوّد الرصيد أو الخدمة التي تمثّلها القسيمة.", "The provider issues the credit or service that the voucher represents."),
                 ("يبيعها موزّع أو منصة إلى العميل.", "A distributor or platform sells it to the customer."),
                 ("يستلم العميل الرمز أو الرصيد فوراً.", "The customer receives the code or balance right away."),
                 ("يفعّله العميل لدى المزوّد ويستخدم الخدمة.", "The customer redeems it with the provider and uses the service.")],
        "after": ("بالنسبة للمزوّدين، يلغي ذلك الطباعة والنقل. وبالنسبة للعملاء، لا شيء يُحمل ولا شيء يضيع. ولأن كل عملية بيع تُسجَّل إلكترونياً، يستطيع الطرفان التحقق مما بيع ومتى.",
                  "For providers, this removes printing and transport. For customers, there is nothing to carry and nothing to lose. Because every sale is recorded electronically, both sides can check what was sold and when."),
        "callout": ("كلما قلّت الخطوات بين المزوّد والعميل، قلّت المواضع التي قد يحدث فيها خطأ.", "The fewer steps between the provider and the customer, the fewer places for things to go wrong."),
        "closing": ("خدمة القسائم الإلكترونية من التفاني مبنية على هذا المسار تماماً. تواصل معنا لتعرف كيف تناسب عملك أو متجرك.",
                    "Tafani's e-voucher service is built around exactly this flow. Get in touch to find out how it could work for your business or your shop."),
    },
    {
        "slug": "choosing-a-payment-gateway", "cat": "ep", "tag": "E-Payment", "cv": "cv-ep",
        "title": ("كيف تختار بوابة الدفع المناسبة لمتجرك الإلكتروني", "Choosing a payment gateway for your online store"),
        "excerpt": ("أربعة أمور تقارن بينها قبل أن تربط متجرك بوسيلة تحصيل المدفوعات.", "Four things to compare before you connect your store to a way of getting paid."),
        "intro": ("بوابة الدفع تربط متجرك بالطرق التي يفضّل عملاؤك الدفع بها. والخيار الأنسب يعتمد على عملائك وطبيعة عملك، لذا قارن بين هذه الأمور الأربعة أولاً.",
                  "A payment gateway connects your store to the ways your customers want to pay. The right one depends on your customers and your business, so compare these four things first."),
        "list": [("ما طرق الدفع التي يستخدمها عملاؤك فعلاً؟", "Which payment methods do your customers actually use?"),
                 ("كم تستغرق المبالغ حتى تصل إليك، وكم تكلّف كل عملية دفع؟", "How quickly does the money reach you, and what does each payment cost?"),
                 ("ما مدى سهولة ربط البوابة بمتجرك واختبارها؟", "How easy is it to connect to your store, and to test?"),
                 ("هل تتوفر مساعدة عند حدوث مشكلة، وكيف يمكنك الوصول إليها؟", "Is there help when something goes wrong, and how do you reach it?")],
        "after": None,
        "callout": ("جرّب بضع طلبات صغيرة قبل الإطلاق. عملية دفع فاشلة تكتشفها بنفسك لا تكلّفك شيئاً، أما التي يكتشفها عميلك فتكلّفك عملية بيع.",
                    "Test with a few small orders before you launch. A failed payment you find yourself costs nothing; one your customer finds costs a sale."),
        "closing": ("يمكن للتفاني مساعدتك في اختيار بوابة الدفع المناسبة لمتجرك. أرسل لنا رسالة لنبدأ.",
                    "Tafani can help you choose among the payment gateways that suit your store. Send us a message to get started."),
    },
]

JOBS = [
    (("التصميم", "Design"), ("مصمم جرافيك", "Graphic designer"),
     ("تصميم الهوية البصرية والمواد التسويقية والمحتوى الرقمي للشركة وخدماتها.", "Create the visual identity, marketing material and digital content for the company and its services.")),
    (("الدعم", "Support"), ("أخصائي دعم العملاء", "Customer support specialist"),
     ("مساعدة العملاء والموزعين عبر البريد الإلكتروني وصفحة الدعم.", "Help customers and distributors by email and through the support page.")),
    (("التقنية", "Technology"), ("مطوّر برمجيات", "Software developer"),
     ("بناء وصيانة تطبيقات الويب والأنظمة الداخلية للشركة.", "Build and maintain the company's web applications and internal systems.")),
]

FAQ = [
    (("ما هي القسيمة الإلكترونية؟", "What is an e-voucher?"),
     ("قسيمة رقمية تحمل رصيداً أو خدمة من مزوّد، تُباع وتُسلَّم إلكترونياً دون بطاقات ورقية.",
      "A digital voucher that carries credit or a service from a provider. It is sold and delivered electronically, with no paper cards.")),
    (("كيف يمكنني تسديد فاتورة؟", "How can I pay a bill?"),
     ("اختر وسيلة الدفع المناسبة من بوابات الدفع المتاحة، أو تواصل مع فريق الدعم ليرشدك.",
      "Choose a suitable payment method from the gateways available, or contact our support team and we will guide you.")),
    (("كيف أصبح موزّعاً؟", "How do I become a distributor?"),
     ("أرسل لنا طلباً عبر صفحة الدعم والتواصل وسيتواصل معك فريقنا.",
      "Send us a request through the support and contact page and our team will get back to you.")),
    (("كيف أتواصل مع الدعم الفني؟", "How do I reach technical support?"),
     ("عبر البريد الإلكتروني أو نموذج التواصل في صفحة الدعم.", "By email or through the contact form on the support page.")),
]

AREAS = {
    "tripoli": ("طرابلس", "Tripoli", [("سوق الجمعة", "Souq Al-Juma"), ("طرابلس المركز", "Tripoli Center"), ("قوط الشعال", "Gout Al-Shaal")]),
    "benghazi": ("بنغازي", "Benghazi", []),
    "sebha": ("سبها", "Sebha", []),
}


# ---- page frame -----------------------------------------------------------
def layout(key, title, desc, main, slug=None):
    other = "en" if LANG == "ar" else "ar"
    switch = rel(CUR, path_of(other, key, slug))
    nav_key = "blog" if key == "article" else key
    nav = "".join(
        '<a href="%s"%s>%s</a>' % (href(k), ' aria-current="page"' if k == nav_key else "", t(*lab))
        for k, lab in NAV
    )
    footer = footer_html()
    d = "rtl" if LANG == "ar" else "ltr"
    full_title = "%s | %s" % (title, COMPANY()) if key != "home" else COMPANY()
    robots = '<meta name="robots" content="noindex, nofollow">\n' if DEMO else ""
    return f'''<!DOCTYPE html>
<html lang="{LANG}" dir="{d}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(full_title)}</title>
<meta name="description" content="{E(desc)}">
<meta name="theme-color" content="#7038ff">
{robots}<meta property="og:type" content="website">
<meta property="og:title" content="{E(full_title)}">
<meta property="og:description" content="{E(desc)}">
<link rel="icon" href="{A("assets/logos/plain-tafani-logo.svg")}">
<link rel="stylesheet" href="{A("css/site.css")}">
</head>
<body>
{sprite()}
<a class="skip" href="#main">{t("تخطَّ إلى المحتوى", "Skip to content")}</a>
<header class="site-header">
  <div class="bar">
    <a class="brand" href="{href("home")}" aria-label="{E(COMPANY())}">{img("assets/logos/tafani-logo.svg", "")}</a>
    <nav class="nav" id="nav" aria-label="{t("القائمة الرئيسية", "Main menu")}">{nav}</nav>
    <div class="bar-actions">
      <a class="lang" href="{switch}" hreflang="{other}" lang="{other}">{ic("lang")}{"English" if LANG == "ar" else "العربية"}</a>
      <a class="btn btn-dark btn-sm" href="{href("contact")}">{t("الدعم الفني", "Support")}</a>
      <button class="menu-btn" type="button" aria-label="{t("القائمة", "Menu")}" aria-expanded="false" aria-controls="nav">{ic("menu", "i-open")}{ic("close", "i-close")}</button>
    </div>
  </div>
</header>
<main id="main">
{main}
</main>
{footer}
<script src="{A("js/gradient.js")}"></script>
<script src="{A("js/site.js")}"></script>
</body>
</html>
'''


def footer_html():
    demo = ""
    if DEMO:
        demo = '<span>%s</span>' % t("هذا الموقع تصميم تجريبي ضمن معرض أعمال، وليس الموقع الرسمي لشركة التفاني.",
                                     "This is a portfolio design concept, not the official Tafani website.")
    sv = "".join('<li><a href="%s">%s</a></li>' % (href("services", frag="#" + s["id"]), E(s["tag"])) for s in SERVICES)
    return f'''<footer class="site-footer">
  <div class="wrap">
    <div class="foot-grid">
      <div class="foot-brand">
        {img("assets/logos/tafani-logo.svg", COMPANY())}
        <p>{t("شركة التفاني للاتصالات والتقنية: خدمات تقنية وحلول لطرق الدفع.", "Tafani Telecommunications & Technology: technology services and payment solutions.")}</p>
      </div>
      <div>
        <h4>{t("الشركة", "Company")}</h4>
        <ul>
          <li><a href="{href("about")}">{t("من نحن", "About us")}</a></li>
          <li><a href="{href("careers")}">{t("الوظائف", "Careers")}</a></li>
          <li><a href="{href("blog")}">{t("المدونة", "Blog")}</a></li>
        </ul>
      </div>
      <div>
        <h4>{t("الخدمات", "Services")}</h4>
        <ul>{sv}</ul>
      </div>
      <div>
        <h4>{t("تواصل معنا", "Contact us")}</h4>
        <a class="foot-mail" href="mailto:{EMAIL}">{ic("mail")}<span dir="ltr">{EMAIL}</span></a>
        <ul>
          <li><a href="{href("contact")}">{t("الدعم والموزعين", "Support and distributors")}</a></li>
          <li><a href="{href("services", frag="#faq")}">{t("الأسئلة الشائعة", "FAQ")}</a></li>
        </ul>
        <div class="soc"><a href="{FACEBOOK}" aria-label="Facebook" rel="noopener">{ic("facebook")}</a></div>
      </div>
    </div>
    <div class="copy"><span>&copy; {YEAR} {COMPANY()}. {t("جميع الحقوق محفوظة.", "All rights reserved.")}</span>{demo}</div>
  </div>
</footer>'''


def hero_bg():
    return '<div class="hero-bg" aria-hidden="true"><canvas id="gradient-canvas"></canvas></div>'


def banner(crumb, title, lede, art="", compact=False, tag=""):
    crumbs = '<nav class="crumbs" aria-label="%s"><a href="%s">%s</a><span class="sep" aria-hidden="true">/</span><span>%s</span></nav>' % (
        t("مسار التنقل", "Breadcrumb"), href("home"), t("الرئيسية", "Home"), crumb)
    art_html = '<div class="banner-art">%s</div>' % art if art else ""
    grid = "banner-grid" if art else "wrap"
    return f'''<section class="banner{" compact" if compact else ""}">
  {hero_bg()}
  <div class="wrap banner-grid" style="{"" if art else "grid-template-columns:1fr"}">
    <div>
      {crumbs}
      {('<span class="tag" style="margin-top:14px">%s</span>' % E(tag)) if tag else ""}
      <h1>{title}</h1>
      <p class="lede">{lede}</p>
    </div>
    {art_html}
  </div>
</section>'''


def sec_head(kicker, h2, p="", center=False):
    return f'''<div class="sec-head{" center" if center else ""}">
  <div class="kicker">{kicker}</div>
  <h2>{h2}</h2>
  {"<p>%s</p>" % p if p else ""}
</div>'''


def cta_block(h2, p, primary_key="contact", primary=None, secondary=None):
    primary = primary or t("تواصل معنا", "Contact us")
    sec = ""
    if secondary:
        sec = '<a class="btn btn-ghost" href="%s">%s</a>' % (secondary[1], secondary[0])
    return f'''<section class="cta-wrap">
  <div class="wrap">
    <div class="cta">
      <h2>{h2}</h2>
      <p>{p}</p>
      <div class="hero-actions"><a class="btn btn-light" href="{href(primary_key)}">{primary}{arrow()}</a>{sec}</div>
    </div>
  </div>
</section>'''


def faq_block():
    items = "".join(
        '<details><summary>%s%s</summary><p>%s</p></details>' % (t(*q), ic("plus"), t(*a)) for q, a in FAQ
    )
    return f'''<section class="section tint" id="faq">
  <div class="wrap">
    {sec_head(t("الأسئلة الشائعة", "FAQ"), t("أسئلة يطرحها عملاؤنا", "Questions our customers ask"), center=True)}
    <div class="faq">{items}</div>
  </div>
</section>'''


def stat_item(n, suffix, label):
    shown = "{:,}".format(n) + suffix
    return '<div class="stat"><span class="bar-s"></span><span class="n" data-count="%d" data-suffix="%s">%s</span><span class="l">%s</span></div>' % (n, suffix, shown, t(*label))


def news_card(a, filterable=False):
    data = ' data-cat="%s"' % a["cat"] if filterable else ""
    return f'''<article class="news-card"{data}>
  <div class="cover {a["cv"]}"><span class="tag">{E(a["tag"])}</span></div>
  <div class="news-body">
    <h3><a href="{href("article", a["slug"])}">{t(*a["title"])}</a></h3>
    <p>{t(*a["excerpt"])}</p>
    <div class="news-meta">{t("قراءة دقيقتين", "2 min read")}</div>
  </div>
  <span class="go" aria-hidden="true">{arrow()}</span>
</article>'''


# ---- pages -----------------------------------------------------------------
def page_home():
    stats = "".join(stat_item(n, s, l) for n, s, l in STATS)
    services = ""
    for i, s in enumerate(SERVICES):
        ticks = "".join("<li>%s<span>%s</span></li>" % (ic("check"), t(*x)) for x in s["ticks"])
        services += f'''<article class="svc{" flip" if i == 1 else ""}" id="{s["id"]}">
  <div class="svc-copy">
    <span class="tag">{E(s["tag"])}</span>
    <h3>{t(*s["title"])}</h3>
    <p>{t(*s["text"])}</p>
    <ul class="ticks">{ticks}</ul>
    <a class="link-arrow" href="{href("services", frag="#" + s["id"])}">{t("تعرّف على الخدمة", "Learn more")}{arrow()}</a>
  </div>
  <div class="svc-art">{img(s["img"], "")}</div>
</article>'''
    logos = "".join('<div class="logo-tile">%s</div>' % img("assets/partners/%s.webp" % f, n) for f, n in PARTNERS)
    news = "".join(news_card(a) for a in ARTICLES)
    return layout("home",
        t("الرئيسية", "Home"),
        t("شركة التفاني للاتصالات والتقنية: خدمات تقنية وحلول لطرق الدفع، من القسائم الإلكترونية إلى الدفع الإلكتروني والحلول التقنية.",
          "Tafani Telecommunications & Technology: technology services and payment solutions, from e-vouchers to electronic payments and IT solutions."),
        f'''<section class="hero">
  {hero_bg()}
  <div class="wrap hero-grid">
    <div>
      <span class="pill">{t("الاتصالات والمدفوعات والحلول التقنية", "Telecom, payments and IT solutions")}</span>
      <h1>{t("طرق دفع سهلة،<br>جودة تواصل", "Easy payments.<br>Quality communication.")}</h1>
      <p class="lede">{t("شركة التفاني من الشركات الرائدة في هذا المجال، تقدّم الخدمات التقنية وحلولاً لطرق الدفع.", "Tafani is a leading company in its field, providing technology services and payment solutions.")}</p>
      <div class="hero-actions">
        <a class="btn btn-dark" href="{href("contact")}">{t("تواصل معنا", "Contact us")}</a>
        <a class="btn btn-ghost" href="{href("services")}">{t("اكتشف خدماتنا", "Explore our services")}{arrow()}</a>
      </div>
    </div>
    <div class="hero-art">{img("assets/img/hero-devices.svg", "")}</div>
  </div>
</section>

<div class="wrap stats-wrap"><div class="stats">{stats}</div></div>

<section class="section tight">
  <div class="wrap">
    <div class="statement">
      <span class="tag">{t("رؤيتنا", "Our vision")}</span>
      <p>{t("<strong>التفاني</strong> اسمٌ على مسمّى: كل تركيزها في تحقيق الغايات، وإبقاء العين على الأهداف، والتواصل مع الطموحات، وقياس النتائج بدقة، بما يوفّر خدمات عالية التأثير في قطاع الاتصالات والتقنية.",
            "<strong>Tafani</strong> means dedication, and the company lives up to its name: it works to achieve goals, keeps its eye on objectives, connects with ambitions and measures results precisely, so its services have real impact in telecommunications and technology.")}</p>
    </div>
  </div>
</section>

<section class="section" id="services">
  <div class="wrap">
    {sec_head(t("خدماتنا", "Our services"), t("خدمات تقنية وحلول دفع تناسب أعمالك", "Technology services and payment solutions built around your business"),
              t("ثلاث خدمات رئيسية تجمع بين سهولة الاستخدام والأمان والموثوقية.", "Three core services that combine ease of use, security and reliability."))}
    <div class="svc-list">{services}</div>
  </div>
</section>

<section class="section tight" id="partners">
  <div class="wrap">
    <div class="partners-card">
      {sec_head(t("شركاؤنا", "Our partners"), t("مزوّدو الخدمة الذين نعمل معهم", "The providers we work with"), center=True)}
      <div class="logos">{logos}</div>
    </div>
  </div>
</section>

<section class="section" id="blog">
  <div class="wrap">
    {sec_head(t("المدونة", "Blog"), t("أحدث المقالات", "Latest articles"), t("مقالات تشرح خدماتنا وتساعدك على اتخاذ القرار الأنسب.", "Articles that explain our services and help you decide what suits you."))}
    <div class="cards-3">{news}</div>
    <p style="margin-top:36px;text-align:center"><a class="btn btn-ghost" style="color:var(--blue)" href="{href("blog")}">{t("عرض المزيد", "View more")}</a></p>
  </div>
</section>

{cta_block(t("هل أنت جاهز لتبسيط مدفوعاتك وتقنيتك؟", "Ready to simplify your payments and technology?"),
           t("فريقنا جاهز للإجابة عن استفساراتك وبدء العمل معك.", "Our team is ready to answer your questions and start working with you."),
           secondary=(t("انضم إلى الفريق", "Join the team"), href("careers")))}''')


def page_services():
    blocks = ""
    for i, s in enumerate(SERVICES):
        ticks = "".join("<li>%s<span>%s</span></li>" % (ic("check"), t(*x)) for x in s["ticks"])
        feats = "".join(
            '<div class="feat %s"><span class="ic">%s</span><h4>%s</h4><p>%s</p></div>' % (cls, ic(icon), t(*ti), t(*tx))
            for icon, cls, ti, tx in s["feats"])
        blocks += f'''<section class="svc-detail" id="{s["id"]}">
  <div class="wrap">
    <div class="svc-list"><article class="svc{" flip" if i == 1 else ""}">
      <div class="svc-copy">
        <span class="tag">{E(s["tag"])}</span>
        <h2>{t(*s["title"])}</h2>
        <p>{t(*s["text"])}</p>
        <ul class="ticks">{ticks}</ul>
        <a class="btn btn-primary" href="{href("contact")}">{t("اطلب هذه الخدمة", "Ask about this service")}{arrow()}</a>
      </div>
      <div class="svc-art">{img(s["img"], "")}</div>
    </article></div>
    <div class="feat-grid">{feats}</div>
  </div>
</section>'''
    steps = [(t("تواصل معنا", "Get in touch"), t("أخبرنا عن احتياجاتك وطبيعة عملك.", "Tell us about your needs and your business.")),
             (t("نجهّز الخدمة", "We set it up"), t("يجهّز فريقنا التقني الخدمة المناسبة لك.", "Our technical team prepares the right service for you.")),
             (t("ابدأ العمل", "Go live"), t("تبدأ باستخدام الخدمة ونبقى بجانبك عند الحاجة.", "You start using the service and we stay by your side when you need us."))]
    steps_html = "".join('<div class="step"><span class="num">%d</span><h3>%s</h3><p>%s</p></div>' % (i + 1, a, b) for i, (a, b) in enumerate(steps))
    return layout("services",
        t("الخدمات", "Services"),
        t("خدمات التفاني: القسائم الإلكترونية، والدفع الإلكتروني، والحلول التقنية.", "Tafani services: electronic vouchers, electronic payments and IT solutions."),
        banner(t("الخدمات", "Services"), t("خدماتنا", "Our services"),
               t("خدمات تقنية وحلول دفع مصمّمة لتسهّل أعمالك.", "Technology services and payment solutions designed to make your business easier."), compact=True)
        + f'<div style="padding-top:64px">{blocks}</div>'
        + f'''<section class="section tint">
  <div class="wrap">
    {sec_head(t("كيف نعمل", "How it works"), t("ثلاث خطوات للبدء", "Three steps to get started"), center=True)}
    <div class="steps">{steps_html}</div>
  </div>
</section>'''
        + faq_block()
        + cta_block(t("لنبدأ بالحديث عن عملك", "Let's talk about your business"),
                    t("أخبرنا ما تحتاجه وسنقترح عليك الخدمة المناسبة.", "Tell us what you need and we will suggest the right service.")))


def page_about():
    stats = "".join(stat_item(n, s, l) for n, s, l in STATS)
    pillars = [
        (t("تحقيق الغايات", "Achieving goals"), t("نبدأ من الغاية ونعمل بخطوات واضحة لبلوغها.", "We start from the goal and work in clear steps to reach it.")),
        (t("إبقاء العين على الأهداف", "Eyes on objectives"), t("نركّز على ما يهم العميل ولا نشتّت الجهد.", "We focus on what matters to the customer and do not scatter our effort.")),
        (t("التواصل مع الطموحات", "Connecting with ambitions"), t("نصغي لطموحات عملائنا وشركائنا ونبني حلولاً تناسبها.", "We listen to the ambitions of customers and partners and build solutions to match.")),
        (t("قياس النتائج بدقة", "Measuring precisely"), t("نتابع الأداء بالأرقام لنحسّن خدماتنا باستمرار.", "We track performance in numbers so we can keep improving our services.")),
    ]
    pillars_html = "".join('<div class="pillar"><span class="badge"></span><h3>%s</h3><p>%s</p></div>' % p for p in pillars)
    what = "".join(
        '<a href="%s"><span>%s<small>%s</small></span>%s</a>' % (href("services", frag="#" + s["id"]), E(s["tag"]), t(*s["title"]), arrow())
        for s in SERVICES)
    art = '<div class="plate">%s</div>' % img("assets/logos/tafani-plain-log-with-services-text.svg", "")
    return layout("about",
        t("من نحن", "About us"),
        t("تعرّف على شركة التفاني للاتصالات والتقنية: هدفنا ومهمتنا ومبادئنا.", "Get to know Tafani Telecommunications & Technology: our goal, our mission and our principles."),
        banner(t("من نحن", "About us"), t("من نحن؟", "About us"),
               t("شركة التفاني من الشركات الرائدة في هذا المجال، تقدّم الخدمات التقنية وحلولاً لطرق الدفع.", "Tafani is a leading company in its field, providing technology services and payment solutions."),
               art=art, compact=True)
        + f'''<section class="section">
  <div class="wrap split">
    <div class="art">{img("assets/img/steps-flag.webp", "")}</div>
    <div>
      <div class="kicker">{t("هدفنا", "Our goal")}</div>
      <h2>{t("طرق دفع سهلة وجودة تواصل للجميع", "Easy payments and quality communication, for everyone")}</h2>
      <p>{t("نعمل على أن تكون طرق الدفع سهلة، وأن يكون التواصل بجودة عالية، لعملائنا وشركائنا على حد سواء.", "We work to make payment methods easy and communication high in quality, for our customers and partners alike.")}</p>
    </div>
  </div>
</section>

<section class="section tight">
  <div class="wrap">
    <div class="statement">
      <span class="tag">{t("مهمتنا", "Our mission")}</span>
      <p>{t("مهمتنا أن نوفّر خدمات عالية التأثير في قطاع الاتصالات والتقنية، من خلال تحقيق الغايات، وإبقاء العين على الأهداف، والتواصل مع الطموحات، وقياس النتائج بدقة.",
            "Our mission is to provide high-impact services in telecommunications and technology by achieving goals, keeping our eye on objectives, connecting with ambitions and measuring results precisely.")}</p>
    </div>
  </div>
</section>

<section class="section tight">
  <div class="wrap">
    {sec_head(t("التفاني بالأرقام", "Tafani in numbers"), t("ما نعمل عليه اليوم", "What we work on today"), center=True)}
    <div class="stats flat">{stats}</div>
  </div>
</section>

<section class="section tint">
  <div class="wrap">
    {sec_head(t("كيف نعمل", "How we work"), t("أربعة مبادئ توجّه عملنا", "Four principles that guide our work"), center=True)}
    <div class="cols-4">{pillars_html}</div>
  </div>
</section>

<section class="section">
  <div class="wrap what">
    <div class="what-art">{img("assets/img/charts-stats.webp", "")}</div>
    <div>
      {sec_head(t("ما نقدمه", "What we do"), t("ثلاث خدمات، هدف واحد", "Three services, one aim"), t("نجمع بين الدفع والتواصل والتقنية في خدمات يسهل استخدامها.", "We bring payments, communication and technology together in services that are easy to use."))}
      <div class="what-list">{what}</div>
    </div>
  </div>
</section>

{cta_block(t("هل تريد العمل معنا؟", "Want to work with us?"), t("تعرّف على الوظائف المتاحة وانضم إلى فريق التفاني.", "See the open positions and join the Tafani team."), primary_key="careers", primary=t("تصفّح الوظائف", "See open positions"))}''')


def page_blog():
    chips = [("all", t("الكل", "All")), ("it", "IT Solutions"), ("ev", "E-Voucher"), ("ep", "E-Payment")]
    chips_html = "".join('<button class="chip" type="button" data-filter="%s" aria-pressed="%s">%s</button>' % (k, "true" if k == "all" else "false", E(l)) for k, l in chips)
    cards = "".join(news_card(a, filterable=True) for a in ARTICLES)
    return layout("blog",
        t("المدونة", "Blog"),
        t("مقالات من التفاني تشرح القسائم الإلكترونية والدفع الإلكتروني والحلول التقنية.", "Articles from Tafani explaining e-vouchers, electronic payments and IT solutions."),
        banner(t("المدونة", "Blog"), t("المدونة", "Blog"),
               t("مقالات تشرح خدماتنا وتساعدك على اتخاذ القرار الأنسب.", "Articles that explain our services and help you decide what suits you."), compact=True)
        + f'''<section class="section">
  <div class="wrap">
    <div class="filters" role="group" aria-label="{t("تصفية المقالات", "Filter articles")}">{chips_html}</div>
    <div class="cards-3">{cards}</div>
  </div>
</section>'''
        + cta_block(t("هل لديك سؤال؟", "Have a question?"), t("اكتب لنا وسنجيبك.", "Write to us and we will answer.")))


def page_article(a):
    lst = "".join("<li>%s</li>" % t(*x) for x in a["list"])
    after = "<p>%s</p>" % t(*a["after"]) if a["after"] else ""
    others = [x for x in ARTICLES if x["slug"] != a["slug"]]
    related = "".join(news_card(x) for x in others)
    return layout("article", t(*a["title"]),
        t(*a["excerpt"]),
        banner(t("المدونة", "Blog"), t(*a["title"]), t(*a["excerpt"]), compact=True, tag=a["tag"])
        + f'''<section class="section">
  <article class="article">
    <div class="meta"><span>{t("قراءة دقيقتين", "2 min read")}</span><span aria-hidden="true">&middot;</span><span>{t("شركة التفاني", "Tafani")}</span></div>
    <p>{t(*a["intro"])}</p>
    <ol>{lst}</ol>
    {after}
    <div class="callout"><p>{t(*a["callout"])}</p></div>
    <p>{t(*a["closing"])}</p>
    <p style="margin-top:28px"><a class="btn btn-primary" href="{href("contact")}">{t("تواصل معنا", "Contact us")}{arrow()}</a></p>
  </article>
</section>
<section class="section tint">
  <div class="wrap">
    {sec_head(t("المدونة", "Blog"), t("مقالات أخرى", "More articles"))}
    <div class="cards-3" style="grid-template-columns:repeat(2,minmax(0,1fr))">{related}</div>
  </div>
</section>''', slug=a["slug"])


def field(label, name, kind="text", required=False, full=False, extra="", err=None):
    err = err or t("هذا الحقل مطلوب", "This field is required")
    star = " *" if required else ""
    inp = ('<textarea id="%s" name="%s"%s></textarea>' % (name, name, " required" if required else "")) if kind == "textarea" else \
          '<input id="%s" name="%s" type="%s"%s%s>' % (name, name, kind, " required" if required else "", extra)
    return '<div class="field%s"><label for="%s">%s%s</label>%s<span class="err" role="alert">%s</span></div>' % (
        " full" if full else "", name, label, star, inp, err)


def page_careers():
    jobs = ""
    for tag, title, text in JOBS:
        jobs += f'''<article class="job">
  <span class="tag">{t(*tag)}</span>
  <h3>{t(*title)}</h3>
  <p>{t(*text)}</p>
  <a class="btn btn-primary btn-sm" href="#apply" data-role="{E(t(*title))}">{t("قدّم طلبك", "Apply now")}{arrow()}</a>
</article>'''
    roles = "".join('<option value="%s">%s</option>' % (E(t(*ti)), E(t(*ti))) for _, ti, _ in JOBS)
    roles += '<option value="%s">%s</option>' % (t("طلب عام", "General application"), t("طلب عام", "General application"))
    form = f'''<form class="form-card" id="apply" data-mailto="{EMAIL}" data-subject="{t("طلب توظيف", "Job application")}" data-ok="{t("سيُفتح بريدك الإلكتروني الآن. لا تنسَ إرفاق سيرتك الذاتية.", "Your email app is opening. Remember to attach your CV.")}">
  <h3>{t("قدّم طلبك", "Send your application")}</h3>
  <p class="note">{t("املأ النموذج وسيفتح بريدك الإلكتروني برسالة جاهزة. أرفق سيرتك الذاتية قبل الإرسال.", "Fill in the form and your email app will open with a ready message. Attach your CV before you send it.")}</p>
  <div class="fields">
    {field(t("الاسم الكامل", "Full name"), "name", required=True)}
    {field(t("البريد الإلكتروني", "Email"), "email", "email", required=True, err=t("أدخل بريداً إلكترونياً صحيحاً", "Enter a valid email address"))}
    {field(t("رقم الهاتف", "Phone"), "phone", "tel")}
    <div class="field"><label for="role">{t("الوظيفة", "Position")} *</label><select id="role" name="role" required><option value="">{t("اختر الوظيفة", "Choose a position")}</option>{roles}</select><span class="err" role="alert">{t("اختر وظيفة", "Choose a position")}</span></div>
    {field(t("نبذة عنك", "About you"), "message", "textarea", full=True)}
  </div>
  <div class="form-foot">
    <button class="btn btn-primary" type="submit">{t("إرسال", "Send")}{ic("send", "i-flip")}</button>
    <small>{t("لا يتم حفظ بياناتك على هذا الموقع.", "Your details are not stored on this site.")}</small>
  </div>
  <div class="form-status" role="status" hidden></div>
</form>'''
    art = '<div class="plate">%s</div>' % img("assets/img/team-growth.webp", "")
    return layout("careers",
        t("الوظائف", "Careers"),
        t("انضم إلى فريق شركة التفاني للاتصالات والتقنية وتعرّف على الوظائف المتاحة.", "Join the Tafani Telecommunications & Technology team and see the open positions."),
        banner(t("الوظائف", "Careers"), t("انضم إلى الفريق", "Join the team"),
               t("شركة التفاني من الشركات الرائدة في هذا المجال، تقدّم الخدمات التقنية وحلولاً لطرق الدفع.", "Tafani is a leading company in its field, providing technology services and payment solutions."),
               art=art, compact=True)
        + f'''<section class="section">
  <div class="wrap">
    {sec_head(t("الوظائف", "Open positions"), t("الوظائف المتاحة", "Open positions"), t("اختر الوظيفة التي تناسبك وقدّم طلبك.", "Choose the role that suits you and send us your application."))}
    <div class="cards-3">{jobs}</div>
  </div>
</section>
<section class="section tint">
  <div class="wrap" style="max-width:900px">{form}</div>
</section>''')


def page_contact():
    cities = "".join('<option value="%s">%s</option>' % (k, t(ar, en)) for k, (ar, en, _) in AREAS.items())
    areas = {k: [t(a, b) for a, b in v[2]] for k, v in AREAS.items()}
    form = f'''<form class="form-card" data-mailto="{EMAIL}" data-subject="{t("استفسار من الموقع", "Website enquiry")}" data-ok="{t("سيُفتح بريدك الإلكتروني الآن لإرسال رسالتك.", "Your email app is opening so you can send your message.")}">
  <h3>{t("راسلنا", "Send us a message")}</h3>
  <p class="note">{t("يرجى كتابة أي استفسار أو طلب.", "Please write any question or request.")}</p>
  <div class="fields">
    {field(t("الاسم", "Name"), "name", required=True)}
    {field(t("البريد الإلكتروني", "Email"), "email", "email", required=True, err=t("أدخل بريداً إلكترونياً صحيحاً", "Enter a valid email address"))}
    {field(t("الشركة / الجهة", "Company / organization"), "company", full=True)}
    {field(t("الرسالة", "Message"), "message", "textarea", required=True, full=True)}
  </div>
  <div class="form-foot">
    <button class="btn btn-primary" type="submit">{t("إرسال", "Send")}{ic("send", "i-flip")}</button>
    <small>{t("لا يتم حفظ بياناتك على هذا الموقع.", "Your details are not stored on this site.")}</small>
  </div>
  <div class="form-status" role="status" hidden></div>
</form>'''
    info = f'''<div class="info-stack">
  <div class="info"><span class="ic">{ic("mail")}</span><div><h4>{t("البريد الإلكتروني", "Email")}</h4><p><a href="mailto:{EMAIL}" dir="ltr">{EMAIL}</a></p></div></div>
  <div class="info"><span class="ic">{ic("pin")}</span><div><h4>{t("المقر الرئيسي", "Head office")}</h4><p><a href="{MAPS}" rel="noopener">{t("افتح الموقع على خرائط Google", "Open the location in Google Maps")}</a></p></div></div>
  <div class="info"><span class="ic">{ic("facebook")}</span><div><h4>Facebook</h4><p><a href="{FACEBOOK}" rel="noopener">{t("تابعنا على فيسبوك", "Follow us on Facebook")}</a></p></div></div>
</div>'''
    finder = f'''<section class="section tight" id="distributors">
  <div class="wrap">
    <div class="finder" id="finder" data-areas="{E(json.dumps(areas, ensure_ascii=False))}" data-all="{t("كل المناطق", "All areas")}" data-mail="{EMAIL}" data-msg="{E(t("للوصول إلى موزّع في {where}، راسلنا وسنوصلك بالأقرب إليك:", "To find a distributor in {where}, write to us and we will connect you with the nearest one:"))}">
      <h3>{t("ابحث عن موزّع", "Find a distributor")}</h3>
      <p>{t("اختر المدينة والمنطقة وسنساعدك في الوصول إلى الموزع الأقرب.", "Choose your city and area and we will help you reach the nearest distributor.")}</p>
      <div class="fields" style="margin-top:22px">
        <div class="field"><label for="f-city">{t("المدينة", "City")}</label><select id="f-city"><option value="">{t("اختر المدينة", "Choose a city")}</option>{cities}</select></div>
        <div class="field"><label for="f-area">{t("المنطقة", "Area")}</label><select id="f-area" disabled><option value="">{t("كل المناطق", "All areas")}</option></select></div>
      </div>
      <div class="finder-out" id="f-out" hidden aria-live="polite"></div>
    </div>
  </div>
</section>'''
    art = '<div class="plate">%s</div>' % img("assets/img/support.webp", "")
    return layout("contact",
        t("الدعم والموزعين", "Support and distributors"),
        t("تواصل مع فريق الدعم في التفاني أو اعثر على الموزع الأقرب إليك.", "Contact the Tafani support team or find the distributor nearest to you."),
        banner(t("الدعم الفني", "Support"), t("الدعم والموزعين", "Support and distributors"),
               t("اكتب لنا أي استفسار أو طلب، أو اعثر على الموزع الأقرب إليك.", "Send us any question or request, or find the distributor nearest to you."),
               art=art, compact=True)
        + f'''<section class="section">
  <div class="wrap contact-grid">
    {form}
    {info}
  </div>
</section>'''
        + finder
        + faq_block())


def page_404():
    return layout("404", t("الصفحة غير موجودة", "Page not found"),
        t("الصفحة التي تبحث عنها غير موجودة.", "The page you are looking for does not exist."),
        banner(t("خطأ", "Error"), t("الصفحة غير موجودة", "Page not found"), t("ربما نُقلت الصفحة أو أن الرابط غير صحيح.", "The page may have moved, or the link may be wrong."), compact=True)
        + f'''<section class="section"><div class="wrap nf">
  <div class="big">4<span>0</span>4</div>
  <p style="margin:12px 0 28px;color:var(--muted)">{t("يمكنك العودة إلى الصفحة الرئيسية أو التواصل معنا.", "You can go back to the home page or get in touch.")}</p>
  <a class="btn btn-primary" href="{href("home")}">{t("العودة إلى الرئيسية", "Back to home")}{arrow()}</a>
</div></section>''')


# ---- run -----------------------------------------------------------------------
def write(path, content):
    full = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as f:
        f.write(content)


def main():
    global LANG, CUR
    # remove previously generated pages so renamed pages do not linger
    for d in ("", "en"):
        base = os.path.join(ROOT, d)
        for name in list(PAGES.values()):
            p = os.path.join(base, name)
            if os.path.exists(p):
                os.remove(p)
    for d in ("blog", "en/blog"):
        shutil.rmtree(os.path.join(ROOT, d), ignore_errors=True)

    count = 0
    for LANG in ("ar", "en"):
        jobs = [("home", None, page_home), ("services", None, page_services), ("about", None, page_about),
                ("blog", None, page_blog), ("careers", None, page_careers), ("contact", None, page_contact), ("404", None, page_404)]
        for key, slug, fn in jobs:
            CUR = path_of(LANG, key, slug)
            write(CUR, fn())
            count += 1
        for a in ARTICLES:
            CUR = path_of(LANG, "article", a["slug"])
            write(CUR, page_article(a))
            count += 1
    print("built %d pages" % count)


if __name__ == "__main__":
    main()
