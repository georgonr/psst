---
title: Overenie zariadení a záloha kľúča
summary: Prečo a ako potvrdiť nové zariadenie, ako funguje kľúč na obnovenie a záloha kľúčov šifrovania.
screens: settings
---
Šifrované správy sa dajú prečítať len na zariadeniach, ktoré majú kľúče. Nové zariadenie preto musíte potvrdiť – iným svojím prihláseným zariadením alebo kľúčom na obnovenie. Kým to neurobíte, psst nové prihlásenie nepustí ďalej.

## Čo to robí

- **Overenie zariadenia:** nové zariadenie a niektoré vaše už prihlásené zariadenie si ukážu rovnakú sadu emoji. Ak sa zhodujú, potvrdíte ich na oboch a nové zariadenie dostane prístup ku kľúčom. Namiesto emoji sa dá naskenovať QR kód (pozrite tabuľku platforiem).
- **Kľúč na obnovenie:** dlhý kľúč, ktorým nové zariadenie potvrdíte aj bez iného zariadenia a ktorým sa odomkne záloha kľúčov.
- **Záloha kľúčov:** kľúče vašich šifrovaných rozhovorov sa ukladajú na server zašifrované kľúčom na obnovenie. Vďaka tomu na novom zariadení vidíte aj staršiu históriu.
- **Overenie iného človeka:** v jeho profile môžete overiť, že komunikujete so správnou osobou (rovnako porovnaním emoji).

## Kde to nájdete

{{screens}}

- Pri prvom prihlásení na novom zariadení: **Použiť iné zariadenie** alebo **Použiť kľúč na obnovenie** (Use another device / Use recovery key).
- Kľúč na obnovenie a záloha: Nastavenia → **Šifrovanie** (Encryption).

## Zapnutie a vypnutie

Overenie nového zariadenia je povinné a vypnúť sa nedá. Kľúč na obnovenie si vytvoríte v nastaveniach šifrovania; tým sa zapne aj záloha kľúčov. Kľúč tam môžete aj zmeniť.

> Nevyberajte **Resetovať identitu** (Reset identity), ak kľúč na obnovenie len nemáte poruke. Po resete sa staršie šifrované správy na novom zariadení už neprečítajú.

## Kto to môže používať

Každý používateľ pre svoje vlastné zariadenia.

## Platformy

| Platforma | Stav |
|---|---|
| iPhone | Overenie porovnaním emoji, kľúč na obnovenie, záloha kľúčov. |
| Android | Overenie emoji aj naskenovaním QR kódu, kľúč na obnovenie, záloha kľúčov. |
| Web | Overenie emoji; vie zobraziť QR kód, ktorý naskenuje telefón s Androidom. Kľúč na obnovenie, záloha kľúčov. |
| Desktop (Windows, macOS) | Ako web. |

## Obmedzenia

- Bez iného prihláseného zariadenia a bez kľúča na obnovenie sa staršie šifrované správy prečítať nedajú – ani s pomocou prevádzkovateľa.
- Kľúč na obnovenie psst nikde neuchováva v čitateľnej podobe. Ak ho stratíte, nový vytvoríte len z prihláseného overeného zariadenia.
- Ak sa vaše nové zariadenie nedá overiť, psst ho ukáže ako neoverené; ostatní v šifrovaných rozhovoroch to vidia.

## Súkromie: čo je šifrované a čo vidí server

- Server vidí zoznam vašich zariadení a ich verejné kľúče (to je potrebné, aby vám ostatní mohli šifrovať).
- Záloha kľúčov je na serveri zašifrovaná vaším kľúčom na obnovenie, ktorý má len vy. Server ju prečítať nevie.
- Žiadosť o overenie môže zobudiť vaše ďalšie zariadenia upozornením; upozornenie neobsahuje nič z vašich správ.
