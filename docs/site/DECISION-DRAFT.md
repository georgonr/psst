**D1xx — Dokumentácia psst.pro/docs, História zmien z „Čo je nové“ a kontrola pred vydaním (R-2701-UX H).**
(Návrh pre koordinátora; číslo doplní pri zlúčení do DECISIONS.md.)
- **Obsah:** `docs/site/<sk|en>/<slug>.md`, jedna stránka na tému pomocníka v appkách (20 slugov z tabuľky C/H spec
  R-2701-UX + `index.md`), po slovensky aj po anglicky. Stránka funkcie má vždy 7 sekcií: čo robí, kde je, zapnutie
  a vypnutie, kto ju môže používať, platformy, obmedzenia, súkromie (čo je šifrované a čo vidí server). Vzor:
  telegram.org/faq. Texty len pravdivé, podľa DECISIONS: verejné miestnosti v adresári servera nie sú E2EE (D65),
  vysielačka na webe/desktope len pri otvorenom okne, zvuk vysielačky na iPhone na pozadí neoverený (D133), uvítacia
  správa potrebuje online zariadenie správcu (D131), zákaz preposielania platí len v appkách psst (D127).
  Vysielačka je opísaná v novom dizajne R-2701-UX A (karta, tri druhy, obrazovka, tlačidlo v profile, ikona v hlavičke,
  prepínač v „Hlas a video“). Sekcia „API a boty – pripravujeme (27.02)“ je len krátky popis bez návodu; návrh je v
  `docs/design/27.02-api-boty.md` (neimplementované).
- **URL:** `https://psst.pro/docs/<sk|en>/<slug>` (presne tie, ktoré otvárajú appky), `/docs/<lang>/` = obsah,
  `/docs/` vyberie jazyk ako koreň (lang.js), `/pomoc` → `/docs/sk/`, `/help` → `/docs/en/`. `.html` a lomka na
  konci presmerujú na tvar bez prípony (`www.conf`, vždy `https://$host`, vhost je za proxy_protocol na 8443).
  V pätičke psst.pro a právnych stránok odkaz „Dokumentácia“ / “Documentation”.
- **Generátor:** `server/www/build.py` (bez závislostí, malá podmnožina Markdownu, rovnaký vzhľad ako právne stránky,
  prepínač jazyka na každej stránke, `hreflang`, sitemap.xml s dokumentáciou). Bez inline štýlov a skriptov, CSP
  `www.conf` sa nemení. Na serveri zdroj `docs/site` nie je (rsync len `server/`), preto sa HTML generuje lokálne a
  **commituje** (`server/www/docs/`, `server/www/sitemap.xml`); `deploy.sh` ho nasadí rsyncom ako zvyšok `www/`.
  Oprava popri tom: koreň a 404 mali v `hreflang` doslovne `{SITE}`.
- **Snímky:** `docs/ux-2701/<web|android>/<screen>-<light|dark>-after.png` (aj `~/Developer/psst/docs/ux-2701`,
  `DOCS_SHOTS`); generátor skopíruje existujúce do `www/docs/img/` (svetlý aj tmavý režim vedľa seba), chýbajúce
  preskočí s varovaním. Už skopírované ostanú, aj keď zdroj na stroji chýba.
- **História zmien:** stránka `changelog` sa skladá z `appstore-listing/<verzia>/WHATS-NEW-{sk,en-US}.txt` (najnovšia
  prvá); verzie bez textu pre App Store (26.11.1, 26.12.0) majú doplnok v `docs/site/changelog/<verzia>/`.
- **Pravidlo vydania:** `docs/site/features.json` = `pages` (obsah), `guides`, `releases[<verzia>]` (slugy funkcií
  vydania). `scripts/docs/check-docs.py` zlyhá, ak funkcia vydania nemá stránku v oboch jazykoch, stránka je len v
  jednom jazyku, chýba povinná sekcia alebo front matter, interný odkaz vedie nikam, alebo chýba „Čo je nové“ pre
  `VERSION`. Nová funkcia = slug do `releases` + dve stránky. CI a vydanie webu: `python3 scripts/docs/check-docs.py`
  (a `python3 server/www/build.py && git diff --exit-code server/www/docs`, aby commitnuté HTML zodpovedalo zdroju).
- **Obchody 27.01.0:** „Čo je nové“ App Store SK 1 100 / EN 1 132 znakov, Play SK 432 / EN 433 (limit 500), s novou
  kartou Vysielačka a Pomocníkom. `APP-REVIEW-NOTE-PTT.txt` opisuje nový postup (karta → 1:1 s `review-partner` →
  Pripojiť → Drž a hovor → systémové Push to Talk na zamknutej obrazovke → Odpojiť), 1 765 znakov, vkladá sa namiesto
  odseku o LoRa; heslá nie sú v súboroch.
