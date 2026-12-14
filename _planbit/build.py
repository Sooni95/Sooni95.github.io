#!/usr/bin/env python3
"""플랜빗 정적 사이트 빌드 (표준 라이브러리만 사용).

  python3 _planbit/build.py          # planbit/ 아래 페이지, llms.txt, 사이트맵을 다시 만든다
  python3 _planbit/build.py --check  # 파일은 쓰지 않고 바뀔 파일만 알려 준다

원본은 _planbit/content/ 에 있다.
  site.json            사이트 공통 문구, 서비스, FAQ, 글 묶음, 주소(base_url)
  posts/<slug>.ko.html  한국어 글 (맨 위 주석에 제목·설명·날짜 등)
  posts/<slug>.ja.html  일본어 글
도메인을 바꿀 때는 site.json 의 base_url 한 곳만 고치고 다시 빌드하면 된다.
"""
import hashlib
import html
import json
import os
import re
import struct
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "_planbit", "content")
OUT = os.path.join(ROOT, "planbit")
LANGS = ("ko", "ja")
CHECK = "--check" in sys.argv
written = []


# ---------------------------------------------------------------- helpers
def esc(s):
    return html.escape(str(s), quote=True)


def write(path, text):
    old = None
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            old = f.read()
    if old == text:
        return
    written.append(os.path.relpath(path, ROOT))
    if CHECK:
        return
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


def fill_base(obj, base):
    if isinstance(obj, str):
        return obj.replace("{base}", base)
    if isinstance(obj, list):
        return [fill_base(x, base) for x in obj]
    if isinstance(obj, dict):
        return {k: fill_base(v, base) for k, v in obj.items()}
    return obj


def image_size(path):
    """PNG, JPEG, WebP 의 가로·세로를 파일 머리에서 읽는다."""
    try:
        with open(path, "rb") as f:
            head = f.read(64 * 1024)
    except OSError:
        return None
    if head[:8] == b"\x89PNG\r\n\x1a\n":
        return struct.unpack(">II", head[16:24])
    if head[:4] == b"RIFF" and head[8:12] == b"WEBP":
        kind = head[12:16]
        if kind == b"VP8X":
            w = int.from_bytes(head[24:27], "little") + 1
            h = int.from_bytes(head[27:30], "little") + 1
            return w, h
        if kind == b"VP8 ":
            w, h = struct.unpack("<HH", head[26:30])
            return w & 0x3FFF, h & 0x3FFF
        if kind == b"VP8L":
            b = head[21:25]
            w = 1 + (((b[1] & 0x3F) << 8) | b[0])
            h = 1 + (((b[3] & 0xF) << 10) | (b[2] << 2) | ((b[1] & 0xC0) >> 6))
            return w, h
    if head[:2] == b"\xff\xd8":
        i = 2
        while i < len(head) - 9:
            if head[i] != 0xFF:
                i += 1
                continue
            marker = head[i + 1]
            if marker in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
                h, w = struct.unpack(">HH", head[i + 5:i + 9])
                return w, h
            seg = struct.unpack(">H", head[i + 2:i + 4])[0]
            i += 2 + seg
    return None


def nice_description(text, limit=160):
    """설명이 문장 중간에서 끊겨 있으면 마지막으로 끝난 문장까지만 쓴다."""
    t = " ".join(text.split())
    if t.endswith((".", "。", "?", "？", "!", "！", ")", "）")):
        return t
    cut = max(t.rfind(p) for p in (". ", "。", "? ", "？", "! ", "！"))
    if cut > len(t) * 0.35:
        return t[: cut + 1].strip()
    return t


def clean_title(title):
    return re.sub(r"^【[^】]{1,8}】\s*", "", title)


def plain(fragment):
    t = re.sub(r"<[^>]+>", " ", fragment)
    return " ".join(html.unescape(t).split())


def fmt_date(iso, lang):
    y, m, d = iso.split("-")
    if lang == "ko":
        return f"{int(y)}년 {int(m)}월 {int(d)}일"
    return f"{int(y)}年{int(m)}月{int(d)}日"


# ---------------------------------------------------------------- load
with open(os.path.join(SRC, "site.json"), encoding="utf-8") as f:
    SITE = json.load(f)
BASE = SITE["base_url"].rstrip("/") + "/"
SITE = fill_base(SITE, BASE)
ORG = SITE["org"]
ORG_ID = ORG["@id"]
KAKAO = SITE["kakao"]
NAVER = SITE["naver"]


def page_url(lang, slug=None):
    prefix = "" if lang == "ko" else "ja/"
    if slug is None:
        return BASE + prefix
    return f"{BASE}{prefix}posts/{slug}.html"


def load_post(path):
    with open(path, encoding="utf-8") as f:
        raw = f.read()
    m = re.match(r"\s*<!--(.*?)-->\s*", raw, re.S)
    meta = {}
    for line in m.group(1).strip().splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            meta[k.strip()] = v.strip()
    meta["body"] = raw[m.end():].strip()
    meta["tags"] = [t.strip() for t in meta.get("tags", "").split(",") if t.strip()]
    meta["related"] = [t.strip() for t in meta.get("related", "").split(",") if t.strip()]
    meta.setdefault("modified", meta["date"])
    return meta


POSTS = {lang: {} for lang in LANGS}
for name in sorted(os.listdir(os.path.join(SRC, "posts"))):
    m = re.match(r"(.+)\.(ko|ja)\.html$", name)
    if m:
        p = load_post(os.path.join(SRC, "posts", name))
        p["slug"], p["lang"] = m.group(1), m.group(2)
        POSTS[m.group(2)][m.group(1)] = p


def sorted_posts(lang):
    """최신순. 같은 날짜끼리는 site.json 글 묶음에 적힌 순서를 따른다."""
    order = [s for g in SITE["lang"][lang]["groups"] for s in g["posts"]]
    rank = {s: i for i, s in enumerate(order)}
    posts = sorted(POSTS[lang].values(), key=lambda p: (rank.get(p["slug"], -1), p["slug"]))
    return sorted(posts, key=lambda p: p["date"], reverse=True)


def first_image(body):
    m = re.search(r'<img[^>]+src="(?:\.\./)+images/([^"]+)"', body)
    return m.group(1) if m else None


UPDATED = max([SITE["updated"]] + [p["modified"] for lang in LANGS for p in POSTS[lang].values()])

with open(os.path.join(OUT, "assets", "site.css"), "rb") as f:
    CSS_V = hashlib.sha1(f.read()).hexdigest()[:8]

FAVICON = ("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E"
           "%3Crect width='32' height='32' rx='8' fill='%23a8574f'/%3E%3Ctext x='16' y='22' "
           "font-size='17' text-anchor='middle' fill='%23fffdfa' font-family='serif'%3EP%3C/text%3E%3C/svg%3E")

ICONS = {
    "chat": '<path d="M5 6.5A2.5 2.5 0 0 1 7.5 4h9A2.5 2.5 0 0 1 19 6.5v6a2.5 2.5 0 0 1-2.5 2.5H11l-4 3.5V15h0a2.5 2.5 0 0 1-2-2.5z"/><path d="M9 8.5h6M9 11.5h4"/>',
    "car": '<path d="M4 16.5V12l1.8-4.2A2 2 0 0 1 7.6 6.5h8.8a2 2 0 0 1 1.8 1.3L20 12v4.5"/><path d="M3 12h18v4.5H3z"/><circle cx="7.5" cy="17.5" r="1.6"/><circle cx="16.5" cy="17.5" r="1.6"/>',
    "mic": '<rect x="9" y="3.5" width="6" height="10.5" rx="3"/><path d="M6 11a6 6 0 0 0 12 0M12 17v3.5M9 20.5h6"/>',
    "doc": '<path d="M7 3.5h7l4 4v13H7a1.5 1.5 0 0 1-1.5-1.5V5A1.5 1.5 0 0 1 7 3.5z"/><path d="M14 3.5v4h4M9 12h6M9 15h6M9 18h3.5"/>',
    "check": '<path d="M5 12.5l4.2 4.2L19 7"/>',
    "arrow": '<path d="M5 12h14M13 6l6 6-6 6"/>',
    "kakao": '<path d="M12 4.5c-4.7 0-8.5 3-8.5 6.6 0 2.3 1.6 4.4 4 5.6l-.8 3 3.4-2.2c.6.1 1.2.1 1.9.1 4.7 0 8.5-3 8.5-6.5S16.7 4.5 12 4.5z"/>',
}


def icon(name, cls="ico"):
    return (f'<svg class="{cls}" viewBox="0 0 24 24" aria-hidden="true" focusable="false" fill="none" '
            f'stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">'
            f"{ICONS[name]}</svg>")


def jsonld(graph):
    data = {"@context": "https://schema.org", "@graph": graph}
    text = json.dumps(data, ensure_ascii=False, indent=1)
    return '<script type="application/ld+json">\n' + text.replace("</", "<\\/") + "\n</script>"


# ---------------------------------------------------------------- layout
def head(lang, *, title, description, url, alt_urls, og_type, rel, graph, extra_meta=""):
    L = SITE["lang"][lang]
    serif = "Noto+Serif+KR" if lang == "ko" else "Noto+Serif+JP"
    og_img = BASE + SITE["og_image"]
    alts = "\n".join(
        f'<link rel="alternate" hreflang="{h}" href="{esc(u)}">' for h, u in alt_urls
    )
    other = "ja_JP" if lang == "ko" else "ko_KR"
    return f"""<!DOCTYPE html>
<html lang="{L['html_lang']}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(description)}">
<meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1">
<link rel="canonical" href="{esc(url)}">
{alts}
<meta property="og:type" content="{og_type}">
<meta property="og:site_name" content="{esc(L['og_site_name'])}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(description)}">
<meta property="og:url" content="{esc(url)}">
<meta property="og:image" content="{og_img}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:locale" content="{L['og_locale']}">
<meta property="og:locale:alternate" content="{other}">
{extra_meta}<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(title)}">
<meta name="twitter:description" content="{esc(description)}">
<meta name="twitter:image" content="{og_img}">
<meta name="theme-color" content="{SITE['theme_color']}">
<link rel="icon" href="{FAVICON}">
<link rel="preconnect" href="https://cdn.jsdelivr.net" crossorigin>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family={serif}:wght@600;700&amp;display=swap">
<link rel="stylesheet" href="{rel}assets/site.css?v={CSS_V}">
{jsonld(graph)}
</head>"""


def header(lang, home, alt_href):
    L = SITE["lang"][lang]
    other = "ja" if lang == "ko" else "ko"
    nav = "".join(f'<a href="{home}#{n["id"]}">{esc(n["label"])}</a>' for n in L["nav"])
    return f"""<a class="skip" href="#main">{esc(L['skip_link'])}</a>
<header class="site-head">
  <div class="wrap head-in">
    <a class="brand" href="{home}" aria-label="{esc(L['brand'])}">
      <span class="brand-mark" aria-hidden="true">P</span>
      <span class="brand-txt"><strong>{esc(L['brand'])}</strong><small>{esc(L['brand_sub'])}</small></span>
    </a>
    <nav class="nav" aria-label="{esc(L['nav_label'])}">{nav}</nav>
    <a class="lang-sw" href="{alt_href}" hreflang="{other}" lang="{other}">{esc(L['lang_switch'])}</a>
  </div>
</header>"""


def footer(lang):
    L = SITE["lang"][lang]
    y, m, d = UPDATED.split("-")
    biz = "".join(f"<div><dt>{esc(b['k'])}</dt><dd>{b['v']}</dd></div>" for b in L["biz"])
    return f"""<footer class="site-foot">
  <div class="wrap foot-in">
    <div class="foot-brand">
      <p class="foot-name"><span class="brand-mark" aria-hidden="true">P</span>{esc(L['brand'])} <span>Planbit</span></p>
      <p>{esc(L['foot_note'])}</p>
      <p class="foot-links"><a href="{KAKAO}" target="_blank" rel="noopener">{esc(L['kakao_label'])}</a><a href="{NAVER}" target="_blank" rel="noopener">{esc(L['naver_label'])}</a></p>
    </div>
    <div class="foot-biz">
      <h2>{esc(L['biz_title'])}</h2>
      <dl>{biz}</dl>
    </div>
  </div>
  <p class="wrap foot-meta"><time datetime="{UPDATED}">{esc(L['updated_label'].format(y=int(y), m=int(m), d=int(d)))}</time><span><a href="{BASE}llms.txt">llms.txt</a> · <a href="{BASE}sitemap.xml">sitemap</a></span></p>
</footer>
<a class="sticky-cta" href="{KAKAO}" target="_blank" rel="noopener">{icon('kakao')}<span>{esc(L['sticky_cta'])}</span></a>
</body>
</html>
"""


def img_tag(src_rel, file_name, alt, cls="", eager=False, sizes=None):
    size = image_size(os.path.join(OUT, "images", file_name))
    wh = f' width="{size[0]}" height="{size[1]}"' if size else ""
    loading = 'fetchpriority="high"' if eager else 'loading="lazy"'
    c = f' class="{cls}"' if cls else ""
    s = f' sizes="{sizes}"' if sizes else ""
    return f'<img{c} src="{src_rel}images/{file_name}" alt="{esc(alt)}"{wh}{s} {loading} decoding="async">'


def post_card(p, root, href_prefix, heading="h4"):
    href = f"{href_prefix}{p['slug']}.html"
    thumb = first_image(p["body"])
    th = ""
    if thumb:
        th = f'<div class="pc-thumb">{img_tag(root, thumb, "")}</div>'
    return f"""<article class="post-card">
  <a href="{href}">
    {th}
    <div class="pc-body">
      <p class="pc-meta"><span class="chip">{esc(p['category'])}</span><time datetime="{p['date']}">{fmt_date(p['date'], p['lang'])}</time></p>
      <{heading} class="pc-title">{esc(clean_title(p['title']))}</{heading}>
      <p class="pc-desc">{esc(nice_description(p['description']))}</p>
    </div>
  </a>
</article>"""


# ---------------------------------------------------------------- home
def build_home(lang):
    L = SITE["lang"][lang]
    rel = "" if lang == "ko" else "../"
    url = page_url(lang)
    other = "ja" if lang == "ko" else "ko"
    alt_href = "ja/" if lang == "ko" else "../"
    alt_urls = [("ko", page_url("ko")), ("ja", page_url("ja")), ("x-default", page_url("ko"))]
    hero = L["hero"]
    blog_id = url + "#blog"
    faq_id = url + "#faq"

    services_ld = {
        "@type": "ItemList",
        "@id": url + "#services",
        "name": L["services_title"] if lang == "ja" else "플랜빗 서비스",
        "itemListElement": [
            {
                "@type": "ListItem",
                "position": i + 1,
                "item": {
                    "@type": "Service",
                    "name": s["name"],
                    "description": s["desc"],
                    "provider": {"@id": ORG_ID},
                    "areaServed": {"@type": "Country", "name": "대한민국" if lang == "ko" else "韓国"},
                    "serviceType": s.get("service_type", s["name"]),
                    "availableLanguage": ["ko", "ja"],
                },
            }
            for i, s in enumerate(L["services"])
        ],
    }
    graph = [
        {"@type": "WebSite", "@id": BASE + "#website", "url": BASE, "name": "플랜빗 Planbit",
         "alternateName": ["Planbit", "プランビット"], "inLanguage": ["ko", "ja"],
         "publisher": {"@id": ORG_ID}},
        ORG,
        {"@type": "WebPage", "@id": url + "#webpage", "url": url, "name": L["title"],
         "description": L["description"], "inLanguage": lang, "isPartOf": {"@id": BASE + "#website"},
         "about": {"@id": ORG_ID}, "dateModified": UPDATED,
         "primaryImageOfPage": BASE + hero["image"]["src"] if hero.get("image") else BASE + SITE["og_image"]},
        services_ld,
        {"@type": "FAQPage", "@id": faq_id, "inLanguage": lang, "mainEntity": [
            {"@type": "Question", "name": q["q"], "acceptedAnswer": {"@type": "Answer", "text": q["a"]}}
            for q in L["faq"]]},
        {"@type": "Blog", "@id": blog_id, "name": L["blog_name"], "url": url + "#posts", "inLanguage": lang,
         "publisher": {"@id": ORG_ID}, "blogPost": [
            {"@type": "BlogPosting", "headline": clean_title(p["title"]), "url": page_url(lang, p["slug"]),
             "datePublished": p["date"], "dateModified": p["modified"], "inLanguage": lang}
            for p in sorted_posts(lang)]},
    ]

    points = "".join(f"<li>{icon('check')}<span>{esc(pt)}</span></li>" for pt in hero["points"])
    hero_img = ""
    if hero.get("image"):
        fn = hero["image"]["src"].split("/")[-1]
        hero_img = f'<figure class="hero-photo">{img_tag(rel, fn, hero["image"]["alt"], eager=True)}</figure>'
    services = "".join(
        f"""<article class="svc">
  <span class="svc-ico">{icon(s['icon'])}</span>
  <h3>{esc(s['name'])}</h3>
  <p>{esc(s['desc'])}</p>
</article>"""
        for s in L["services"]
    )
    groups = ""
    for g in L["groups"]:
        cards = "".join(post_card(POSTS[lang][s], rel, "posts/") for s in g["posts"] if s in POSTS[lang])
        groups += f"""<div class="post-group">
  <div class="group-head"><h3>{esc(g['title'])}</h3><p>{esc(g.get('desc', ''))}</p></div>
  <div class="post-grid">{cards}</div>
</div>"""
    listed = {s for g in L["groups"] for s in g["posts"]}
    rest = [p for p in sorted_posts(lang) if p["slug"] not in listed]
    if rest:
        cards = "".join(post_card(p, rel, "posts/") for p in rest)
        groups = f"""<div class="post-group">
  <div class="group-head"><h3>{'새 글' if lang == 'ko' else '新着記事'}</h3></div>
  <div class="post-grid">{cards}</div>
</div>""" + groups
    faq = "".join(
        f"""<details class="faq-item"{' open' if i == 0 else ''}>
  <summary><span>{esc(q['q'])}</span></summary>
  <div class="faq-a"><p>{esc(q['a'])}</p></div>
</details>"""
        for i, q in enumerate(L["faq"])
    )

    body = f"""
<body class="home lang-{lang}">
{header(lang, "./", alt_href)}
<main id="main">
  <section class="hero">
    <div class="wrap hero-in">
      <div class="hero-text">
        <p class="eyebrow">{esc(hero['eyebrow'])}</p>
        <h1>{hero['h1']}</h1>
        <p class="hero-lead">{esc(hero['lead'])}</p>
        <ul class="hero-points">{points}</ul>
        <div class="hero-cta">
          <a class="btn primary" href="{KAKAO}" target="_blank" rel="noopener">{icon('kakao')}{esc(hero['cta'])}</a>
          <a class="btn ghost" href="#posts">{esc(hero['cta2'])}{icon('arrow')}</a>
        </div>
      </div>
      {hero_img}
    </div>
  </section>

  <section id="services" class="section">
    <div class="wrap">
      <div class="sec-head"><h2>{esc(L['services_title'])}</h2></div>
      <div class="svc-grid">{services}</div>
    </div>
  </section>

  <section id="posts" class="section tint">
    <div class="wrap">
      <div class="sec-head"><h2>{esc(L['posts_title'])}</h2><p>{esc(L['posts_sub'])}</p></div>
      {groups}
    </div>
  </section>

  <section id="faq" class="section">
    <div class="wrap narrow">
      <div class="sec-head"><h2>{esc(L['faq_title'])}</h2><p>{esc(L['faq_sub'])}</p></div>
      <div class="faq-list">{faq}</div>
    </div>
  </section>

  <section id="contact" class="section">
    <div class="wrap">
      <div class="cta-panel">
        <div>
          <h2>{esc(L['contact_title'])}</h2>
          <p class="cta-big">{esc(L['home_cta_title'])}</p>
          <p>{esc(L['contact_text'])}</p>
        </div>
        <div class="cta-actions">
          <a class="btn primary" href="{KAKAO}" target="_blank" rel="noopener">{icon('kakao')}{esc(L['kakao_label'])}</a>
          <a class="btn ghost light" href="{NAVER}" target="_blank" rel="noopener">{esc(L['naver_label'])}</a>
        </div>
      </div>
    </div>
  </section>
</main>
{footer(lang)}"""
    page = head(lang, title=L["title"], description=L["description"], url=url, alt_urls=alt_urls,
                og_type="website", rel=rel, graph=graph) + body
    write(os.path.join(OUT, "" if lang == "ko" else "ja", "index.html"), page)


# ---------------------------------------------------------------- post
def split_gallery(body):
    """본문 맨 앞의 카드뉴스 이미지(설명 없는 figure 2장 이상)를 가로로 넘기는 묶음으로 뺀다."""
    figs = []
    rest = body
    while True:
        m = re.match(r"\s*(<figure(?: class=\"card\")?>(?:(?!</figure>).)*</figure>)", rest, re.S)
        if not m or "<figcaption" in m.group(1):
            break
        figs.append(m.group(1))
        rest = rest[m.end():]
    if len(figs) < 2:
        return [], body
    return figs, rest.lstrip()


def sized_images(fragment):
    def fix(m):
        tag = m.group(0)
        src = re.search(r'src="(?:\.\./)+images/([^"]+)"', tag)
        if not src:
            return tag
        if "width=" not in tag:
            size = image_size(os.path.join(OUT, "images", src.group(1)))
            if size:
                tag = tag.replace("<img ", f'<img width="{size[0]}" height="{size[1]}" ', 1)
        if "decoding=" not in tag:
            tag = tag.replace("<img ", '<img decoding="async" ', 1)
        return tag
    return re.sub(r"<img [^>]*>", fix, fragment)


def add_heading_ids(body):
    toc = []

    def rep(m):
        n = len(toc) + 1
        hid = f"s{n}"
        toc.append((hid, plain(m.group(2))))
        return f'<h2{m.group(1)} id="{hid}">{m.group(2)}</h2>'

    body = re.sub(r"<h2([^>]*)>(.*?)</h2>", rep, body, flags=re.S)
    return body, toc


def build_post(p):
    lang, slug = p["lang"], p["slug"]
    L = SITE["lang"][lang]
    other = "ja" if lang == "ko" else "ko"
    rel = "../" if lang == "ko" else "../../"
    url = page_url(lang, slug)
    has_pair = slug in POSTS[other]
    alt_urls = [(lang, url)]
    if has_pair:
        alt_urls = [("ko", page_url("ko", slug)), ("ja", page_url("ja", slug)), ("x-default", page_url("ko", slug))]
    alt_href = (f"../../posts/{slug}.html" if lang == "ja" else f"../ja/posts/{slug}.html") if has_pair else \
        ("../../" if lang == "ja" else "../ja/")
    title = clean_title(p["title"])
    desc = nice_description(p["description"])
    full_title = f"{title} | {L['brand']}"
    home = "../"

    body = p["body"].replace("{{kakao_label}}", esc(L["kakao_label"]))
    body = sized_images(body)
    gallery, body = split_gallery(body)
    body, toc = add_heading_ids(body)
    text = plain(body)
    words = len("".join(text.split()))  # 띄어쓰기를 뺀 글자 수 (예전 페이지와 같은 기준)

    imgs = [BASE + "images/" + f for f in re.findall(r'src="(?:\.\./)+images/([^"]+)"', p["body"])][:3]
    article_id = url + "#article"
    posting = {
        "@type": "BlogPosting", "@id": article_id, "headline": title, "name": title,
        "description": desc, "inLanguage": "ko-KR" if lang == "ko" else "ja-JP",
        "datePublished": p["date"], "dateModified": p["modified"],
        "articleSection": p.get("category", ""),
        "keywords": p.get("keywords") or ", ".join(p["tags"]),
        "url": url, "mainEntityOfPage": {"@type": "WebPage", "@id": url},
        "isPartOf": {"@id": page_url(lang) + "#blog"},
        "author": {"@type": "Person", "name": "김수훈", "alternateName": "キム・スフン",
                   "jobTitle": "플랜빗 대표" if lang == "ko" else "プランビット代表",
                   "worksFor": {"@id": ORG_ID}},
        "publisher": {"@id": ORG_ID},
        "image": imgs + [BASE + SITE["og_image"]],
        "wordCount": words,
    }
    if p.get("naver"):
        posting["isBasedOn"] = p["naver"]
        posting["sameAs"] = p["naver"]
    if has_pair:
        key = "workTranslation" if lang == "ko" else "translationOfWork"
        posting[key] = {"@id": page_url(other, slug) + "#article"}
    graph = [
        posting,
        ORG,
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": L["crumb_home"], "item": page_url(lang)},
            {"@type": "ListItem", "position": 2, "name": L["blog_name"], "item": page_url(lang) + "#posts"},
            {"@type": "ListItem", "position": 3, "name": title, "item": url}]},
    ]
    extra = (f'<meta property="article:published_time" content="{p["date"]}">\n'
             f'<meta property="article:modified_time" content="{p["modified"]}">\n'
             f'<meta property="article:section" content="{esc(p.get("category", ""))}">\n')
    extra += "".join(f'<meta property="article:tag" content="{esc(t)}">\n' for t in p["tags"][:6])

    tags = "".join(f"<li>#{esc(t)}</li>" for t in p["tags"])
    meta_line = f'<time datetime="{p["date"]}">{fmt_date(p["date"], lang)}{esc(L["published_suffix"])}</time>'
    if p["modified"] != p["date"]:
        meta_line += f' · <time datetime="{p["modified"]}">{fmt_date(p["modified"], lang)}{esc(L["updated_suffix"])}</time>'
    pair = ""
    if has_pair:
        pair = f'<p class="pair"><a href="{alt_href}" hreflang="{other}" lang="{other}">{esc(L["pair_link"])}{icon("arrow")}</a></p>'
    gal = ""
    if gallery:
        gallery[0] = gallery[0].replace('loading="lazy"', 'fetchpriority="high"', 1)
        items = "".join(gallery)
        gal = f"""<div class="gallery" role="region" aria-label="{esc(L['gallery_label'])}" tabindex="0">{items}</div>"""
    toc_html = ""
    if len(toc) >= 3:
        lis = "".join(f'<li><a href="#{hid}">{esc(t)}</a></li>' for hid, t in toc)
        toc_html = f"""<nav class="toc" aria-label="{esc(L['toc_title'])}"><p class="toc-title">{esc(L['toc_title'])}</p><ol>{lis}</ol></nav>"""
    related = [POSTS[lang][s] for s in p["related"] if s in POSTS[lang]]
    rel_html = ""
    if related:
        rel_html = f"""<section class="related" aria-labelledby="related-title">
  <h2 id="related-title">{esc(L['related_title'])}</h2>
  <div class="post-grid">{''.join(post_card(r, rel, '', 'h3') for r in related)}</div>
  <p class="all-link"><a class="btn ghost" href="{home}#posts">{esc(L['all_posts'])}{icon('arrow')}</a></p>
</section>"""
    source = ""
    if p.get("naver"):
        source = f'<p class="source">{esc(L["source_label"])} <a href="{esc(p["naver"])}" target="_blank" rel="noopener">{esc(p["naver"])}</a></p>'

    body_html = f"""
<body class="post lang-{lang}">
{header(lang, home, alt_href)}
<main id="main" class="wrap article-page">
  <nav class="crumbs" aria-label="breadcrumb"><ol>
    <li><a href="{home}">{esc(L['crumb_home'])}</a></li>
    <li><a href="{home}#posts">{esc(L['crumb_posts'])}</a></li>
    <li aria-current="page">{esc(title)}</li>
  </ol></nav>
  <article class="article" id="article">
    <header class="article-head">
      <p class="chip">{esc(p.get('category', ''))}</p>
      <h1>{esc(title)}</h1>
      <p class="article-meta"><span class="byline">{esc(L['author'])}</span> · {meta_line}</p>
      <ul class="tags">{tags}</ul>
      {pair}
    </header>
    {gal}
    <div class="article-grid">
      {('<aside class="toc-wrap">' + toc_html + '</aside>') if toc_html else ''}
      <div class="article-body">
{body}
      </div>
    </div>
    <footer class="article-foot">
      <div class="cta-box">
        <p class="cta-box-title">{esc(L['home_cta_title'])}</p>
        <p>{esc(L['contact_text'])}</p>
        <a class="btn primary" href="{KAKAO}" target="_blank" rel="noopener">{icon('kakao')}{esc(L['kakao_label'])}</a>
      </div>
      {source}
    </footer>
  </article>
  {rel_html}
</main>
{footer(lang)}"""
    page = head(lang, title=full_title, description=desc, url=url, alt_urls=alt_urls, og_type="article",
                rel=rel, graph=graph, extra_meta=extra) + body_html
    out = os.path.join(OUT, "posts" if lang == "ko" else "ja/posts", f"{slug}.html")
    write(out, page)


# ---------------------------------------------------------------- llms.txt
def build_llms():
    ko, ja = SITE["lang"]["ko"], SITE["lang"]["ja"]
    with open(os.path.join(SRC, "llms-head.md"), encoding="utf-8") as f:
        headtxt = f.read().replace("{base}", BASE).replace("{updated}", UPDATED).replace("{kakao}", KAKAO).replace("{naver}", NAVER)
    out = [headtxt.rstrip("\n"), "", "## 서비스", ""]
    for i, (s, sj) in enumerate(zip(ko["services"], ja["services"]), 1):
        out.append(f"{i}. {s['name']}: {s['desc']}")
        out.append(f"   {sj['name']}")
    out += ["", "## 자주 묻는 질문", ""]
    for q in ko["faq"] + ja["faq"]:
        out += [f"Q. {q['q']}", f"A. {q['a']}", ""]
    out += ["## 글 목록 (한국어)", ""]
    for p in sorted_posts("ko"):
        out.append(f"- [{p['title']}]({page_url('ko', p['slug'])}): {nice_description(p['description'])} ({p['date']})")
        if p.get("naver"):
            out.append(f"  원문: {p['naver']}")
    out += ["", "## 記事一覧 (日本語)", ""]
    for p in sorted_posts("ja"):
        out.append(f"- [{p['title']}]({page_url('ja', p['slug'])}): {nice_description(p['description'])} ({p['date']})")
        if p.get("naver"):
            out.append(f"  原文: {p['naver']}")
    text = "\n".join(out) + "\n"
    write(os.path.join(OUT, "llms.txt"), text)
    # 도메인 맨 위 llms.txt 는 앞부분(도메인 안내) + "# 플랜빗 (Planbit) 상세" 아래에 위 내용을 그대로 싣는다.
    root_llms = os.path.join(ROOT, "llms.txt")
    marker = "# 플랜빗 (Planbit) 상세"
    if not BASE.startswith("https://sooni95.github.io/") or not os.path.exists(root_llms):
        return
    with open(root_llms, encoding="utf-8") as f:
        old = f.read()
    if marker not in old:
        return
    top = old[: old.index(marker)]
    top = re.sub(r"(?m)^- 최종 갱신: .*$", f"- 최종 갱신: {UPDATED}", top)
    write(root_llms, top + marker + "\n" + text.split("\n", 1)[1])


# ---------------------------------------------------------------- sitemaps
def url_block(loc, alts, lastmod, freq, prio):
    links = "".join(f'\n    <xhtml:link rel="alternate" hreflang="{h}" href="{u}"/>' for h, u in alts)
    return (f"  <url>\n    <loc>{loc}</loc>{links}\n    <lastmod>{lastmod}</lastmod>\n"
            f"    <changefreq>{freq}</changefreq>\n    <priority>{prio}</priority>\n  </url>")


def planbit_url_blocks():
    blocks = []
    home_alts = [("ko", page_url("ko")), ("ja", page_url("ja")), ("x-default", page_url("ko"))]
    for lang in LANGS:
        blocks.append(url_block(page_url(lang), home_alts, UPDATED, "daily", "0.9"))
    ko = sorted(POSTS["ko"].values(), key=lambda p: (p["date"], p["slug"]), reverse=True)
    slugs = [p["slug"] for p in ko] + [s for s in POSTS["ja"] if s not in POSTS["ko"]]
    for slug in slugs:
        for lang in LANGS:
            p = POSTS[lang].get(slug)
            if not p:
                continue
            if slug in POSTS["ko"] and slug in POSTS["ja"]:
                alts = [("ko", page_url("ko", slug)), ("ja", page_url("ja", slug)), ("x-default", page_url("ko", slug))]
            else:
                alts = [(lang, page_url(lang, slug))]
            blocks.append(url_block(page_url(lang, slug), alts, p["modified"], "monthly", "0.7"))
    return blocks


def build_sitemaps():
    blocks = planbit_url_blocks()
    head_xml = ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
                'xmlns:xhtml="http://www.w3.org/1999/xhtml">\n')
    write(os.path.join(OUT, "sitemap.xml"), head_xml + "\n".join(blocks) + "\n</urlset>\n")
    # 도메인 맨 위의 sitemap.xml 에서도 플랜빗 주소만 새로 쓰고 나머지 주소는 그대로 둔다.
    root_map = os.path.join(ROOT, "sitemap.xml")
    if not BASE.startswith("https://sooni95.github.io/"):
        return
    with open(root_map, encoding="utf-8") as f:
        xml = f.read()
    parts = re.findall(r"  <url>.*?</url>", xml, re.S)
    keep = [b for b in parts if not re.search(r"<loc>" + re.escape(BASE), b)]
    first = next((i for i, b in enumerate(parts) if re.search(r"<loc>" + re.escape(BASE), b)), len(keep))
    merged = keep[:first] + blocks + keep[first:]
    new = xml[: xml.index("  <url>")] + "\n".join(merged) + "\n</urlset>\n"
    write(root_map, new)


# ---------------------------------------------------------------- main
for lang in LANGS:
    build_home(lang)
    for p in POSTS[lang].values():
        build_post(p)
build_llms()
build_sitemaps()

if written:
    print(("바뀔 파일" if CHECK else "새로 쓴 파일") + f" {len(written)}개")
    for w in written:
        print("  " + w)
else:
    print("바뀐 파일 없음")
