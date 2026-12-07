# Dokumentácia psst.pro/docs (zdroj)

- `sk/<slug>.md`, `en/<slug>.md` — jedna stránka na tému; slugy a poradie sú v `features.json` (`pages`). Appky
  otvárajú `https://psst.pro/docs/<sk|en>/<slug>`, preto sa slug nemení.
- Front matter `title`, `summary`, `screens` (snímky `docs/ux-2701/<web|android>/<screen>-<light|dark>-after.png`,
  vložia sa na riadok `{{screens}}`). Stránka funkcie má 7 sekcií: Čo to robí, Kde to nájdete, Zapnutie a vypnutie,
  Kto to môže používať, Platformy, Obmedzenia, Súkromie: čo je šifrované a čo vidí server (EN rovnako).
- `changelog/<verzia>/WHATS-NEW-{sk,en-US}.txt` — len pre verzie bez textu v `appstore-listing/<verzia>/`.
- **Pravidlo vydania:** každá funkcia vo vydaní má slug v `features.json` → `releases[<verzia>]` a stránku v oboch
  jazykoch. Kontrola: `python3 scripts/docs/check-docs.py` (exit 1 pri chybe).
- **Build:** `python3 server/www/build.py` → `server/www/docs/` a `server/www/sitemap.xml` (commitnúť; server zdroj
  nemá a nasadí commitnuté HTML).
