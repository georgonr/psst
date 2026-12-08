---
title: Komunity
summary: Komunita spája skupiny a kanály pod jednu strechu – kanál Oznámenia, pozvánka jedným odkazom, vstup na schválenie a správcovia.
screens: community
---
Komunita spája vaše skupiny a kanály. Začína kanálom **Oznámenia**, do ktorého píšu jej správcovia, a môže mať ľubovoľne veľa skupín a kanálov. Ľudí pozvete jedným odkazom psst.pro.

## Čo to robí

- **Oznámenia:** šifrovaný kanál s komentármi, ktorý vznikne s komunitou; píšu doň len správcovia.
- **Skupiny a kanály komunity:** nové alebo existujúce. Nová skupina je buď pre členov komunity (vstup jedným ťuknutím), alebo súkromná – na schválenie. Existujúcu skupinu iba pre pozvaných môžete pri pridaní **Sprístupniť členom komunity**.
- **Pozvánka:** odkaz `https://psst.pro/c/…`. Kto ho otvorí bez aplikácie, uvidí názov, popis a počet členov a odkazy na stiahnutie.
- **Prehľad komunity:** Oznámenia, vaše skupiny a kanály a **Ďalšie skupiny a kanály v tejto komunite** s tlačidlom **Pridať sa** alebo **Požiadať o vstup**.
- **Správa:** **Urobiť správcom**, **Odobrať správcu**, **Odstrániť z komunity** (vyhodí človeka zo všetkých jej skupín a kanálov).
- [Vysielačka pre komunitu](/docs/sk/walkie-talkie): nová izba pre celú komunitu alebo zapnutie v existujúcej skupine či kanáli.

## Kde to nájdete

{{screens}}

**iPhone:** karta **Kanály** v spodnej lište, časť **Komunity**. **Android:** v zozname rozhovorov filter alebo karta **Komunity** (so súčtom neprečítaných). Ťuknutím otvoríte komunitu. Novú komunitu vytvoríte tlačidlom **+** → **Nová komunita**. Na webe a v počítači sú komunity v ľavom paneli; vo vnútri komunity ľavý zoznam ukazuje jej skupiny a kanály a cez **Domov** sa vrátite späť.

## Zapnutie a vypnutie

Pri vytvorení zvolíte, **Kto sa môže pridať**:

- **Ktokoľvek s odkazom** – pridať sa môže každý, kto má odkaz; komunita nie je nikde zverejnená;
- **Vstup na schválenie** – ľudia s odkazom požiadajú o vstup a správca ich schváli.

Z komunity odídete jej opustením; správca môže člena odstrániť.

## Kto to môže používať

- **Správca komunity** (úroveň 100 v komunite): píše do Oznámení, pridáva skupiny a kanály, schvaľuje žiadosti, mení správcov. Nový správca sa stane správcom aj v skupinách a kanáloch komunity, kde na to máte oprávnenie.
- **Člen:** číta Oznámenia, pripája sa do skupín a kanálov komunity.

## Platformy

| Platforma | Stav |
|---|---|
| iPhone | Vytvorenie, pozvánka, správa, filter Komunity. |
| Android | Vytvorenie, pozvánka, správa, filter Komunity. |
| Web | Vytvorenie, pozvánka, správa; komunity v ľavom paneli. |
| Desktop (Windows, macOS) | Ako web. |

## Obmedzenia

- Hlavný zoznam **Všetky** nie je v 27.01 zoskupený pod nadpisy komunít; na to slúži filter **Komunity**.
- Inému správcovi s úrovňou 100 Matrix úroveň znížiť nedovolí; aplikácia to oznámi.
- Ak niekde chýba oprávnenie, odstránenie z komunity alebo pridanie správcu sa v danej miestnosti nepodarí a aplikácia vypíše, kde.
- Staršie verzie psst a iné Matrix aplikácie zobrazia komunitu ako priestor (space) a jej miestnosti ako bežné skupiny a kanály.

## Súkromie: čo je šifrované a čo vidí server

- **Šifrované end-to-end:** správy v Oznámeniach, skupinách a kanáloch, komentáre a uvítacie správy.
- **Server vidí** (ako pri každom Matrix space): že komunita existuje, jej názov, popis a ikonu, ktoré skupiny a kanály do nej patria, ich pravidlá vstupu, kto je členom, kto žiada o vstup a kto bol odstránený.
- Stránka odkazu psst.pro/c/ ukazuje verejný súhrn (názov, popis, počet členov) len pri komunitách s prístupom cez odkaz alebo na schválenie.
