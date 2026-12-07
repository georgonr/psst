#!/usr/bin/env python3
"""psst — úvodná stránka (DECISIONS D82): vygeneruje sk/index.html a en/index.html z jednej šablóny.

    python3 server/www/build.py

Stránka je statická, bez externých zdrojov (písmo, obrázky, CSS aj JS sú z vlastného servera), bez cookies a
analytiky. Jazyk: koreň (/) vyberie podľa uloženej voľby alebo jazyka prehliadača (assets/lang.js); voľba sa pamätá
v localStorage prehliadača (nič sa neposiela na server).
Minimálna verzia: logo, nadpis, jedna veta, dve tlačidlá, platformy, prepínač SK/EN, pätička. Texty len pravdivé
(obsah šifrovaný medzi zariadeniami; žiadna anonymita) — DECISIONS D82.
"""
import html
import os

from legal import OPERATOR, PAGES

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.environ.get("SITE", "https://psst.pro")
DOWNLOAD = os.environ.get("DOWNLOAD", "https://app.psst.pro/download/")
LOGIN = os.environ.get("LOGIN", "https://app.psst.pro/")
# D118: obchody — oficiálne odznaky v assets/badges (README tam), App Store prvý (pravidlá Apple), Google Play rovnako veľký
APP_STORE = "https://apps.apple.com/app/id6836805351"
GOOGLE_PLAY = "https://play.google.com/store/apps/details?id=eu.macet.psst"
CSS_V = "2701"  # verzia site.css v odkazoch (assets sa cachujú 1 deň); zvýšiť pri každej zmene site.css

T = {
    "sk": {
        "lang": "sk",
        "title": "psst — súkromné správy a hovory",
        "desc": "Bezpečný komunikátor na správy a hovory, šifrovaný medzi zariadeniami, na vlastnom serveri v EÚ, pre každého od 18 rokov.",
        "h1": "Súkromné správy a hovory.",
        "lead": "Bezpečný komunikátor na správy a hovory, šifrovaný medzi zariadeniami, na vlastnom serveri v EÚ, pre každého od 18 rokov.",
        "dl": "Stiahnuť aplikáciu",
        "login": "Prihlásiť sa",
        "platforms": "iPhone · Android · Windows · macOS · web",
        "platforms_label": "Platformy",
        "stores_label": "Obchody s aplikáciami",
        "app_store": "Stiahnuť na App Store",
        "google_play": "Stiahnuť z Google Play",
        "tm": "Apple, logo Apple a App Store sú ochranné známky spoločnosti Apple Inc. registrované v USA a ďalších krajinách. "
              "Google Play a logo Google Play sú ochranné známky spoločnosti Google LLC.",
        "legal_label": "Právne informácie",
        "privacy": "Súkromie",
        "terms": "Podmienky",
        "docs": "Dokumentácia",
    },
    "en": {
        "lang": "en",
        "title": "psst — private messages and calls",
        "desc": "A secure messenger for messages and calls, encrypted between devices, on our own server in the EU, for anyone aged 18 and over.",
        "h1": "Private messages and calls.",
        "lead": "A secure messenger for messages and calls, encrypted between devices, on our own server in the EU, for anyone aged 18 and over.",
        "dl": "Download the app",
        "login": "Sign in",
        "platforms": "iPhone · Android · Windows · macOS · web",
        "platforms_label": "Platforms",
        "stores_label": "App stores",
        "app_store": "Download on the App Store",
        "google_play": "Get it on Google Play",
        "tm": "Apple, the Apple logo and App Store are trademarks of Apple Inc., registered in the U.S. and other countries. "
              "Google Play and the Google Play logo are trademarks of Google LLC.",
        "legal_label": "Legal",
        "privacy": "Privacy",
        "terms": "Terms",
        "docs": "Documentation",
    },
}


def page(t):
    e = html.escape
    lang = t["lang"]
    cur = f"{SITE}/{lang}/"
    langs = (f'<a href="/sk/" hreflang="sk" lang="sk" data-lang="sk"{" aria-current=\"true\"" if lang == "sk" else ""}>SK</a>'
             f'<a href="/en/" hreflang="en" lang="en" data-lang="en"{" aria-current=\"true\"" if lang == "en" else ""}>EN</a>')
    return f'''<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(t["title"])}</title>
<meta name="description" content="{e(t["desc"])}">
<meta name="theme-color" content="#0b0f17">
<meta name="color-scheme" content="dark">
<link rel="canonical" href="{cur}">
<link rel="alternate" hreflang="sk" href="{SITE}/sk/">
<link rel="alternate" hreflang="en" href="{SITE}/en/">
<link rel="alternate" hreflang="x-default" href="{SITE}/">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="icon" href="/assets/img/icon-32.png" sizes="32x32" type="image/png">
<link rel="apple-touch-icon" href="/assets/img/icon-180.png">
<link rel="manifest" href="/site.webmanifest">
<meta property="og:type" content="website">
<meta property="og:site_name" content="psst">
<meta property="og:title" content="{e(t["title"])}">
<meta property="og:description" content="{e(t["desc"])}">
<meta property="og:url" content="{cur}">
<meta property="og:image" content="{SITE}/assets/img/og-{lang}.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:locale" content="{"sk_SK" if lang == "sk" else "en_US"}">
<meta name="twitter:card" content="summary_large_image">
<link rel="preload" href="/assets/fonts/inter-latin-700-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/site.css?v={CSS_V}">
<script src="/assets/lang.js" defer></script>
</head>
<body class="min">
<nav class="lang" aria-label="Jazyk / Language">{langs}</nav>
<main class="hero">
<img class="logo" src="/assets/logo.svg" alt="psst" width="64" height="64">
<h1>{e(t["h1"])}</h1>
<p class="lead">{e(t["lead"])}</p>
<div class="cta"><a class="btn primary" href="{DOWNLOAD}">{e(t["dl"])}</a><a class="btn ghost" href="{LOGIN}">{e(t["login"])}</a></div>
<div class="stores" role="group" aria-label="{e(t["stores_label"])}"><a href="{APP_STORE}" rel="noopener"><img class="as" src="/assets/badges/app-store-{lang}.svg" alt="{e(t["app_store"])}" width="144" height="48"></a><a href="{GOOGLE_PLAY}" rel="noopener"><img class="gp gp-{lang}" src="/assets/badges/google-play-{lang}.png" width="646" height="250" alt="{e(t["google_play"])}"></a></div>
<p class="plat" aria-label="{e(t["platforms_label"])}">{e(t["platforms"])}</p>
<p class="tm">{e(t["tm"])}</p>
</main>
<footer>Powered by GEOTON<nav class="legal-links" aria-label="{e(t["legal_label"])}"><a href="/privacy">{e(t["privacy"])}</a><a href="/terms">{e(t["terms"])}</a><a href="/docs/{lang}/">{e(t["docs"])}</a></nav></footer>
</body>
</html>
'''


ROOT = '''<!doctype html>
<html lang="sk">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>psst</title>
<meta name="description" content="psst — súkromné správy a hovory / private messages and calls.">
<meta name="color-scheme" content="dark">
<link rel="alternate" hreflang="sk" href="{SITE}/sk/">
<link rel="alternate" hreflang="en" href="{SITE}/en/">
<link rel="alternate" hreflang="x-default" href="{SITE}/">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="/assets/site.css?v=__CSS_V__">
<script src="/assets/lang.js"></script>
</head>
<body>
<main class="wrap final solo">
<img class="solo-logo" src="/assets/logo.svg" alt="psst" width="72" height="72">
__MSG__
<div class="cta"><a class="btn primary" href="/sk/" hreflang="sk" lang="sk">Slovenčina</a><a class="btn ghost" href="/en/" hreflang="en" lang="en">English</a></div>
</main>
</body>
</html>
'''

NOT_FOUND = (ROOT.replace('<title>psst</title>', '<title>psst – 404</title>')
             .replace('<script src="/assets/lang.js"></script>\n', '')
             .replace('<meta name="description"', '<meta name="robots" content="noindex">\n<meta name="description"')
             .replace('__MSG__', '<p class="sub"><span lang="sk">Táto stránka neexistuje.</span> <span lang="en">This page does not exist.</span></p>'))
ROOT = ROOT.replace('__MSG__\n', '')
ROOT = ROOT.replace('__CSS_V__', CSS_V).replace('{SITE}', SITE)
NOT_FOUND = NOT_FOUND.replace('__CSS_V__', CSS_V).replace('{SITE}', SITE)

LEGAL_NAV = [("privacy", "Súkromie", "Privacy"), ("terms", "Podmienky", "Terms"),
             ("delete-account", "Zmazanie účtu", "Delete account"),
             ("support", "Pomoc a kontakt", "Help & contact")]


def legal_page(slug):
    """Bilingual legal page (SK + EN on one URL, so a single link works in store forms and apps)."""
    e = html.escape
    p = PAGES[slug]
    sk, en = p["sk"], p["en"]
    nav = "".join(f'<a href="/{s}"{" aria-current=\"page\"" if s == slug else ""}>'
                  f'<span lang="sk">{e(a)}</span> / <span lang="en">{e(b)}</span></a>' for s, a, b in LEGAL_NAV)
    title = f"{sk['title']} / {en['title']} · psst"
    return f'''<!doctype html>
<html lang="sk">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(en['desc'])} / {e(sk['desc'])}">
<meta name="theme-color" content="#0b0f17">
<meta name="color-scheme" content="dark">
<link rel="canonical" href="{SITE}/{slug}">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="icon" href="/assets/img/icon-32.png" sizes="32x32" type="image/png">
<link rel="stylesheet" href="/assets/site.css?v={CSS_V}">
</head>
<body class="doc">
<header class="doc-head"><a class="doc-logo" href="/"><img src="/assets/logo.svg" alt="" width="32" height="32">psst</a>
<nav class="doc-lang" aria-label="Jazyk / Language"><a href="#sk" hreflang="sk" lang="sk">Slovensky</a><a href="#en" hreflang="en" lang="en">English</a></nav></header>
<nav class="doc-nav" aria-label="Právne informácie / Legal">{nav}</nav>
<main>
<section id="sk" lang="sk">
<h1>{e(sk['title'])}</h1>
{sk['body'].strip()}
</section>
<hr>
<section id="en" lang="en">
<h1>{e(en['title'])}</h1>
{en['body'].strip()}
</section>
</main>
<footer class="doc-foot">{e(OPERATOR['name'])} · <a href="mailto:{OPERATOR['email']}">{OPERATOR['email']}</a> · <a href="/docs/sk/" hreflang="sk" lang="sk">Dokumentácia</a> / <a href="/docs/en/" hreflang="en" lang="en">Documentation</a> · © 2026 GEOTON</footer>
</body>
</html>
'''


# ---------------------------------------------------------------------------------------------------------------
# Dokumentácia psst.pro/docs/<sk|en>/<slug> (R-2701-UX H). Zdroj: docs/site/<sk|en>/<slug>.md v koreni repa,
# zoznam tém docs/site/features.json, história zmien z appstore-listing/<verzia>/WHATS-NEW-{sk,en-US}.txt (a doplnky
# docs/site/changelog/<verzia>/). Výstup: www/docs/<lang>/<slug>.html + index.html, www/docs/img/*.png, sitemap.xml.
# Na serveri (deploy.sh) zdroj docs/site nie je (rsync len server/), preto sa tam docs negenerujú a ostanú
# commitnuté HTML. Lokálne: python3 server/www/build.py → potom commitnúť server/www/docs a server/www/sitemap.xml.
# Markdown je zámerne malá podmnožina (bez závislostí): ##/###, odseky, - zoznamy (vnorené o 2 medzery), 1. zoznamy,
# **tučné**, *kurzíva*, `kód`, [odkaz](url), tabuľky, > zvýraznený odsek, {{screens}}, {{topics}}, {{changelog}}.
# Bez inline štýlov a skriptov (CSP www.conf: style-src 'self', script-src 'self').
import re
import shutil
import struct
import sys
import json

REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
DOCS_SRC = os.environ.get("DOCS_SRC", os.path.join(REPO, "docs", "site"))
DOCS_OUT = os.path.join(HERE, "docs")
SHOT_DIRS = [d for d in (os.environ.get("DOCS_SHOTS"), os.path.join(REPO, "docs", "ux-2701"),
                         os.path.expanduser("~/Developer/psst/docs/ux-2701")) if d]
SHOT_PLATFORMS = (("android", "Android"), ("web", "Web"))
DOCS_LANGS = ("sk", "en")

DT = {
    "sk": {"docs": "Dokumentácia", "docs_title": "Dokumentácia psst", "topics": "Témy", "all": "Všetky témy",
           "prev": "Predchádzajúca", "next": "Ďalšia", "lang_label": "Jazyk", "light": "svetlý režim",
           "dark": "tmavý režim", "shots": "Snímky obrazovky", "help": "Pomoc a kontakt", "privacy": "Súkromie",
           "terms": "Podmienky", "home": "psst.pro", "version": "Verzia", "breadcrumb": "Navigácia"},
    "en": {"docs": "Documentation", "docs_title": "psst documentation", "topics": "Topics", "all": "All topics",
           "prev": "Previous", "next": "Next", "lang_label": "Language", "light": "light mode",
           "dark": "dark mode", "shots": "Screenshots", "help": "Help & contact", "privacy": "Privacy",
           "terms": "Terms", "home": "psst.pro", "version": "Version", "breadcrumb": "Breadcrumb"},
}
WARNINGS = []


def warn(msg):
    if msg not in WARNINGS:
        WARNINGS.append(msg)


def parse_page(path):
    """Front matter (title, summary, screens) + telo."""
    text = open(path, encoding="utf-8").read().replace("\r\n", "\n")
    meta = {}
    if text.startswith("---\n"):
        end = text.index("\n---\n", 4)
        for line in text[4:end].splitlines():
            line = line.split("  #", 1)[0]
            if ":" in line:
                k, v = line.split(":", 1)
                meta[k.strip()] = v.strip()
        text = text[end + 5:]
    meta["screens"] = [x.strip() for x in meta.get("screens", "").split(",") if x.strip()]
    return meta, text


def inline(s):
    e = html.escape
    codes = []

    def keep_code(m):
        codes.append(f"<code>{e(m.group(1))}</code>")
        return f"\x00{len(codes) - 1}\x00"
    s = re.sub(r"`([^`]+)`", keep_code, s)
    links = []

    def keep_link(m):
        label, url = m.group(1), m.group(2)
        ext = url.startswith("http") and not url.startswith(SITE)
        rel = ' rel="noopener"' if ext else ""
        links.append(f'<a href="{e(url, quote=True)}"{rel}>{inline(label)}</a>')
        return f"\x01{len(links) - 1}\x01"
    s = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", keep_link, s)
    s = e(s, quote=False)
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<em>\1</em>", s)
    s = re.sub(r"\x01(\d+)\x01", lambda m: links[int(m.group(1))], s)
    s = re.sub(r"\x00(\d+)\x00", lambda m: codes[int(m.group(1))], s)
    return s


def slug_id(text, used):
    t = re.sub(r"<[^>]+>", "", text).lower()
    t = t.translate(str.maketrans("áäčďéěíĺľňóôŕřšťúůýž", "aacdeeillnoorrstuuyz"))
    t = re.sub(r"[^a-z0-9]+", "-", t).strip("-") or "s"
    base, n = t, 2
    while t in used:
        t = f"{base}-{n}"
        n += 1
    used.add(t)
    return t


def md_to_html(md, directives):
    """directives: {"screens": html, "topics": html, "changelog": html}"""
    out, para, used = [], [], set()
    lines = md.split("\n")
    i = 0

    def flush():
        if para:
            out.append(f"<p>{inline(' '.join(para))}</p>")
            para.clear()

    def parse_list(i, indent):
        ordered = bool(re.match(r"\s*\d+\.\s", lines[i]))
        tag = "ol" if ordered else "ul"
        items = []
        pat = re.compile(r"^" + " " * indent + (r"\d+\.\s+(.*)$" if ordered else r"-\s+(.*)$"))
        while i < len(lines):
            m = pat.match(lines[i])
            if not m:
                break
            text, i = [m.group(1)], i + 1
            sub = ""
            while i < len(lines) and lines[i].strip():
                ln = lines[i]
                lead = len(ln) - len(ln.lstrip(" "))
                if lead >= indent + 2 and re.match(r"\s*(-|\d+\.)\s", ln):
                    sub_html, i = parse_list(i, lead)
                    sub += sub_html
                elif lead > indent and not sub:
                    text.append(ln.strip())
                    i += 1
                else:
                    break
            items.append(f"<li>{inline(' '.join(text))}{sub}</li>")
        return f"<{tag}>{''.join(items)}</{tag}>", i

    while i < len(lines):
        ln = lines[i]
        st = ln.strip()
        if not st:
            flush()
            i += 1
            continue
        m = re.fullmatch(r"\{\{\s*(\w+)\s*\}\}", st)
        if m:
            flush()
            out.append(directives.get(m.group(1), ""))
            i += 1
            continue
        m = re.match(r"^(#{2,3})\s+(.*)$", st)
        if m:
            flush()
            lvl = len(m.group(1))
            h = inline(m.group(2))
            out.append(f'<h{lvl} id="{slug_id(h, used)}">{h}</h{lvl}>')
            i += 1
            continue
        if re.match(r"^(-|\d+\.)\s", ln):
            flush()
            lst, i = parse_list(i, 0)
            out.append(lst)
            continue
        if st.startswith(">"):
            flush()
            q = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                q.append(lines[i].strip()[1:].strip())
                i += 1
            paras = [p for p in " ".join(x if x else "\n" for x in q).split("\n") if p.strip()]
            out.append('<div class="callout">' + "".join(f"<p>{inline(p.strip())}</p>" for p in paras) + "</div>")
            continue
        if st.startswith("|") and i + 1 < len(lines) and re.match(r"^\|?\s*:?-{2,}", lines[i + 1].strip()):
            flush()
            cells = lambda r: [c.strip() for c in r.strip().strip("|").split("|")]
            head = cells(st)
            i += 2
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append(cells(lines[i]))
                i += 1
            th = "".join(f'<th scope="col">{inline(c)}</th>' for c in head)
            tb = "".join("<tr>" + "".join((f'<th scope="row">{inline(c)}</th>' if k == 0 else f"<td>{inline(c)}</td>")
                                          for k, c in enumerate(r)) + "</tr>" for r in rows)
            out.append(f'<div class="table"><table><thead><tr>{th}</tr></thead><tbody>{tb}</tbody></table></div>')
            continue
        para.append(st)
        i += 1
    flush()
    return "\n".join(out)


def png_size(path):
    with open(path, "rb") as f:
        head = f.read(24)
    if head[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    return struct.unpack(">II", head[16:24])


def screens_html(names, lang):
    """Snímky web/android, svetlý a tmavý režim; existujúce sa skopírujú do docs/img, chýbajúce sa preskočia."""
    t = DT[lang]
    img_dir = os.path.join(DOCS_OUT, "img")
    os.makedirs(img_dir, exist_ok=True)
    figs = []
    for name in names:
        for plat, plat_label in SHOT_PLATFORMS:
            imgs = []
            for theme in ("light", "dark"):
                fname = f"{plat}-{name}-{theme}.png"
                dst = os.path.join(img_dir, fname)
                src = next((os.path.join(d, plat, f"{name}-{theme}-after.png") for d in SHOT_DIRS
                            if os.path.isfile(os.path.join(d, plat, f"{name}-{theme}-after.png"))), None)
                if src:
                    if not os.path.isfile(dst) or open(src, "rb").read() != open(dst, "rb").read():
                        shutil.copyfile(src, dst)
                elif not os.path.isfile(dst):
                    warn(f"snímka chýba (preskočená): {plat}/{name}-{theme}-after.png")
                    continue
                size = png_size(dst)
                wh = f' width="{size[0]}" height="{size[1]}"' if size else ""
                alt = f"{plat_label}: {name} ({t[theme]})"
                imgs.append(f'<img src="/docs/img/{fname}" alt="{html.escape(alt)}"{wh} loading="lazy" decoding="async">')
            if imgs:
                cls = "shot phone" if plat == "android" else "shot wide"
                figs.append(f'<figure class="{cls}"><div class="shot-imgs">{"".join(imgs)}</div>'
                            f'<figcaption>{plat_label} · {html.escape(" / ".join(t[x] for x in ("light", "dark")))}</figcaption></figure>')
    if not figs:
        return ""
    return f'<div class="shots" role="group" aria-label="{t["shots"]}">{"".join(figs)}</div>'


def vkey(v):
    return tuple(int(x) for x in re.findall(r"\d+", v))


def changelog_html(lang):
    """História zmien z „Čo je nové“ (App Store): appstore-listing/<verzia>/WHATS-NEW-{sk,en-US}.txt;
    verzie bez textu pre obchod môžu mať doplnok v docs/site/changelog/<verzia>/ (rovnaké mená súborov)."""
    fn = "WHATS-NEW-sk.txt" if lang == "sk" else "WHATS-NEW-en-US.txt"
    found = {}
    for base in (os.path.join(DOCS_SRC, "changelog"), os.path.join(REPO, "appstore-listing")):
        if not os.path.isdir(base):
            continue
        for v in os.listdir(base):
            f = os.path.join(base, v, fn)
            if re.fullmatch(r"\d+\.\d+\.\d+", v) and os.path.isfile(f):
                found[v] = f  # appstore-listing (druhý) má prednosť
    out = []
    for v in sorted(found, key=vkey, reverse=True):
        short = v[:-2] if v.endswith(".0") else v
        body = []
        for p in [p.strip() for p in open(found[v], encoding="utf-8").read().split("\n\n") if p.strip()]:
            m = re.match(r"^([^:.]{2,40}):\s+(.*)$", p, re.S)
            if m:
                body.append(f"<p><strong>{html.escape(m.group(1))}:</strong> {html.escape(m.group(2))}</p>")
            else:
                body.append(f"<p>{html.escape(p)}</p>")
        vid = "v" + v.replace(".", "-")
        out.append(f'<section class="release" id="{vid}"><h2>psst {html.escape(short)} '
                   f'<span class="ver">({DT[lang]["version"].lower()} {html.escape(v)})</span></h2>{"".join(body)}</section>')
    return "\n".join(out)


def docs_shell(lang, slug, title, desc, body, alt_exists):
    e = html.escape
    t = DT[lang]
    path = f"/docs/{lang}/" + ("" if slug == "index" else slug)
    other = "en" if lang == "sk" else "sk"
    def lang_href(l):
        return f"/docs/{l}/" + ("" if slug == "index" or not alt_exists else slug)
    langs = "".join(f'<a href="{lang_href(l)}" hreflang="{l}" lang="{l}" data-lang="{l}"'
                    f'{" aria-current=\"true\"" if l == lang else ""}>{"Slovensky" if l == "sk" else "English"}</a>'
                    for l in DOCS_LANGS)
    alts = "".join(f'<link rel="alternate" hreflang="{l}" href="{SITE}{lang_href(l)}">' for l in DOCS_LANGS)
    crumbs = "" if slug == "index" else (f'<nav class="doc-crumbs" aria-label="{t["breadcrumb"]}"><a href="/docs/{lang}/">'
                                         f'{t["docs"]}</a> <span aria-hidden="true">›</span> <span>{e(title)}</span></nav>')
    full_title = f"{title} · psst" if slug != "index" else t["docs_title"]
    return f'''<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(full_title)}</title>
<meta name="description" content="{e(desc)}">
<meta name="theme-color" content="#0b0f17">
<meta name="color-scheme" content="dark">
<link rel="canonical" href="{SITE}{path}">
{alts}
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="icon" href="/assets/img/icon-32.png" sizes="32x32" type="image/png">
<link rel="apple-touch-icon" href="/assets/img/icon-180.png">
<meta property="og:type" content="article">
<meta property="og:site_name" content="psst">
<meta property="og:title" content="{e(full_title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{SITE}{path}">
<meta property="og:image" content="{SITE}/assets/img/og-{lang}.png">
<link rel="stylesheet" href="/assets/site.css?v={CSS_V}">
<script src="/assets/lang.js" defer></script>
</head>
<body class="doc docs">
<header class="doc-head"><a class="doc-logo" href="/{lang}/"><img src="/assets/logo.svg" alt="" width="32" height="32">psst</a>
<nav class="doc-lang" aria-label="{t["lang_label"]} / {DT[other]["lang_label"]}">{langs}</nav></header>
{crumbs}
<main>
{body}
</main>
<footer class="doc-foot"><a href="/docs/{lang}/">{t["docs"]}</a> · <a href="/support">{t["help"]}</a> · <a href="/privacy">{t["privacy"]}</a> · <a href="/terms">{t["terms"]}</a><br>{e(OPERATOR['name'])} · <a href="mailto:{OPERATOR['email']}">{OPERATOR['email']}</a> · © 2026 GEOTON</footer>
</body>
</html>
'''


def build_docs():
    if not os.path.isdir(DOCS_SRC):
        print(f"docs: zdroj {DOCS_SRC} nie je (server) — ostávajú commitnuté www/docs", file=sys.stderr)
        return []
    feats = json.load(open(os.path.join(DOCS_SRC, "features.json"), encoding="utf-8"))
    order = feats["pages"]
    pages = {}
    for lang in DOCS_LANGS:
        for slug in order:
            f = os.path.join(DOCS_SRC, lang, f"{slug}.md")
            if os.path.isfile(f):
                pages[(lang, slug)] = parse_page(f)
            else:
                warn(f"stránka chýba: {lang}/{slug}.md")
    written = []
    for lang in DOCS_LANGS:
        d = os.path.join(DOCS_OUT, lang)
        os.makedirs(d, exist_ok=True)
        for old in os.listdir(d):
            if old.endswith(".html"):
                os.remove(os.path.join(d, old))
        t = DT[lang]
        avail = [s for s in order if (lang, s) in pages]
        topics = "".join(f'<li><a href="/docs/{lang}/{s}"><span class="t">{html.escape(pages[(lang, s)][0].get("title", s))}</span>'
                         f'<span class="d">{html.escape(pages[(lang, s)][0].get("summary", ""))}</span></a></li>' for s in avail)
        topics_html = f'<ul class="topics">{topics}</ul>'
        for k, slug in enumerate(avail):
            meta, md = pages[(lang, slug)]
            title = meta.get("title", slug)
            body_md = md_to_html(md, {"screens": screens_html(meta["screens"], lang), "topics": topics_html,
                                      "changelog": changelog_html(lang)})
            prev = avail[k - 1] if k > 0 else None
            nxt = avail[k + 1] if k + 1 < len(avail) else None
            pager = '<nav class="doc-pager" aria-label="' + t["topics"] + '">'
            if prev:
                pager += f'<a class="prev" href="/docs/{lang}/{prev}"><span>{t["prev"]}</span>{html.escape(pages[(lang, prev)][0]["title"])}</a>'
            pager += f'<a class="all" href="/docs/{lang}/">{t["all"]}</a>'
            if nxt:
                pager += f'<a class="next" href="/docs/{lang}/{nxt}"><span>{t["next"]}</span>{html.escape(pages[(lang, nxt)][0]["title"])}</a>'
            pager += "</nav>"
            body = (f'<h1>{html.escape(title)}</h1>\n<p class="meta">{html.escape(meta.get("summary", ""))}</p>\n'
                    f'{body_md}\n{pager}')
            other = "en" if lang == "sk" else "sk"
            with open(os.path.join(d, f"{slug}.html"), "w", encoding="utf-8") as f:
                f.write(docs_shell(lang, slug, title, meta.get("summary", title), body, (other, slug) in pages))
            written.append(f"docs/{lang}/{slug}.html")
        # index
        idx = os.path.join(DOCS_SRC, lang, "index.md")
        meta, md = parse_page(idx) if os.path.isfile(idx) else ({"title": t["docs_title"], "summary": ""}, "{{topics}}")
        body = (f'<h1>{html.escape(meta.get("title", t["docs_title"]))}</h1>\n'
                f'<p class="meta">{html.escape(meta.get("summary", ""))}</p>\n'
                + md_to_html(md, {"topics": topics_html, "screens": screens_html(meta["screens"], lang)}))
        with open(os.path.join(d, "index.html"), "w", encoding="utf-8") as f:
            f.write(docs_shell(lang, "index", meta.get("title", t["docs_title"]), meta.get("summary", ""), body, True))
        written.append(f"docs/{lang}/index.html")
    # /docs/ — výber jazyka (lang.js presmeruje podľa uloženej voľby / jazyka prehliadača, bez JS dva odkazy)
    with open(os.path.join(DOCS_OUT, "index.html"), "w", encoding="utf-8") as f:
        f.write(ROOT.replace("<title>psst</title>", "<title>psst – dokumentácia / documentation</title>")
                .replace('href="/sk/" hreflang="sk" lang="sk">Slovenčina', 'href="/docs/sk/" hreflang="sk" lang="sk">Dokumentácia (slovensky)')
                .replace('href="/en/" hreflang="en" lang="en">English', 'href="/docs/en/" hreflang="en" lang="en">Documentation (English)')
                .replace(f'hreflang="sk" href="{SITE}/sk/"', f'hreflang="sk" href="{SITE}/docs/sk/"')
                .replace(f'hreflang="en" href="{SITE}/en/"', f'hreflang="en" href="{SITE}/docs/en/"')
                .replace(f'hreflang="x-default" href="{SITE}/"', f'hreflang="x-default" href="{SITE}/docs/"'))
    written.append("docs/index.html")
    # sitemap.xml: úvodná stránka + dokumentácia (hreflang páry)
    urls = [("/sk/", "/en/")] + [(f"/docs/sk/{s}", f"/docs/en/{s}") for s in ["" ] + order
                                 if s == "" or ((("sk", s) in pages) and (("en", s) in pages))]
    xs = ['<?xml version="1.0" encoding="UTF-8"?>',
          '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">']
    for sk, en in urls:
        alt = (f'<xhtml:link rel="alternate" hreflang="sk" href="{SITE}{sk}"/>'
               f'<xhtml:link rel="alternate" hreflang="en" href="{SITE}{en}"/>')
        for u in (sk, en):
            xs.append(f"<url><loc>{SITE}{u}</loc>{alt}</url>")
    xs.append("</urlset>")
    with open(os.path.join(HERE, "sitemap.xml"), "w", encoding="utf-8") as f:
        f.write("\n".join(xs) + "\n")
    written.append("sitemap.xml")
    return written


if __name__ == "__main__":
    for code, t in T.items():
        os.makedirs(os.path.join(HERE, code), exist_ok=True)
        with open(os.path.join(HERE, code, "index.html"), "w", encoding="utf-8") as f:
            f.write(page(t))
    with open(os.path.join(HERE, "index.html"), "w", encoding="utf-8") as f:
        f.write(ROOT)
    with open(os.path.join(HERE, "404.html"), "w", encoding="utf-8") as f:
        f.write(NOT_FOUND)
    for slug in PAGES:
        with open(os.path.join(HERE, f"{slug}.html"), "w", encoding="utf-8") as f:
            f.write(legal_page(slug))
    print("ok: index.html, 404.html, sk/index.html, en/index.html,", ", ".join(f"{s}.html" for s in PAGES))
    docs = build_docs()
    if docs:
        print(f"ok: {len(docs)} súborov dokumentácie v {DOCS_OUT} (+ sitemap.xml)")
    for w in WARNINGS:
        print("warning:", w, file=sys.stderr)
