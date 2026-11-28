# psst lab — funkcie v štýle Telegramu (dávka L2)

psst lab (eu.macet.psst.lab) je samostatná testovacia appka vedľa psst. Táto verzia stojí na psst 26.11.2 (vrátane
LoRa a odkazov psst.pro) a pridáva desať funkcií. Ostrá psst sa nemenila. Rozhodnutia: `DECISIONS.md` L2-01 až L2-16.

**Inštalácia:** TestFlight → psst lab → build uvedený nižšie. Prihlásenie rovnakým účtom ako v psst (psst lab nemá
push upozornenia — správy prídu po otvorení appky). Na väčšinu testov treba **dva účty / dva telefóny**, aspoň jeden
s psst lab.

**Všeobecne:** nové správy sú štandardné Matrix udalosti s čitateľným textom, takže ostrá psst, Android aj web ich
zobrazia aspoň ako text. Všetko nové je šifrované end-to-end tak ako bežné správy.

## 1. Kanály

1. Domov → ikona megafónu → „Nový kanál": názov, popis, „Ktokoľvek s odkazom", adresa (napr. `novinky-test`) →
   Vytvoriť. Otvorí sa kanál s pásom „Kanál · Členovia: 1 · môžete prispievať" a tlačidlom „Diskusia".
2. Detaily kanála → sekcia Kanál: počet členov, odkaz `https://psst.pro/r/%23novinky-test:psst.pro` (Kopírovať /
   Zdieľať), „Stlmiť kanál".
3. Druhý telefón (iný účet) otvorí odkaz a pripojí sa: vidí „prispievajú iba správcovia" a nemôže písať.
4. Správca napíše príspevok → pod ním „Komentovať". Člen ťukne → Komentáre → reakcia 👍 a komentár. U oboch sa pod
   príspevkom objaví „Komentáre: 1" s posledným komentárom a reakciami.
5. V zozname rozhovorov: kanál s ikonou megafónu, diskusia s ikonou bublín; v diskusii pás „Otvoriť kanál".
6. Obe miestnosti majú štít šifrovania.

**Inde (ostrá psst / Android / web):** kanál je šifrovaná miestnosť, do ktorej členovia nemôžu písať ani reagovať;
diskusia je bežná šifrovaná skupina „<kanál> – diskusia" so správami „💬 Komentáre k príspevku…" a vláknami.

**Obmedzenie:** kto vstúpi neskôr, nemusí vedieť dešifrovať staršie príspevky (bežné pri E2EE bez zdieľania kľúčov).
Ikona kanála v zozname sa ukáže až po prvom otvorení na danom zariadení.

## 2. Témy ako karty

1. V skupine (ako správca) Detaily → Témy → „Zobraziť témy ako karty".
2. Nad správami sú karty „Všetko" a „+". „+" → názov „Výlet" → otvorí sa vlákno témy, napíšte odpoveď.
3. Späť: karta „Výlet · Odpovede: 1". Dlhé podržanie karty → Premenovať / Uzavrieť. Uzavreté sú pod „Uzavreté (n)".

**Inde:** správy „📌 Výlet" ako začiatky vlákien, po uzavretí „🔒 Výlet"; uzavretie tam nie je vynútené.

## 3. Okrúhle videosprávy a skrátenie hlasovej správy

1. Rozhovor → „+" → „Okrúhla videospráva" → povoliť kameru a mikrofón → podržať červené tlačidlo (kruh ukazuje čas,
   po 60 s sa zastaví samo) → pustiť → ukážka → „Odoslať" (alebo „Nahrať znova").
2. V časovej osi je video v kruhu; ťuknutie prehrá so zvukom, ďalšie pozastaví. Overte aj na druhom telefóne.
3. Hlasová správa: nahrajte ju → nožnice → posuňte úchyty, „Prehrať výber", „Orezať" → kratšia dĺžka → odoslať →
   na druhom zariadení skontrolujte dĺžku.

**Inde:** štvorcové video „psst-round-video-….mp4"; hlasová správa je bežná hlasová správa.

## 4. Zoznamy úloh

1. „+" → „Zoznam úloh" → názov, položky, prepínač „Ostatní môžu pridávať položky" → Vytvoriť.
2. Na druhom telefóne odškrtnite položku → pod ňou „✓ meno, čas", počítadlo hotových stúpne; opätovné ťuknutie ju zruší.
3. „Pridať položku" z druhého účtu: pri vypnutom nastavení sa nepridá, pri zapnutom pribudne „pridal(a) meno".

**Inde:** text „📋 Názov / ☐ položka…" a reakcie „✅ položka", „➕ položka".

## 5. Naplánované a opakované správy

1. **Šifrovaný rozhovor:** „+" → „Naplánovať správu" — odznak „Čaká v tomto telefóne". Text, čas o 2 min, Opakovať:
   Nikdy → Naplánovať. Nechajte psst lab otvorenú: správa odíde do 20 s po termíne, na druhom telefóne je šifrovaná.
2. Naplánujte ďalšiu, prepnite inú appku a zamknite telefón. Ak iOS appku nespustí, asi 2 min po termíne príde
   upozornenie „Čaká naplánovaná správa"; po otvorení psst lab správa odíde.
3. Detaily rozhovoru → „Naplánované správy (n)": úprava, potiahnutie → „Odoslať hneď" / „Zrušiť".
4. „Každý deň" → po odoslaní sa termín posunie na zajtra.
5. **Nešifrovaný rozhovor** (napr. verejná miestnosť bez šifrovania): odznak „Čaká na serveri psst". Naplánujte o 2 min
   a vypnite telefón — server správu pošle sám. „Každý týždeň": v zozname je budúci termín; zrušenie zmaže všetky.

**Pravdivo:** v šifrovaných rozhovoroch musí byť telefón online a psst lab spustená (alebo ju iOS spustí na pozadí —
to nie je zaručené). Server šifrovanú správu poslať nevie, lebo by musel poznať jej obsah.
**Inde:** obyčajná textová správa v čase odoslania.

## 6. Uložené

1. Na vrchu zoznamu je riadok „Uložené" → ťuknutím sa vytvorí šifrovaná miestnosť, kde ste jediný člen.
2. V inom rozhovore podržte správu → „Uložiť do Uložených" → v Uložených je citát a riadok „— Odosielateľ · Miestnosť ·
   čas". Fotka / súbor sa uloží ako ten istý obrázok s poznámkou o pôvode.
3. Na druhom zariadení s psst lab je to tá istá miestnosť.

**Inde:** bežná šifrovaná miestnosť „Uložené" s jedným členom (citáty, médiá, poznámky).

## 7. Priečinky

1. Nad čipmi filtrov ikona priečinka → „Priečinky" → „Vytvoriť priečinok": Práca 💼, zapnúť Skupiny, pridať jeden
   rozhovor, vylúčiť jednu skupinu → Uložiť. Karty nad zoznamom ukazujú počet neprečítaných, ťuknutie filtruje.
2. Odporúčané: „Neprečítané". Poradie: Upraviť; zmazanie: potiahnutím.
3. Druhé zariadenie s psst lab (rovnaký účet): priečinky sa objavia do ~30 s alebo po návrate do appky.

**Inde:** nič — priečinky sú len v psst lab (account data ostatní ignorujú).

## 8. Zákaz preposielania a ukladania

1. Skupina (správca) → Detaily → „Zákaz preposielania a ukladania" → zapnúť; v časovej osi oznam.
2. Člen bez práv správcu vidí nastavenie len na čítanie.
3. Podržanie správy: chýba Preposlať, Kopírovať, Preložiť, Uložiť do Uložených; dole vysvetlenie. Fotka: bez
   Stiahnuť / Preposlať / zdieľania. Kód bez „Kopírovať".
4. Vypnutie všetko vráti. Skontrolujte text, že zákaz platí len v psst appkách a nezabráni snímke obrazovky.

**Inde:** ostrá psst / Android / web zákaz ignorujú (preposielanie tam funguje) — preto je to v texte uvedené.

## 9. GIFy

1. „+" → „GIF" → hľadajte „cat", „fireworks". Mriežka sa animuje, dole „Wikimedia Commons".
2. Ťuknite na GIF (licencia, autor) → Odoslať → bežný náhľad média → odoslať. Na druhom telefóne sa GIF prehrá.

**Súkromie:** vyhľadávanie aj GIFy idú cez server psst; Wikimedia nevidí vašu IP ani hľadané slová spojené s vami.
GIFy z Wikimedia Commons sú voľne licencované — výber je iný ako v Giphy/Tenor.
**Inde:** šifrovaný obrázok GIF.

## 10. Vyhľadávanie

1. Otvorte niekoľko rozhovorov (aby sa správy stiahli a dešifrovali).
2. Hľadať → slovo → Správy → „Hľadať s filtrami (v tomto telefóne)". Skúste „cakam" proti „Čakám".
3. Filtre Rozhovor, Odosielateľ, Fotky / Súbory / Odkazy. Ťuknutie na výsledok otvorí správu v rozhovore.
4. Upravená správa sa nájde podľa nového textu, zmazaná zmizne.
5. Detaily rozhovoru → „Hľadať v tomto rozhovore". Koliesko: „Indexovať staršie správy", „Vymazať index".

**Pravdivo:** hľadať sa dá len v správach, ktoré tento telefón stiahol a dešifroval; index je len v telefóne.
**Inde:** nič.

## 11. Vymazať históriu bez odchodu z rozhovoru

Príprava: iPhone A (psst lab, účet A), druhé zariadenie s účtom A (druhý iPhone s psst lab alebo web) a iPhone B
(účet B). Šifrovaný priamy rozhovor A↔B s aspoň 20 správami z oboch strán vrátane obrázka.

1. **Len u mňa:** na A podržte rozhovor v zozname → „Vymazať históriu" (alebo potiahnite rozhovor doľava, alebo
   Detail → „Vymazať históriu") → „Len u mňa" → potvrdiť. Rozhovor je prázdny, v zozname „História vymazaná",
   pri posúvaní nahor sa staré správy nenačítajú.
2. **Rozhovor ostal:** v Detaile tí istí členovia, overenie a zámok šifrovania. A pošle správu → B ju dostane do toho
   istého rozhovoru bez pozvánky; B odpovie → A ju vidí bez „Nedá sa dešifrovať".
3. B stále vidí celú históriu.
4. **Reštart:** zavrite psst lab (vytiahnuť z prepínača) a otvorte znova, aj v režime lietadlo — staré správy sa nevrátia.
5. **Iné zariadenie s psst lab** (účet A): po otvorení rozhovoru alebo po štarte appky sú staré správy skryté.
6. Vyhľadávanie (bod 10) slovo zo starej správy nenájde, z novej áno.
7. **Aj u druhého:** pošlite pár nových správ → „Vymazať históriu" → „Aj u druhého". V bežnom DM má dialóg povedať,
   že sa zmažú aj správy od B. Priebeh „Mažem X z Y" (pri veľa správach aj „Server žiada spomaliť — čakám N s");
   okno môžete zavrieť, mazanie pokračuje a po reštarte appky sa dokončí. Na B sa správy zmenia na „Správa bola
   odstránená".
8. **Bez oprávnenia:** ak má A v rozhovore nižšiu úroveň, než treba na mazanie cudzích správ, dialóg to povie
   (napr. „vaša úroveň je 0, potrebná 50") a zmažú sa len správy A.
9. **Opustiť:** Detail → Opustiť → potvrdenie obsahuje vetu, že po odchode sa dá vrátiť len s novou pozvánkou.

**Pravdivo:** pri „Len u mňa" ostávajú správy v šifrovanej vyrovnávacej pamäti Rust SDK v telefóne (dá sa vymazať
len celá cache účtu); v ostrej psst, Androide a na webe účet A históriu ďalej vidí. Pri „Aj u druhého" ostanú všade
riadky „Správa bola odstránená" a server drží pôvodný (šifrovaný) obsah ešte 7 dní (nastavenie Synapse).

## 12. Vlastné mená kontaktov

1. Priamy rozhovor → ťuknite na meno → profil → sekcia „Vlastné meno" (pôvodné meno a @meno:psst.pro).
2. „Upraviť meno" → „Janko" → Uložiť. Skontrolujte: zoznam rozhovorov „Janko", hlavička rozhovoru (po opätovnom
   otvorení), meno pri jeho správach a v odpovediach, zoznam členov skupín, obrazovka hovoru / CallKit, vyhľadanie
   „jank" v zozname rozhovorov.
3. V skupine napíšte „@jank": návrh ho nájde, ale vložená zmienka má jeho pôvodné meno (to vidia ostatní).
4. Druhé zariadenie s psst lab (rovnaký účet, overené): do 1 minúty alebo po návrate do appky vidí „Janko".
5. Súbežná úprava: na A premenujte jedného kontakt, na B v režime lietadlo iný, potom B pripojte — obe zariadenia
   majú obe mená.
6. „Obnoviť pôvodné meno" na B → aj na A sa vráti pôvodné meno.
7. Súkromná miestnosť s menami sa v zozname psst lab nezobrazuje.

**Inde:** ostrá psst / Android / web ukážu miestnosť „psst lab: súkromné nastavenia" so šifrovanými oznámeniami bez
mien (neopúšťať ju). Ostatní ľudia nevidia nič. Vo web view Element Call sa ukazuje pôvodné meno.

## Ako bolo overené

- Testy balíkov (`swift test`): PsstRooms 37, PsstOrganize 43, PsstContent 32, PsstTools 55, PsstHistory 36, PsstContacts 32, PsstLinks 32, PsstLab 38 (spolu 305).
- CI: kompilácia appky a balíkov pre iOS, snímky všetkých nových obrazoviek v simulátore (SK aj EN) z galérie
  s ukážkovými dátami (bez účtu).
- Server s dočasnými účtami: naplánovaná správa (MSC4140) doručená, zrušenie, limit; GIF proxy (bez tokenu 401,
  výsledky a súbory len cez psst.pro, bez cookies poskytovateľa).
- **Neoverené na skutočnom iPhone:** kamera (okrúhle video), skutočné odoslanie a zobrazenie nových správ medzi
  telefónmi, plánovanie na pozadí, App Links/push (psst lab ich nemá). To je úloha pre test podľa tohto návodu.
