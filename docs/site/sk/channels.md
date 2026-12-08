---
title: Kanály a komentáre
summary: Kanály, do ktorých píšu správcovia a ostatní čítajú a komentujú – vytvorenie, odberatelia, komentáre, preposlanie so zdrojom.
screens: channel
---
V kanáli prispievate vy a správcovia, ktorých vyberiete. Ostatní (odberatelia) čítajú, reagujú a komentujú. Kanál vytvorený v psst je šifrovaný end-to-end ako každý rozhovor.

## Čo to robí

- **Príspevky** píšu len správcovia kanála (úroveň 50 a viac).
- **Komentáre:** pod každým príspevkom je **Komentovať** alebo počet komentárov (1 komentár, 2 – 4 komentáre, 5 a viac komentárov). Komentáre sú vo vlákne a počet sa aktualizuje naživo.
- **Počet odberateľov**, **Stlmiť** (žiadne upozornenia z kanála) a **Odkaz na kanál** v detaile kanála.
- **Preposlanie príspevku so zdrojom:** príjemca vidí „Preposlané z …“ a pod textom pätičku s odkazom na pôvodný príspevok.
- [Uvítacia správa](/docs/sk/welcome) pre nových odberateľov a [vysielačka](/docs/sk/walkie-talkie), ak ju správca zapne.

## Kde to nájdete

{{screens}}

**iPhone:** karta **Kanály** v spodnej lište (komunity a kanály mimo komunít; kanály komunity sú v nej). Nový kanál: tlačidlo **+** v zozname rozhovorov → **Nový kanál**, alebo v komunite → **Nový kanál**. Zadáte názov, nepovinný popis a nepovinnú **Adresu kanála** a vyberiete, **Kto sa môže pripojiť**:

- **Ktokoľvek s odkazom** – kanál nie je nikde zverejnený v zozname; ľudia sa pripájajú cez jeho odkaz psst.pro;
- **Iba pozvaní** – ľudia sa pripoja, len keď ich pozvete;
- **Členovia komunity** – v komunite: pridať sa môžu len jej členovia, jedným ťuknutím.

## Zapnutie a vypnutie

Kanál je samostatný typ rozhovoru; vypnúť sa nedá, len opustiť alebo (správca) odstrániť členov. Stlmenie si zapína každý odberateľ sám. Uvítaciu správu, vysielačku a zákaz preposielania zapína správca v nastaveniach kanála, predvolene sú vypnuté.

## Kto to môže používať

- **Správca kanála:** píše príspevky, mení nastavenia, vidí a zdieľa odkaz.
- **Odberateľ:** číta, reaguje, komentuje, stlmí kanál, preposiela (ak nie je zapnutý zákaz preposielania).

## Platformy

| Platforma | Stav |
|---|---|
| iPhone | Vytvorenie, príspevky, komentáre, odberatelia, stlmenie, odkaz, preposlanie so zdrojom. |
| Android | Rovnako ako iPhone. |
| Web | Rovnako; pri otvorení kanála sa web pripojí aj do jeho diskusie na komentáre. |
| Desktop (Windows, macOS) | Ako web. |

## Obmedzenia

- psst vytvorí pre kanál dve šifrované miestnosti: kanál a jeho diskusnú skupinu na komentáre („<názov> – diskusia“). Staršie verzie psst a iné Matrix aplikácie ich zobrazia ako dva bežné chaty.
- Noví odberatelia nedostanú kľúče k príspevkom spred svojho vstupu, preto staršie šifrované príspevky nemusia vidieť.
- Zákaz preposielania platí len v aplikáciách psst.

## Súkromie: čo je šifrované a čo vidí server

- **Šifrované end-to-end:** príspevky, komentáre, uvítacia správa a zdroj preposlaného príspevku (je v šifrovanom obsahu).
- **Server vidí:** názov, popis, adresu a ikonu kanála, zoznam odberateľov a správcov, kto a kedy píše, pravidlá vstupu a väzbu kanála na jeho diskusiu a komunitu.
- **Verejné kanály zverejnené v adresári miestností servera nie sú šifrované end-to-end** – server vidí ich obsah, noví členovia vidia celú históriu a dá sa v nich hľadať na serveri. Kanál vytvorený cez **Nový kanál** je šifrovaný; či je miestnosť šifrovaná, vidíte v jej detaile.
