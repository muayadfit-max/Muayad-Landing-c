#!/usr/bin/env python3
"""Build the stand-alone 10K pages (/10k/ and /en/10k/) from the main pages.

The share link for Instagram (muayadfit.com/10k) should open straight on the
10K plan, without the hero or the packages. Rather than keep a second copy of
the 10K section by hand, this script copies it, the site's styles and the
scripts it needs out of index.html / en/index.html.

Run it from the repository root after changing the 10K section:
    python3 tools/build_10k.py
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

LANGS = {
    "ar": dict(
        src="index.html", out="10k/index.html", url="https://muayadfit.com/10k/", home="/",
        other="/en/10k/", other_label="EN", other_lang="en", other_aria="English version",
        title="خطة الـ 10 كم المجانية | مؤيد العبري — muayadfit",
        desc="جاوب على 6 أسئلة واعرف خطة الـ 10 كم اللي تناسب مستواك: 6 أو 10 أو 12 أسبوع، يوم بيوم، مع فيديو إحماء. مجاناً من مؤيد العبري.",
        by="خطة مجانية من", name="مؤيد العبري",
        about_title="مين مؤيد؟",
        about="مدرب أونلاين من عُمان، ساعدت +300 متدرّب يوصلون لهدفهم. إذا تبي برنامج تغذية وتمارين مخصص لك على حسب هدفك ونمط حياتك، شوف موقعي.",
        about_btn="زور موقعي", bar_btn="عن مؤيد",
        copy='© 2026 muayadfit — جميع الحقوق محفوظة · <a href="/en/10k/" hreflang="en" lang="en" style="color:inherit;">English</a>',
    ),
    "en": dict(
        src="en/index.html", out="en/10k/index.html", url="https://muayadfit.com/en/10k/", home="/en/",
        other="/10k/", other_label="عربي", other_lang="ar", other_aria="النسخة العربية",
        title="Free 10K Training Plan | Muayad Al Abri — muayadfit",
        desc="Answer 6 questions to find the 10K plan for your level: 6, 10 or 12 weeks, day by day, with a warm-up video. Free from Muayad Al Abri.",
        by="A free plan by", name="Muayad Al Abri",
        about_title="Who's Muayad?",
        about="An online coach from Oman who has helped 300+ clients reach their goals. If you want a nutrition and training program tailored to your goal and lifestyle, check out my website.",
        about_btn="Visit my website", bar_btn="About me",
        copy='© 2026 muayadfit — All rights reserved · <a href="/10k/" hreflang="ar" lang="ar" style="color:inherit;">العربية</a>',
    ),
}

# Scripts from the main page that the 10K page needs, by their "/* ── " header
KEEP_JS = ("10K plan", "10K warm-up", "Theme toggle", "Custom cursor", "Scroll reveal", "Fix body top padding")

EXTRA_CSS = """
    /* ── Stand-alone 10K page ── */
    .rk-by { display: inline-flex; align-items: center; gap: 10px; margin-bottom: 18px; padding: 6px 14px 6px 6px;
      border-radius: 99px; background: var(--bg-alt); border: 1px solid rgba(var(--line-rgb),0.1);
      color: var(--text); text-decoration: none; font-size: 0.88rem; font-weight: 700; }
    html[dir="rtl"] .rk-by { padding: 6px 6px 6px 14px; }
    .rk-by img { width: 32px; height: 32px; border-radius: 50%; object-fit: cover; }
    .rk-by span { color: rgba(var(--text-rgb),0.6); font-weight: 600; }
    .rk-about { padding: 0 20px 90px; background: var(--bg); }
    .rk-about-card { max-width: 760px; margin: 0 auto; padding: 24px; display: flex; align-items: center; gap: 20px;
      border-radius: 14px; background: var(--bg-alt); border: 1px solid rgba(var(--line-rgb),0.08); text-align: start; }
    .rk-about-card img { width: 84px; height: 84px; flex-shrink: 0; border-radius: 50%; object-fit: cover; border: 3px solid var(--blue); }
    .rk-about-card h2 { font-size: 1.15rem; font-weight: 900; margin-bottom: 6px; }
    .rk-about-card p { font-size: 0.92rem; line-height: 1.8; color: rgba(var(--text-rgb),0.72); margin-bottom: 12px; }
    .rk-about-card a.btn-primary { display: inline-flex; font-size: 0.92rem; padding: 12px 22px; }
    @media (max-width: 640px) { .rk-about-card { flex-direction: column; text-align: center; } }
"""


def one(pattern, s, flags=re.S):
    m = re.search(pattern, s, flags)
    assert m, pattern
    return m


def build(cfg):
    src = (ROOT / cfg["src"]).read_text(encoding="utf-8")
    head = src[: src.index("</head>")]

    # Head: own title, description, canonical, alternates and share preview
    head = re.sub(r"<title>.*?</title>", "<title>" + cfg["title"] + "</title>", head, count=1)
    head = re.sub(r'(<meta name="description" content=")[^"]*', lambda m: m[1] + cfg["desc"], head, count=1)
    head = re.sub(r'(<link rel="canonical" href=")[^"]*', lambda m: m[1] + cfg["url"], head, count=1)
    head = re.sub(r'(<link rel="alternate" hreflang="(?:ar|x-default)" href=")[^"]*', lambda m: m[1] + "https://muayadfit.com/10k/", head)
    head = re.sub(r'(<link rel="alternate" hreflang="en" href=")[^"]*', lambda m: m[1] + "https://muayadfit.com/en/10k/", head)
    head = re.sub(r'(<meta property="og:url" content=")[^"]*', lambda m: m[1] + cfg["url"], head, count=1)
    for k in ('property="og:title"', 'name="twitter:title"'):
        head = re.sub(r'(<meta ' + k + r' content=")[^"]*', lambda m: m[1] + cfg["title"], head, count=1)
    for k in ('property="og:description"', 'name="twitter:description"'):
        head = re.sub(r'(<meta ' + k + r' content=")[^"]*', lambda m: m[1] + cfg["desc"], head, count=1)
    head = re.sub(r'(<meta (?:property="og:image"|name="twitter:image") content=")[^"]*', lambda m: m[1] + "https://muayadfit.com/images/og-10k.jpg", head)
    head = re.sub(r'\n  <!-- Structured data:.*?</script>\n', "\n", head, count=1, flags=re.S)
    head = head.replace("  </style>\n", EXTRA_CSS + "  </style>\n") if head.count("  </style>\n") == 1 else head
    assert EXTRA_CSS in head

    # Body pieces from the main page
    bar = one(r'<!-- Mobile bar -->.*?\n</button>\n', src)[0]
    bar = bar.replace('src="profile.jpg"', 'src="/profile.jpg"').replace('src="../profile.jpg"', 'src="/profile.jpg"')
    bar = re.sub(r'<a class="lang-switch( lang-switch--float)?" href="[^"]*" hreflang="[^"]*" lang="[^"]*" aria-label="[^"]*">[^<]*</a>',
                 lambda m: '<a class="lang-switch' + (m[1] or '') + '" href="' + cfg["other"] + '" hreflang="' + cfg["other_lang"] +
                 '" lang="' + cfg["other_lang"] + '" aria-label="' + cfg["other_aria"] + '">' + cfg["other_label"] + '</a>', bar)
    bar = re.sub(r'<a href="#note">[^<]*</a>', '<a href="' + cfg["home"] + '">' + cfg["bar_btn"] + '</a>', bar, count=1)

    section = one(r'<!-- ══ 10K TRAINING PLAN.*?\n</section>\n', src)[0]
    section = re.sub(r'(src|poster)="(?:\.\./)?(videos|images)/', r'\1="/\2/', section)
    by = ('    <a class="rk-by reveal" href="' + cfg["home"] + '"><img src="/profile.jpg" alt="" /> <span>' + cfg["by"] + '</span> ' + cfg["name"] + '</a><br />\n')
    section = section.replace('  <div class="container">\n', '  <div class="container">\n' + by, 1)

    about = f'''<section class="rk-about">
  <div class="rk-about-card reveal">
    <img src="/profile.jpg" alt="{cfg["name"]}" />
    <div>
      <h2>{cfg["about_title"]}</h2>
      <p>{cfg["about"]}</p>
      <a href="{cfg["home"]}" class="btn-primary">{cfg["about_btn"]}</a>
    </div>
  </div>
</section>
'''
    footer = one(r'<!-- ══ FOOTER ══ -->.*?</footer>\n', src)[0]
    footer = re.sub(r'<p class="footer-copy">.*?</p>', '<p class="footer-copy">' + cfg["copy"] + '</p>', footer, count=1, flags=re.S)
    wa = one(r'<a id="wa-float".*?</a>\n', src)[0]

    script = one(r'\n<script>\n(.*?)</script>\n</body>', src)[1]
    parts = re.split(r'(?m)^(?=/\* ── )', script)
    js = "".join(p for p in parts if any(p.startswith("/* ── " + k) for k in KEEP_JS))
    assert all(("/* ── " + k) in js for k in KEEP_JS), "missing a script block"

    page = (head + "</head>\n<body>\n\n<!-- Built by tools/build_10k.py from " + cfg["src"] + " — edit the main page, then rebuild -->\n\n"
            '<!-- Custom cursor -->\n<div class="cursor-dot" id="cursorDot"></div>\n<div class="cursor-ring" id="cursorRing"></div>\n\n'
            + bar + "\n" + section + "\n" + about + "\n" + footer + "\n" + wa + "\n<script>\n" + js + "</script>\n</body>\n</html>\n")
    out = ROOT / cfg["out"]
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(page, encoding="utf-8")
    print("built", cfg["out"], len(page), "bytes")


if __name__ == "__main__":
    for cfg in LANGS.values():
        build(cfg)
