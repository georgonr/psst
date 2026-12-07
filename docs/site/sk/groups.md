---
title: Skupiny
summary: Skupinové rozhovory – vytvorenie, pozývanie, správcovia, nastavenia a čo z nich vidí server.
screens: list, chat
---
Skupina je rozhovor viacerých ľudí. Skupina vytvorená v psst je súkromná a šifrovaná end-to-end, rovnako ako priamy rozhovor.

## Čo to robí

- Všetko, čo poznáte z [rozhovorov](/docs/sk/chats): správy, súbory, hlasové správy, okrúhle videá, zoznamy úloh, miznúce a naplánované správy.
- Skupinové hlasové a video hovory, pozrite [Hovory](/docs/sk/calls).
- [Témy](/docs/sk/threads): vlákna skupiny zobrazené ako karty nad správami.
- [Uvítacia správa](/docs/sk/welcome) pre nových členov.
- [Ochrana obrazovky a zákaz preposielania](/docs/sk/screen-protection).
- [Vysielačka](/docs/sk/walkie-talkie): správca ju môže v skupine zapnúť.
- Skupina môže patriť do [komunity](/docs/sk/communities).

## Kde to nájdete

{{screens}}

Novú skupinu vytvoríte tlačidlom **+** v zozname rozhovorov (Nová miestnosť / New room). Členov pozvete podľa presného mena účtu alebo odkazom `https://psst.pro/r/…`, ktorý nájdete v detaile skupiny. Nastavenia skupiny (názov, popis, ikona, práva, kto vidí históriu, miznúce správy, témy, vysielačka) sú v detaile skupiny – ťuknite na jej názov v hlavičke.

## Zapnutie a vypnutie

Šifrovanie sa v skupine vytvorenej v psst zapne samo a vypnúť sa nedá. Témy, uvítaciu správu, vysielačku, miznúce správy, ochranu obrazovky a zákaz preposielania zapína a vypína správca v nastaveniach skupiny; všetko je predvolene vypnuté. Zo skupiny odídete v jej detaile → **Opustiť miestnosť** (Leave room).

## Kto to môže používať

- **Člen:** píše, volá, pripája sa k vysielačke, keď je zapnutá.
- **Moderátor** (úroveň 50): okrem toho môže odstraňovať členov a meniť nastavenia, ktoré vyžadujú úroveň 50 – napríklad zapnúť vysielačku.
- **Správca** (úroveň 100): všetko vrátane práv ostatných. Tvorca skupiny je správca.

Kto smie pozývať, určuje nastavenie práv skupiny.

## Platformy

| Platforma | Stav |
|---|---|
| iPhone | Vytvorenie, pozývanie, správa členov a nastavení. |
| Android | Vytvorenie, pozývanie, správa členov a nastavení. |
| Web | Vytvorenie, pozývanie, správa členov a nastavení. |
| Desktop (Windows, macOS) | Ako web. |

## Obmedzenia

- Ľudí pozvete len podľa presného mena účtu alebo odkazom; adresár členov nie je.
- Noví členovia v šifrovanej skupine neprečítajú správy spred svojho vstupu, ak to nastavenie histórie nepovoľuje alebo ak ich zariadenia nemajú kľúče.
- Inému správcovi s rovnakou úrovňou (100) práva znížiť nemožno – tak to určuje Matrix.
- Staršie aplikácie a iné Matrix aplikácie zobrazia skupinu ako bežnú miestnosť; funkcie psst (témy ako karty, vysielačka, uvítacia karta) v nich chýbajú.

## Súkromie: čo je šifrované a čo vidí server

- **Šifrované end-to-end:** obsah správ, súborov, hlasových správ a hovorov.
- **Server vidí:** názov, popis a ikonu skupiny, zoznam členov a ich práva, kto a kedy píše (nie čo), nastavenia skupiny (napríklad či je zapnutá vysielačka alebo miznúce správy).
- **Verejné miestnosti** zverejnené v adresári miestností servera nie sú šifrované end-to-end. Ich obsah server vidí a noví členovia vidia celú históriu. Či je miestnosť šifrovaná, vidíte v jej detaile.
