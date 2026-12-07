---
title: Desktop a web
summary: psst v prehliadači na app.psst.pro a ako aplikácia pre Windows a macOS – čo funguje rovnako ako v telefóne a čo inak.
screens: list
---
psst používate aj v prehliadači na [app.psst.pro](https://app.psst.pro/) a v desktopovej aplikácii pre Windows a macOS. Ide o ten istý účet a tie isté rozhovory ako v telefóne.

{{screens}}

## Čo to robí

- Rozhovory, skupiny, kanály, komunity, vlákna a témy, hovory aj zdieľanie obrazovky.
- Okrúhle videá, hlasové správy (aj orezanie), zoznamy úloh, Uložené, priečinky a naplánované správy.
- [Vysielačka](/docs/sk/walkie-talkie) – tlačidlom alebo podržaním medzerníka.
- Vyhľadávanie v správach, aj v šifrovaných rozhovoroch.
- Prihlásenie nového telefónu QR kódom (**Prepojiť nové zariadenie**).

## Kde to nájdete

- **Web:** [app.psst.pro](https://app.psst.pro/) v Chrome, Edge, Firefoxe alebo Safari.
- **Desktop:** inštalačné súbory pre Windows (MSI a EXE) a macOS (DMG) sú na [app.psst.pro/download](https://app.psst.pro/download/). Viac nájdete v časti [Inštalácia a aktualizácia](/docs/sk/install).
- Navigácia: ľavý panel s Domovom, komunitami a vysielačkou, vedľa zoznam rozhovorov.

## Zapnutie a vypnutie

- Prihlásite sa menom účtu a heslom na prihlasovacej stránke psst. Nové zariadenie potom potvrdíte iným zariadením alebo kľúčom na obnovenie (viac v časti [Overenie zariadení a záloha kľúča](/docs/sk/verification)).
- Odhlásenie: **Nastavenia → Účet → Odstrániť toto zariadenie** (Remove this device).
- Desktopová aplikácia môže po zatvorení okna bežať v lište a spúšťať sa po prihlásení do systému; nastavíte to v **Nastavenia → Upozornenia a hovory**.

## Kto to môže používať

Ktokoľvek s účtom psst. Web nepotrebuje inštaláciu.

## Platformy

| Platforma | Stav |
|---|---|
| iPhone | Používajte aplikáciu z App Store. |
| Android | Používajte aplikáciu z Google Play alebo APK. |
| Web | Áno, app.psst.pro. |
| Desktop (Windows, macOS) | Áno. macOS: podpísaná a notarizovaná aplikácia (Intel aj Apple Silicon). Windows: inštalátor zatiaľ nie je podpísaný certifikátom, Windows preto môže pri inštalácii zobraziť varovanie. |

## Obmedzenia

- **Vysielačka** funguje len pri otvorenom okne alebo karte.
- **Naplánované správy v šifrovaných rozhovoroch** čakajú v prehliadači alebo v aplikácii a odídu, len kým je psst otvorená. Na pozadí ich web ani desktop neposielajú; aplikácia to povie. V nešifrovaných rozhovoroch ich pošle server.
- **Upozornenia:** web cez Web Push, kým beží prehliadač; desktop len kým aplikácia beží (viac v časti [Notifikácie](/docs/sk/notifications)).
- **Okrúhle video** sa vo Firefoxe nedá nahrávať, len prehrávať.
- **Aktualizácie desktopu** sa neinštalujú samy: aplikácia po štarte a raz denne skontroluje novú verziu a upozorní vás s odkazom na stránku na stiahnutie.
- LoRa na webe a desktope nie je.
- Ochrana obrazovky: desktop zabráni snímke okna počas chráneného rozhovoru; web to nedokáže, len zobrazí upozornenie.

## Súkromie: čo je šifrované a čo vidí server

- Šifrovacie kľúče a prihlásenie sú uložené v prehliadači alebo v aplikácii na vašom počítači.
- **Vyhľadávanie:** index je len vo vašom prehliadači (IndexedDB), každý záznam je zašifrovaný (AES-GCM) kľúčom, ktorý sa nedá z prehliadača vyexportovať. Pri odhlásení sa zmaže. Desktop má vlastný šifrovaný index.
- Server vidí to isté ako pri telefóne: metadáta, nie obsah šifrovaných správ. Viac nájdete v časti [Súkromie](/docs/sk/privacy).
- Stránka nepoužíva reklamné ani analytické cookies.
