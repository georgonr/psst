---
title: Upozornenia bez Google služieb (GrapheneOS)
summary: Ako psst na Androide bez služieb Google (napríklad GrapheneOS) doručuje správy, hovory a vysielačku cez vlastný push server psst.
---
Na telefóne so službami Google doručuje psst upozornenia cez Google (FCM). Na telefóne **bez služieb Google** – napríklad GrapheneOS, LineageOS bez microG alebo telefón, kde ste služby Google vypli – ich doručuje **psst push**: aplikácia drží jedno šifrované spojenie s vlastným push serverom psst. Nič ďalšie (ntfy ani inú aplikáciu) inštalovať netreba.

## Čo to robí

- Doručí upozornenie na novú správu, zmienku a pozvánku, aj keď je telefón zamknutý a aplikácia zatvorená.
- Prichádzajúci hovor zazvoní na celej obrazovke rovnako ako so službami Google.
- Zobudí vysielačku: keď vás niekto volá na vysielačku, príde upozornenie **„… ťa volá na vysielačku“**.
- Overenie nového zariadenia funguje rovnako ako so službami Google.

## Kde to nájdete

- **Nastavenia → Oznámenia → Pokročilé nastavenia → Doručovanie upozornení**: **Google (FCM)** alebo **psst push (bez služieb Google)**.
- **Nastavenia → Oznámenia → Riešenie problémov s upozorneniami** – otestuje spojenie s push serverom, registráciu na serveri psst a pošle skúšobné upozornenie.
- V lište upozornení je tiché trvalé upozornenie **„Spojenie pre upozornenia“** – to je spojenie s push serverom.

## Zapnutie a vypnutie

- Netreba nič zapínať: ak telefón nemá služby Google, psst push sa vyberie sám pri prihlásení alebo spustení aplikácie. Ak ich má, použije sa Google (FCM).
- Prepnúť sa dá ručne v **Nastavenia → Oznámenia → Pokročilé nastavenia → Doručovanie upozornení** (napríklad ak chcete psst push aj na telefóne so službami Google).
- Pre spoľahlivé doručenie nastavte v systéme **Aplikácie → psst → Batéria → Bez obmedzení**.
- Vypnutie: upozornenia psst vypnete v systémových nastaveniach; spojenie sa zruší aj odhlásením.

## Kto to môže používať

Každý používateľ psst na Androide (aplikácia z app.psst.pro/download aj z Google Play). Na iPhone, webe a desktope sa nepoužíva – tam doručuje Apple, prehliadač alebo bežiaca aplikácia.

## Platformy

| Platforma | Stav |
|---|---|
| Android bez služieb Google (GrapheneOS a pod.) | Áno, psst push (vybraný automaticky). Overené na Pixel 8 s GrapheneOS. |
| Android so službami Google | Google (FCM) automaticky; psst push sa dá zapnúť ručne. |
| iPhone, web, desktop | Nie (nepotrebujú to). |

## Obmedzenia

- Aplikácia drží trvalé spojenie, preto v lište ostáva tiché upozornenie „Spojenie pre upozornenia“; spotreba batérie je malá, no o niečo vyššia ako pri FCM.
- Ak systém aplikáciu obmedzí na pozadí (batéria „Optimalizovaná“ alebo „Obmedzená“), upozornenia môžu meškať.
- Bez internetu upozornenia neprídu; po pripojení sa doručia tie z posledných 24 hodín.
- Vysielačku po zobudení pripojíte ťuknutím na upozornenie – Android nedovolí zapnúť mikrofón aplikácii na pozadí bez vašej akcie.

## Súkromie: čo je šifrované a čo vidí server

- Push server psst beží na tom istom serveri psst v EÚ ako zvyšok služby. Google ani iná tretia strana sa do cesty nedostane.
- Server dostane rovnaké údaje ako Google pri FCM: **identifikátor udalosti a miestnosti, počet neprečítaných, náhodný identifikátor zariadenia (tému) a čas**. Text správ, mená ani odosielateľa nevidí; pri hovore a pozvánke na vysielačku vidí ID miestnosti a Matrix ID volajúceho.
- Upozornenia čakajú na serveri najviac 24 hodín (pre prípad, že je telefón offline). Spojenie je šifrované (HTTPS); IP adresu telefónu vidí server ako pri každom pripojení.
- Odoberať upozornenia môže len zariadenie, ktoré pozná náhodnú tému; posielať do nej môže len server psst.

Viac: [Notifikácie](/docs/sk/notifications), [Súkromie](/docs/sk/privacy).
