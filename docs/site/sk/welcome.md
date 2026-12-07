---
title: Uvítacia správa
summary: Správca nastaví privítanie, ktoré noví členovia skupiny, kanála alebo komunity uvidia po vstupe ako kartu.
screens: channel
---
Uvítacia správa je krátky text pre nových členov – napríklad pravidlá skupiny alebo odkazy na začiatok. Nový člen ju po vstupe uvidí ako kartu **Vitajte** nad správami.

## Čo to robí

- Nový člen uvidí kartu s textom privítania. Karta nie je neprečítaná správa a nespustí upozornenie. Zavrie ju tlačidlom **Zavrieť** a aplikácia si to zapamätá v tomto zariadení.
- Ostatní členovia kartu nevidia. Kartu dostane len ten, kto vstúpil až po nastavení správy; kto bol v miestnosti už predtým, ju nedostane.
- V komunite sa uvítacia správa ukladá do jej kanála Oznámenia a vidia ju noví členovia komunity.

## Kde to nájdete

{{screens}}

- **Skupina alebo kanál:** detail (ťuknite na názov v hlavičke) → nastavenia → **Uvítacia správa**.
- **Komunita:** prehľad komunity → **Uvítacia správa**.

V editore napíšete text (najviac 1 000 znakov) a zvolíte **Uložiť**.

## Zapnutie a vypnutie

Predvolene je vypnutá. Uložením textu sa zapne („Zapnutá — noví členovia ju uvidia po vstupe.“), tlačidlom **Vypnúť** sa vypne.

## Kto to môže používať

- **Nastaviť a vypnúť:** správcovia skupiny, kanála alebo komunity (úroveň 50 a viac).
- **Vidieť:** noví členovia. V priamych rozhovoroch uvítacia správa nie je.

## Platformy

| Platforma | Stav |
|---|---|
| iPhone | Nastavenie aj zobrazenie karty. Ako zariadenie správcu odošle správu novému členovi, len keď je miestnosť otvorená. |
| Android | Nastavenie aj zobrazenie karty. |
| Web | Nastavenie aj zobrazenie karty. |
| Desktop (Windows, macOS) | Ako web. |

## Obmedzenia

- Šifrované kľúče spred svojho vstupu nový člen nedostane, preto mu zariadenia správcov správu pošlú znova po jeho vstupe (s náhodným čakaním 5 – 60 s). **Karta sa objaví, až keď bolo po vstupe online zariadenie niektorého správcu s psst 27.01 alebo novšou.** Na iPhone musí mať správca miestnosť otvorenú.
- Staršie verzie psst a iné Matrix aplikácie kartu nezobrazia.
- Žiadny bot ani serverový proces správu neposiela – posielajú ju zariadenia správcov.

## Súkromie: čo je šifrované a čo vidí server

- **Šifrované end-to-end:** text uvítacej správy, ako každá správa.
- **Server vidí:** že miestnosť má uvítaciu správu zapnutú a ID tejto udalosti (príznak v stave miestnosti), kedy a kto ju poslal (aj opakovane po vstupe nového člena), nie však jej obsah.
