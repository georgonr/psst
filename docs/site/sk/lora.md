---
title: LoRa (psstCore)
summary: Krátke správy cez vlastné zariadenie psstCore (protokol MeshCore) aj bez mobilnej siete a internetu, priamo v rozhovoroch psst.
screens:
---
So zariadením **psstCore** pripojeným cez Bluetooth posiela psst krátke správy cez rádio LoRa aj vtedy, keď nemáte mobilnú sieť ani internet. psstCore je zariadenie s firmvérom psst postaveným na otvorenom protokole **MeshCore**. Funkcia je voliteľná: bez zariadenia psst funguje celá.

## Čo to robí

- Pripojí sa k vášmu zariadeniu psstCore cez Bluetooth. PIN zariadenia zadáte iba raz, potom sa psst pripája sám.
- Pri prvom pripojení nastaví slovenský preset (869,618 MHz, BW 62,5 kHz, SF 7, CR 5), ak ho zariadenie ešte nemá. Nič iné nastavovať netreba.
- **Kontakty sa prepoja automaticky:** keď máte s niekým šifrovaný priamy rozhovor v psst a obaja máte zariadenie psstCore, psst vám cez tento rozhovor vymení verejné kľúče MeshCore. Potom si môžete písať cez LoRa bez ručného párovania.
- Správy cez LoRa vidíte **v tom istom rozhovore** ako bežné správy. Pri správach je označenie **📡 LoRa** alebo **🌐 Internet** (v rozhovoroch prepojených s LoRa).
- Keď nie ste pripojení k internetu, psst ponúkne odoslanie cez LoRa. Prepínač **Len LoRa** v rozhovore posiela správy iba cez LoRa, nikdy cez internet.
- **Kanály LoRa:** súkromný kanál vytvoríte z rozhovoru alebo skupiny – psst vygeneruje náhodný 16-bajtový tajný kľúč a pošle ho členom cez šifrovaný rozhovor. Pripojiť sa môžete aj k verejnému kanálu a k #hashtag kanálom.

## Kde to nájdete

- **iPhone:** karta **LoRa** v spodnej lište.
- **Android:** tlačidlo **LoRa** v hornej lište domovskej obrazovky.
- Na obrazovke LoRa je stav zariadenia (pripojenie, batéria, signál), kontakty v dosahu, kanály a správy od zariadení, ktoré nie sú vaše kontakty v psst.
- **Súkromný kanál a Len LoRa:** v detaile rozhovoru v sekcii LoRa.

## Zapnutie a vypnutie

- Na obrazovke LoRa zvoľte **Vyhľadať zariadenie psstCore** a vyberte ho. Až vtedy aplikácia požiada o povolenie Bluetooth. Systém si raz vypýta PIN zariadenia – zadajte ho do 30 sekúnd, inak zariadenie párovanie zruší a treba ho vyhľadať a vybrať znova.
- Odpojenie: **Odpojiť**, úplné odstránenie: **Zabudnúť zariadenie**.
- Ak ste predtým používali rádio Meshtastic: psst ho už nepodporuje a pri prvom spustení novej verzie vás na to raz upozorní.

## Kto to môže používať

Každý, kto má zariadenie psstCore (alebo iné zariadenie MeshCore s firmvérom companion cez Bluetooth). Automatické prepojenie funguje medzi ľuďmi, ktorí majú spolu šifrovaný priamy rozhovor v psst.

## Platformy

| Platforma | Stav |
|---|---|
| iPhone | Áno, kým je aplikácia otvorená. |
| Android | Áno. Upozornenie na správu LoRa aj na pozadí, kým systém aplikáciu neukončí. |
| Web | Nie. |
| Desktop (Windows, macOS) | Nie. |

## Obmedzenia

- Správy cez LoRa sú krátke (aplikácia ukazuje počet bajtov) a pomalé; prílohy, hlasové správy ani hovory cez LoRa nejdú.
- Dosah závisí od terénu a od toho, či sú v okolí ďalšie uzly MeshCore (opakovače).
- Správy cez LoRa sa ukladajú len v telefóne, ktorý ich poslal alebo prijal – nie na serveri psst a nie na vašich ďalších zariadeniach.
- **iPhone:** zariadenie komunikuje len pri otvorenej aplikácii (psst nepoužíva Bluetooth na pozadí).

## Súkromie: čo je šifrované a čo vidí server

- Správy cez LoRa nejdú cez server psst vôbec. Server vidí len šifrovanú správu s kľúčom (verejný kľúč MeshCore pri kontakte, tajný kľúč pri súkromnom kanáli), ktorú psst pošle do vášho šifrovaného rozhovoru – jej obsah server neprečíta.
- **Priame správy** šifruje zariadenie podľa protokolu MeshCore: zo súkromného kľúča odosielateľa a verejného kľúča príjemcu (Ed25519, výmena kľúčov X25519) vznikne spoločný kľúč, správa sa šifruje AES-128 a overuje skráteným HMAC-SHA256 (2 bajty). Kľúč pre dvojicu sa nemení (bez doprednej utajenosti) a režim AES je ECB – je to slabšie ako šifrovanie bežných správ psst.
- **Súkromný kanál** šifruje AES-128 s 16-bajtovým tajným kľúčom kanála; prečíta ho každý, kto kľúč má.
- **Verejný kanál a #hashtag kanály nie sú súkromné:** kľúč verejného kanála je verejne známy a kľúč #hashtag kanála sa dá odvodiť z jeho názvu.
- **Čo vidia ostatné uzly v sieti (bez kľúčov):** že vysielate; typ paketu (správa, potvrdenie, oznámenie uzla); pri priamej správe 1-bajtové odtlačky kľúča odosielateľa a príjemcu; pri kanáli 1-bajtový odtlačok kanála; trasu cez opakovače (krátke odtlačky uzlov); veľkosť správy a potvrdenia doručenia.
- **Oznámenie uzla (advert)** je nešifrované a podpísané: obsahuje verejný kľúč, meno zariadenia a polohu, ak je v zariadení nastavená. psst polohu do zariadenia nenastavuje.
- Pri správe v kanáli je meno zariadenia odosielateľa súčasťou šifrovaného textu – vidia ho len tí, ktorí majú kľúč kanála.

Viac: [Súkromie](/docs/sk/privacy).
