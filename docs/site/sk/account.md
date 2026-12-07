---
title: Účet a prihlásenie
summary: Vytvorenie účtu, prihlásenie cez server psst, prihlásenie nového zariadenia QR kódom, zmena hesla, zámok aplikácie a zmazanie účtu.
screens: settings, profile
---
Účet psst má tvar `@meno:psst.pro`. Vytvára sa a spravuje na prihlasovacej stránke nášho servera (chat.psst.pro/auth), ktorú aplikácie otvárajú v systémovom prehliadači alebo v okne prehliadača v aplikácii.

## Čo to robí

- **Vytvorenie účtu:** ktokoľvek od 18 rokov si zvolí meno účtu a heslo, prejde overením hCaptcha a potvrdí vek a súhlas s [Podmienkami](/terms). E-mail nie je povinný.
- **Prihlásenie:** meno účtu a heslo na stránke servera psst. Pri prvom prihlásení na novom zariadení ho treba potvrdiť (pozrite [Overenie zariadení a záloha kľúča](/docs/sk/verification)).
- **Prihlásenie QR kódom:** na prihlásenom webe alebo počítači zvoľte **Link new device** a zobrazí sa QR kód; v novom telefóne zvoľte **Sign in with QR code** a naskenujte ho. Potom opíšete dvojciferný kód a na stránke servera potvrdíte prístup. Celý postup musíte stihnúť do 5 minút.
- **Správa účtu:** zmena hesla, zoznam prihlásených zariadení a ich odhlásenie, zmazanie účtu.
- **Zámok aplikácie** (iPhone a Android): kód PIN, prípadne Face ID alebo odtlačok prsta.

## Kde to nájdete

{{screens}}

- **iPhone a Android:** Nastavenia → **Manage account & devices** (správa účtu a zariadení) otvorí stránku účtu na serveri. Zámok aplikácie je v nastaveniach v časti **Zámok obrazovky**.
- **Web a počítač:** Nastavenia → **Account** → **Manage account**. Prihlásenie ďalšieho zariadenia: **Link new device**.
- Na webe je stránka účtu aj priamo na [chat.psst.pro/auth/account](https://chat.psst.pro/auth/account/).

## Zapnutie a vypnutie

Účet existuje, kým ho nezmažete. Zámok aplikácie je predvolene vypnutý, zapnete ho v nastaveniach. Odhlásenie zariadenia: v nastaveniach zariadenie odstráňte (**Remove this device**) alebo ho odhláste zo stránky účtu.

**Zmazanie účtu:** Nastavenia → **Manage account & devices** → **Delete account** → potvrdenie. Celý postup, aj žiadosť e-mailom bez prihlásenia, je na [psst.pro/delete-account](/delete-account). Zmazaný účet sa nedá obnoviť a jeho meno sa už nedá znova použiť.

## Kto to môže používať

Každý od 18 rokov. Zabudnuté heslo vám vie nastaviť správca servera na žiadosť cez [Pomoc a kontakt](/support); staršie šifrované správy však bez kľúča na obnovenie neobnoví nikto.

## Platformy

| Platforma | Stav |
|---|---|
| iPhone | Registrácia, prihlásenie aj QR prihlásenie; zámok aplikácie s Face ID. |
| Android | Registrácia, prihlásenie aj QR prihlásenie; zámok aplikácie s odtlačkom prsta. |
| Web | Registrácia, prihlásenie; zobrazí QR kód na prihlásenie ďalšieho zariadenia. Zámok aplikácie nie je. |
| Desktop (Windows, macOS) | Ako web; prihlásenie prebieha v systémovom prehliadači. Zámok aplikácie nie je. |

## Obmedzenia

- Ľudí nemožno hľadať podľa časti mena ani prezerať zoznam členov; nájdete ich len podľa presného mena účtu.
- Z jednej IP adresy sa dá vytvoriť len niekoľko účtov za krátky čas (ochrana proti zneužitiu).
- QR prihlásenie treba dokončiť do 5 minút.
- Hromadné alebo automatizované zakladanie účtov Podmienky zakazujú.

## Súkromie: čo je šifrované a čo vidí server

- Server uchováva meno účtu, zobrazované meno, avatar, heslo (len ako hash), zoznam vašich zariadení a IP adresy pri prihlásení. E-mail len vtedy, ak ho pridáte.
- Overenie hCaptcha pri registrácii spracúva IP adresu a údaje o prehliadači (podrobnosti v [Zásadách ochrany súkromia](/privacy)).
- Pri zmazaní účtu sa profil vymaže. Správy, ktoré už dostali iní, im ostanú; v šifrovaných rozhovoroch sú na serveri len šifrované.
