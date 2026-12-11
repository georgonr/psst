---
title: Časté otázky
summary: Krátke odpovede na najčastejšie otázky o účte, šifrovaní, upozorneniach, vysielačke a aplikáciách psst.
screens:
---
Krátke odpovede na najčastejšie otázky. Podrobnosti nájdete na stránkach jednotlivých tém.

## Čo je psst?

Komunikátor na správy, hovory a vysielačku pre iPhone, Android, Windows, macOS a web. Je postavený na otvorenom protokole Matrix a beží na vlastnom serveri psst.pro v EÚ. Prevádzkovateľ je MACET, s.r.o.

## Kto si môže vytvoriť účet?

Ktokoľvek od 18 rokov. V aplikácii alebo na [app.psst.pro](https://app.psst.pro/) zvoľte **Create account** (Vytvoriť účet), vyberte si meno účtu a heslo, prejdite overením hCaptcha a potvrďte vek a súhlas s [Podmienkami](/terms). Viac nájdete v časti [Účet a prihlásenie](/docs/sk/account).

## Prečo nenájdem človeka podľa mena?

Zoznam členov sa nedá prezerať ani prehľadávať podľa časti mena. Rozhovor začnete zadaním **presného mena účtu**, napríklad `jana` alebo `@jana:psst.pro`. Druhá strana dostane žiadosť o rozhovor.

## Prihlásil som sa na novom zariadení a nevidím staré správy. Čo s tým?

Nové zariadenie potvrďte iným prihláseným zariadením alebo kľúčom na obnovenie. Potom sa staršie šifrované správy dešifrujú. Viac nájdete v časti [Overenie zariadení a záloha kľúča](/docs/sk/verification).

## Stratil som kľúč na obnovenie. Dá sa obnoviť?

Nie. Kľúč máte len vy, prevádzkovateľ ho nepozná. Ak máte iné prihlásené zariadenie, v nastaveniach šifrovania si vytvorte nový kľúč. Ak nemáte žiadne, môžete identitu obnoviť, ale staršie šifrované správy už neprečítate.

## Je psst anonymný?

Nie. Obsah šifrovaných rozhovorov server neprečíta, ale vidí metadáta: kto ste, v ktorých izbách ste, s kým a kedy komunikujete a z akej IP adresy. Viac nájdete v časti [Súkromie](/docs/sk/privacy).

## Čo vidí server?

Metadáta (účty, členstvá, časy, IP adresy, názvy izieb a komunít) a obsah nešifrovaných verejných kanálov. Obsah šifrovaných správ, príloh, hovorov a vysielačky nevidí. Podrobne: [Súkromie](/docs/sk/privacy) a [Zásady ochrany súkromia](/privacy).

## Prečo verejný kanál nie je šifrovaný?

Verejné kanály v adresári servera sú predvolene nešifrované, aby noví členovia videli históriu a fungovalo vyhľadávanie na serveri. Tvorca môže šifrovanie zapnúť. Kanál vytvorený v psst cez **Nový kanál** je šifrovaný. Viac nájdete v časti [Kanály a komentáre](/docs/sk/channels).

## Čo je vysielačka?

Hlasový kanál: podržíte tlačidlo **Drž a hovor** a pripojení vás hneď počujú. Hovoriť môže vždy len jeden. Nájdete ju na karte **Vysielačka**. Viac nájdete v časti [Vysielačka](/docs/sk/walkie-talkie).

## Funguje vysielačka na webe aj so zatvoreným oknom?

Nie. Na webe a v desktopovej aplikácii funguje vysielačka len pri otvorenom okne alebo karte. Na Androide beží aj na pozadí a pri zamknutej obrazovke, kým ste pripojení.

## Čo uvidím na zamknutom iPhone pri vysielačke?

psst používa systémovú funkciu Apple PushToTalk: na zamknutej obrazovke je vysielačka, ku ktorej ste pripojení, kto práve hovorí, a systémové tlačidlo na hovorenie. Či zvuk ide aj na pozadí, zatiaľ nie je overené na zariadení; ak ho iOS zastaví, vysielačka funguje len pri otvorenej aplikácii.

## Neprichádzajú mi upozornenia. Čo mám skontrolovať?

Otvorte **Nastavenia → Upozornenia a hovory**. Obrazovka ukáže, čo chýba (napríklad vyskakovacie okno, zamknutá obrazovka alebo batéria bez obmedzení na Androide), a tlačidlom **Zapnúť všetko potrebné** to zapnete. Potom pošlite testovacie upozornenie. Viac nájdete v časti [Notifikácie](/docs/sk/notifications).

## Prečo je aplikácia len po slovensky a po anglicky?

psst má texty len v týchto dvoch jazykoch. Pri inom jazyku systému sa zobrazí angličtina, aby sa nemiešali preklady.

## Ako nahlásim správu alebo zablokujem človeka?

Správu nahlásite podržaním prsta na správe → **Nahlásiť**. Izbu nahlásite v jej detaile → **Nahlásiť miestnosť**. Používateľa zablokujete v jeho profile → **Zablokovať**. Nahlásenia vybavujeme spravidla do 24 hodín.

## Ako zmažem účet?

V aplikácii cez správu účtu, na webe na stránke účtu, alebo e-mailom bez prihlásenia. Postup a čo sa zmaže: [psst.pro/delete-account](/delete-account).

## Kde stiahnem aplikáciu?

iPhone v App Store, Android v Google Play alebo ako APK, Windows a macOS na [app.psst.pro/download](https://app.psst.pro/download/), web na [app.psst.pro](https://app.psst.pro/). Viac nájdete v časti [Inštalácia a aktualizácia](/docs/sk/install).

## Funguje psst aj bez internetu?

Bežné správy potrebujú internet. So zariadením psstCore (protokol MeshCore) môžete posielať krátke správy cez LoRa aj bez siete (iPhone a Android). Viac nájdete v časti [LoRa](/docs/sk/lora).

## Bude psst mať API a boty?

Pripravujeme to pre verziu 27.02: vlastní boti s API kľúčom, ktorých pridáte do vybraných izieb a vysielačiek. Zatiaľ to nie je dostupné; podrobnosti zverejníme s vydaním.

## Ako vás kontaktujem?

E-mailom na [psst@psst.pro](mailto:psst@psst.pro). Odpovedáme spravidla do 2 pracovných dní. Pozrite aj [Pomoc a kontakt](/support).
