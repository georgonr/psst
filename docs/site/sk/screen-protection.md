---
title: Ochrana obrazovky a zákaz preposielania
summary: Ochrana obrazovky sťaží snímky a nahrávanie rozhovoru; zákaz preposielania skryje preposielanie, kopírovanie, ukladanie a zdieľanie správ.
screens: chat
---
Dve nastavenia rozhovoru pre citlivé konverzácie: **Ochrana obrazovky** sťaží zachytenie obrazovky a **Zákaz preposielania a ukladania** skryje v aplikáciách psst možnosti, ako správy dostať z rozhovoru von. Ani jedno nie je dokonalá ochrana – pozrite Obmedzenia.

## Čo to robí

**Ochrana obrazovky**

- **Android:** v rozhovore zablokuje snímky a nahrávanie obrazovky; ak sa snímka napriek tomu podarí (Android 14+), ostatní dostanú upozornenie.
- **iPhone:** zablokovať snímku sa nedá. Aplikácia rozhovor skryje, keď sa obrazovka nahráva alebo zrkadlí a v prepínači aplikácií; keď niekto urobí snímku, ostatní v rozhovore dostanú správu „📸 … urobil(a) snímku obrazovky“.
- **Počítač:** psst bráni zachyteniu okna, kde to systém umožňuje.
- **Web:** zablokovať sa nedá nič; web len pravdivo upozorní, že ochrana je zapnutá.

**Zákaz preposielania a ukladania**

- Všetkým členom skryje v rozhovore **Preposlať**, **Zdieľať**, **Kopírovať**, **Uložiť** a sťahovanie médií. V ponuke správy sa zobrazí „Preposielanie, kopírovanie a ukladanie je v tomto rozhovore vypnuté.“
- Blokuje aj preposlanie príspevkov z [kanála](/docs/sk/channels).

## Kde to nájdete

{{screens}}

Detail rozhovoru (ťuknite na názov v hlavičke) → nastavenia súkromia rozhovoru → **Ochrana obrazovky** a **Zákaz preposielania a ukladania**. Zmenu oznámi riadok v rozhovore, napríklad „Ana zapína ochranu obrazovky“.

## Zapnutie a vypnutie

Obe nastavenia sú predvolene vypnuté a zapínajú sa prepínačom. Platia pre celý rozhovor, teda pre všetkých členov naraz.

## Kto to môže používať

- **Ochrana obrazovky:** v priamom rozhovore obaja, v skupine a kanáli tí, ktorí smú meniť nastavenia miestnosti (správcovia).
- **Zákaz preposielania:** len správcovia rozhovoru.

## Platformy

| Platforma | Stav |
|---|---|
| iPhone | Skrytie pri nahrávaní a zrkadlení, upozornenie na snímku; zákaz preposielania. |
| Android | Zablokovanie snímok a nahrávania; zákaz preposielania. |
| Web | Ochrana obrazovky len ako upozornenie; zákaz preposielania áno. |
| Desktop (Windows, macOS) | Ochrana okna pred zachytením, kde to systém umožňuje; zákaz preposielania. |

## Obmedzenia

- Odfotiť displej iným zariadením nezabráni nič.
- Zákaz preposielania platí len v aplikáciách psst. Iné Matrix aplikácie ho ignorujú.
- Správy, ktoré si niekto uložil alebo skopíroval pred zapnutím, ostanú tak, ako sú.
- Upozornenie na snímku obrazovky sa pošle len tam, kde ho systém aplikácii oznámi (iPhone, Android 14+).

## Súkromie: čo je šifrované a čo vidí server

- Obe nastavenia sú uložené v stave rozhovoru, ktorý server vidí (zapnuté/vypnuté a kto to zmenil).
- Upozornenie na snímku obrazovky je bežná správa rozhovoru; v šifrovanom rozhovore je šifrovaná end-to-end.
- Obsah správ zostáva šifrovaný bez ohľadu na tieto nastavenia.
