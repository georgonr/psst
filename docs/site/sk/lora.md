---
title: LoRa
summary: Voliteľné krátke správy cez vlastné rádio Meshtastic LoRa, aj bez mobilnej siete a internetu.
screens:
---
S vlastným rádiom Meshtastic LoRa pripojeným cez Bluetooth psst posiela a prijíma krátke správy aj bez mobilnej siete či internetu. Funkcia je voliteľná: bez rádia psst funguje celá.

## Čo to robí

- Pripojí sa k vášmu rádiu **Meshtastic** (LoRa) cez Bluetooth.
- Posiela a prijíma krátke textové správy cez rádio, bez internetu.
- **Priame správy** medzi prepojenými kontaktmi psst šifruje end-to-end vlastným kľúčom (X25519, ChaCha20-Poly1305).
- Kontakt s rádiom prepojíte s jeho účtom psst, aby ste vedeli, s kým si cez rádio píšete.

## Kde to nájdete

- **iPhone:** tlačidlo s anténou na domovskej obrazovke.
- **Android:** tlačidlo LoRa v hornej lište domovskej obrazovky.
- **Prepojenie kontaktu:** v detaile priameho rozhovoru → **Prepojiť s LoRa**. psst pošle do šifrovaného rozhovoru kartu s vaším verejným kľúčom a číslom LoRa uzla; keď kontakt urobí to isté, ste prepojení. Kontakt sa dá prepojiť aj QR kódom na obrazovke LoRa.
- Rozhovory cez LoRa (priame správy uzlom a kanály siete Meshtastic) sú na obrazovke LoRa, nie v zozname rozhovorov psst.

## Zapnutie a vypnutie

- Na obrazovke LoRa zvoľte **Vyhľadať rádiá cez Bluetooth…** a vyberte svoje rádio. Až vtedy aplikácia požiada o povolenie Bluetooth. Pri prvom spojení zadáte PIN z displeja rádia.
- Odpojenie: na obrazovke LoRa → **Odpojiť**, prípadne **Zabudnúť toto rádio**.
- **Región rádia** (frekvenčné pásmo) nastavte v aplikácii Meshtastic; psst ho nemení.

## Kto to môže používať

Každý, kto má vlastné rádio Meshtastic. Prepojiť s LoRa sa dá len šifrovaný priamy rozhovor a až po pripojení rádia.

## Platformy

| Platforma | Stav |
|---|---|
| iPhone | Áno, len kým je aplikácia otvorená. |
| Android | Áno. Chýba lokálne upozornenie na správu LoRa na pozadí. |
| Web | Nie. |
| Desktop (Windows, macOS) | Nie. |

## Obmedzenia

- Potrebujete vlastné rádio Meshtastic; psst ho nepredáva ani nenastavuje.
- **iPhone:** rádio komunikuje len pri otvorenej aplikácii (psst nepoužíva Bluetooth na pozadí).
- **Android:** neupozorní na novú správu LoRa, kým je aplikácia na pozadí.
- Správy cez rádio sú krátke (aplikácia ukazuje počet bajtov) a doručujú sa pomaly: rádio posiela jeden paket naraz a čaká na potvrdenie.
- Na webe a v desktopovej aplikácii LoRa nie je.

## Súkromie: čo je šifrované a čo vidí server

- Správy cez LoRa nejdú cez server psst vôbec. Server nevidí ani to, že ste ich poslali.
- Priame správy medzi prepojenými kontaktmi sú šifrované end-to-end. Ostatné rádiá v sieti Meshtastic vidia, že rádio vysiela, ale obsah priamych správ nie.
- Správy do kanála siete Meshtastic dostanú všetky rádiá s rovnakým kanálom v dosahu; psst šifrovanie sa v kanáli nepoužíva, platí len šifrovanie Meshtastic (pri verejnom kľúči kanála ich prečíta ktokoľvek). Správa uzlu, ktorý nie je prepojený s psst, ide len so šifrovaním Meshtastic. Aplikácia pri každej správe ukazuje, aké šifrovanie sa použije.
- Súkromný kľúč pre rádio vznikne v telefóne a z telefónu neodchádza (Android ho ukladá zašifrovaný kľúčom zo systémového úložiska kľúčov).
- Karta prepojenia je šifrovaná správa v priamom rozhovore, ako každá iná.

Viac: [Súkromie](/docs/sk/privacy).
