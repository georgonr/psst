---
title: Notifikácie
summary: Ako psst doručuje upozornenia na správy a hovory, ako ich nastaviť a čo pri tom vidia Google a Apple.
screens: settings
---
psst upozorní na nové správy, zmienky a hovory. Upozornenie nesie len informáciu, že niečo prišlo; text si aplikácia stiahne zo servera psst a dešifruje v zariadení.

{{screens}}

## Čo to robí

- Upozorní na novú správu, zmienku, pozvánku a prichádzajúci hovor.
- Na Androide a iPhone zobrazí meno odosielateľa a text, ktoré si aplikácia dešifruje sama v telefóne.
- Obrazovka **Upozornenia a hovory** ukazuje skutočný stav všetkého, čo upozornenia potrebujú, a chýbajúce veci vám pomôže zapnúť.

## Kde to nájdete

- **Nastavenia → Upozornenia a hovory** (Android, iPhone, web aj desktop).
- Upozornenia jedného rozhovoru: detail rozhovoru → **Upozornenia** (všetky správy, len zmienky, stlmiť). Kanál stlmíte v jeho detaile → **Stlmiť**.

## Zapnutie a vypnutie

- Pri prvom spustení aplikácia požiada o povolenie upozornení. Ak niečo chýba, obrazovka **Upozornenia a hovory** sa po inštalácii a po každej aktualizácii otvorí sama a chýbajúce položky si vyžiada postupne.
- **Android** ukazuje prepínače: upozornenia povolené, vyskakovacie okno, zamknutá obrazovka, hovory na celú obrazovku, bez obmedzenia batérie, zvuk a vibrácie, zvonenie hovorov, rozsvietiť obrazovku, mikrofón a kamera. Tlačidlo **Zapnúť všetko potrebné** ich prejde za sebou.
- Na všetkých platformách sú tlačidlá na testovacie upozornenie a test zvonenia.
- Vypnutie: povolenie vypnete v systémových nastaveniach (aplikácia vám ich otvorí), jednotlivé rozhovory stlmíte v ich detaile.

## Kto to môže používať

Každý používateľ na svojich zariadeniach. Nastavenia platia pre to zariadenie, na ktorom ich zmeníte; stlmenie rozhovoru platí pre celý účet.

## Platformy

| Platforma | Stav |
|---|---|
| iPhone | Áno, cez Apple (APNs). Hovory cez CallKit. |
| Android | Áno, cez Google (Firebase Cloud Messaging); bez služieb Google cez vlastný psst push ([Upozornenia bez Google služieb](/docs/sk/notifications-without-google)). Na niektorých telefónoch (napríklad Samsung) treba povoliť vyskakovacie okno, zamknutú obrazovku a batériu bez obmedzení. |
| Web | Áno, cez Web Push, aj keď je karta na pozadí alebo zatvorená, ak beží prehliadač. Overené v Chrome; Firefox a Safari neboli testované. |
| Desktop (Windows, macOS) | Áno, kým aplikácia beží (aj zatvorená do lišty alebo v Docku). Push na pozadí bez bežiacej aplikácie nie je. |

## Obmedzenia

- **Desktop** nemá vlastný push: ak aplikáciu úplne ukončíte, upozornenia neprídu.
- **Web** potrebuje bežiaci prehliadač a povolené upozornenia pre app.psst.pro.
- **Android:** ak systém obmedzí aplikáciu na pozadí, upozornenia môžu meškať. Na obrazovke **Upozornenia a hovory** je návod, ako nastaviť batériu na **Bez obmedzení**.
- **Android 14 a novší:** prichádzajúci hovor na celej obrazovke potrebuje povolenie „upozornenia na celú obrazovku“; rozsvietenie displeja pri správe potrebuje povolenie „Zapnúť obrazovku“.

## Súkromie: čo je šifrované a čo vidí server

- Server psst posiela doručovacej službe len **identifikátor udalosti a miestnosti a počet neprečítaných**, nikdy text ani odosielateľa, ani v zašifrovanej podobe.
- Upozornenia doručuje na Androide **Google (FCM)**, na iPhone **Apple (APNs)**, na webe push služba vášho prehliadača. Tieto služby vidia, že vášmu zariadeniu prišlo upozornenie od psst, a token zariadenia.
- Webové upozornenie znie len „psst – Nová správa“, bez obsahu.
- psst nepoužíva analytiku ani iné služby Google okrem doručovania upozornení.

Viac: [Súkromie](/docs/sk/privacy).
