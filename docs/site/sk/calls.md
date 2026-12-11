---
title: Hovory
summary: Hlasové a video hovory jeden na jedného aj v skupine, šifrované medzi zariadeniami, cez vlastný server hovorov psst.
screens: chat
---
psst vie hlasové a video hovory s jedným človekom aj v skupine. Hovory idú cez vlastný server hovorov psst (call.psst.pro), nie cez služby tretích strán.

{{screens}}

## Čo to robí

- **Hlasový a video hovor** v priamom rozhovore aj v skupine.
- **Skupinový hovor:** pripojiť sa môže každý člen skupiny.
- **Zdieľanie obrazovky** na webe a v desktopovej aplikácii.
- Hovor funguje aj v sieti, ktorá blokuje UDP: spojenie prejde cez TCP alebo cez TURN na porte 443.
- **Prichádzajúci hovor** zvoní ako bežný telefonát aj pri zamknutom telefóne (iPhone cez CallKit, Android na celej obrazovke).

## Kde to nájdete

- V hlavičke rozhovoru alebo skupiny sú ikony hlasového a video hovoru.
- Prebiehajúci hovor v skupine sa ukáže v rozhovore; pripojíte sa tlačidlom **Pripojiť sa** (Join).
- Nastavenia zvonenia a povolení: **Nastavenia → Upozornenia a hovory** (viac v časti [Notifikácie](/docs/sk/notifications)).

## Zapnutie a vypnutie

- Hovory sú dostupné vždy, netreba ich zapínať.
- Pri prvom hovore aplikácia požiada o prístup k mikrofónu, pri videu aj ku kamere.
- Ak nechcete, aby vám zvonili hovory z niektorého rozhovoru, stlmte jeho upozornenia.
- **Android:** aby sa prichádzajúci hovor ukázal na celej zamknutej obrazovke, musí byť povolené „upozornenia na celú obrazovku“. psst vás na to upozorní a otvorí priamo správne systémové nastavenie.

## Kto to môže používať

Každý účastník priameho rozhovoru a každý člen skupiny. Server psst predvolene dovoľuje pripojiť sa do hovoru každému členovi izby.

## Platformy

| Platforma | Stav |
|---|---|
| iPhone | Áno, hlas aj video; prichádzajúci hovor cez CallKit. |
| Android | Áno, hlas aj video; prichádzajúci hovor na celej obrazovke aj pri zamknutom telefóne. Vlastnú obrazovku zdieľať nevie, zdieľanie od iných vidí. |
| Web | Áno, hlas, video aj zdieľanie obrazovky, kým je karta otvorená. |
| Desktop (Windows, macOS) | Áno, hlas, video aj zdieľanie obrazovky. |

## Obmedzenia

- **Android** nemá tlačidlo na zdieľanie obrazovky (obmedzenie komponentu hovorov z pôvodného projektu Element).
- **Android:** bez povolenia „upozornenia na celú obrazovku“ sa prichádzajúci hovor pri zamknutom telefóne ukáže len ako notifikácia.
- **Web:** prichádzajúci hovor zazvoní, len keď je psst v prehliadači otvorená; inak dostanete nanajvýš upozornenie bez obsahu.
- **iPhone:** hovor medzi dvoma ľuďmi zvoní aj pri zatvorenej aplikácii a zamknutom telefóne od verzie 27.01.0 (build 16). Server vtedy pošle iPhonu systémové prebudenie pre hovory (Apple PushKit), ktoré obsahuje len izbu, zobrazované meno volajúceho a či ide o hlasový alebo video hovor – nikdy obsah správ. Hovory v skupinách nezvonia, prídu ako upozornenie. Ak volajúci zloží skôr, než prijmete, iPhone môže chvíľu zvoniť ďalej (najviac 45 sekúnd).
- Počas hovoru sa nedá pripojiť k [vysielačke](/docs/sk/walkie-talkie).

## Súkromie: čo je šifrované a čo vidí server

- Zvuk a video sú **šifrované medzi zariadeniami** (každý účastník má vlastné kľúče) a prenášané šifrovane (DTLS-SRTP). Hovory sa nenahrávajú.
- Server hovorov (LiveKit na call.psst.pro) vidí, kto sa a kedy pripojil k hovoru a z akej IP adresy, nie obsah.
- Server psst vidí, že v rozhovore prebieha hovor a kto je v ňom (stav hovoru v izbe).

Viac: [Súkromie](/docs/sk/privacy).
