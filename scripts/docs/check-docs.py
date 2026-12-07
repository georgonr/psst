#!/usr/bin/env python3
"""Kontrola dokumentácie psst.pro/docs pred vydaním (R-2701-UX H). Bez závislostí, exit 0 = OK, 1 = chyby.

    python3 scripts/docs/check-docs.py                 # všetky verzie z manifestu + Čo je nové pre VERSION
    python3 scripts/docs/check-docs.py --version 27.01.0   # len funkcie tejto verzie (+ celková štruktúra)

Pravidlo (manifest docs/site/features.json):
- `pages`: všetky témy (slug = URL https://psst.pro/docs/<sk|en>/<slug>); `guides`: stránky bez povinných sekcií;
  `releases`: pre každú verziu slugy funkcií, ktoré priniesla alebo zmenila.
- Chyba, ak:
  1. slug z `pages` alebo z `releases` nemá stránku docs/site/sk/<slug>.md alebo docs/site/en/<slug>.md;
  2. slug v `releases` nie je v `pages` (nová téma sa musí pridať aj do obsahu);
  3. stránka existuje len v jednom jazyku, alebo .md mimo `pages` (okrem index.md);
  4. chýba front matter `title` / `summary`;
  5. stránka funkcie (mimo `guides`) nemá všetkých 7 povinných sekcií `##` v danom poradí;
  6. interný odkaz /docs/<lang>/<slug> vedie na neexistujúcu stránku alebo do iného jazyka;
  7. pre kontrolovanú verziu (predvolene súbor VERSION) chýba appstore-listing/<verzia>/WHATS-NEW-{sk,en-US}.txt
     alebo docs/site/changelog/<verzia>/… (zdroj stránky História zmien).
"""
import argparse
import json
import os
import re
import sys

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SITE = os.path.join(REPO, "docs", "site")
LANGS = ("sk", "en")
REQUIRED = {
    "sk": ["Čo to robí", "Kde to nájdete", "Zapnutie a vypnutie", "Kto to môže používať", "Platformy", "Obmedzenia",
           "Súkromie: čo je šifrované a čo vidí server"],
    "en": ["What it does", "Where to find it", "Turning it on and off", "Who can use it", "Platforms", "Limits",
           "Privacy: what is encrypted and what the server sees"],
}


def front(path):
    text = open(path, encoding="utf-8").read()
    meta = {}
    if text.startswith("---\n") and "\n---\n" in text[4:]:
        end = text.index("\n---\n", 4)
        for line in text[4:end].splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                meta[k.strip()] = v.split("  #", 1)[0].strip()
        text = text[end + 5:]
    return meta, text


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--version", help="kontrolovať len funkcie tejto verzie (predvolene všetky; Čo je nové pre VERSION)")
    args = ap.parse_args()
    errors = []
    man = json.load(open(os.path.join(SITE, "features.json"), encoding="utf-8"))
    pages, guides, releases = man["pages"], set(man.get("guides", [])), man.get("releases", {})
    version = args.version or open(os.path.join(REPO, "VERSION")).read().strip()
    if args.version and args.version not in releases:
        errors.append(f"features.json: verzia {args.version} nemá zoznam funkcií v releases")
    checked = {args.version: releases.get(args.version, [])} if args.version else releases

    for v, slugs in checked.items():
        for s in slugs:
            if s not in pages:
                errors.append(f"features.json: funkcia „{s}“ (verzia {v}) nie je v pages")
            for lang in LANGS:
                if not os.path.isfile(os.path.join(SITE, lang, f"{s}.md")):
                    errors.append(f"verzia {v}: funkcia „{s}“ nemá stránku docs/site/{lang}/{s}.md")

    existing = {lang: {f[:-3] for f in os.listdir(os.path.join(SITE, lang)) if f.endswith(".md")}
                for lang in LANGS if os.path.isdir(os.path.join(SITE, lang))}
    for lang in LANGS:
        have = existing.get(lang, set())
        for s in pages:
            if s not in have:
                errors.append(f"chýba stránka docs/site/{lang}/{s}.md")
        for s in sorted(have - set(pages) - {"index"}):
            errors.append(f"docs/site/{lang}/{s}.md nie je v features.json pages")
        other = "en" if lang == "sk" else "sk"
        for s in sorted(have - existing.get(other, set())):
            errors.append(f"docs/site/{lang}/{s}.md nemá preklad docs/site/{other}/{s}.md")

    link = re.compile(r"\]\(/docs/([a-z]+)/([a-z0-9-]*)/?(#[^)]*)?\)")
    for lang in LANGS:
        for s in sorted(existing.get(lang, set())):
            path = os.path.join(SITE, lang, f"{s}.md")
            meta, body = front(path)
            rel = f"docs/site/{lang}/{s}.md"
            for k in ("title", "summary"):
                if not meta.get(k):
                    errors.append(f"{rel}: chýba {k} vo front matter")
            if s in pages and s not in guides and s != "index":
                heads = [h.strip() for h in re.findall(r"^##\s+(.+)$", body, re.M)]
                pos = -1
                for req in REQUIRED[lang]:
                    if req not in heads:
                        errors.append(f"{rel}: chýba sekcia „## {req}“")
                    elif heads.index(req) < pos:
                        errors.append(f"{rel}: sekcia „## {req}“ nie je v poradí")
                    else:
                        pos = heads.index(req)
            for m in link.finditer(body):
                l2, target = m.group(1), m.group(2)
                if l2 != lang:
                    errors.append(f"{rel}: odkaz do iného jazyka /docs/{l2}/{target}")
                elif target and target not in existing.get(lang, set()):
                    errors.append(f"{rel}: odkaz na neexistujúcu stránku /docs/{l2}/{target}")

    for fn in ("WHATS-NEW-sk.txt", "WHATS-NEW-en-US.txt"):
        cands = [os.path.join(REPO, "appstore-listing", version, fn), os.path.join(SITE, "changelog", version, fn)]
        if not any(os.path.isfile(c) and open(c, encoding="utf-8").read().strip() for c in cands):
            errors.append(f"verzia {version}: chýba Čo je nové appstore-listing/{version}/{fn} (História zmien)")

    if errors:
        print(f"check-docs: {len(errors)} chýb", file=sys.stderr)
        for e in errors:
            print("  ✗", e, file=sys.stderr)
        return 1
    n = {lang: len(existing.get(lang, ())) for lang in LANGS}
    print(f"check-docs: OK — {n['sk']} stránok SK, {n['en']} EN, verzie {', '.join(sorted(checked, reverse=True))}; "
          f"Čo je nové {version} SK+EN")
    return 0


if __name__ == "__main__":
    sys.exit(main())
