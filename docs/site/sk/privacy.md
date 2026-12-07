---
title: Súkromie
summary: Čo psst šifruje medzi zariadeniami, čo vidí server, komu idú aké údaje a čo psst nerobí.
screens:
---
psst šifruje obsah rozhovorov medzi zariadeniami a beží na vlastnom serveri v EÚ. Server však vidí metadáta – psst nie je anonymná služba. Táto stránka to zhŕňa; záväzné znenie sú [Zásady ochrany súkromia](/privacy).

## Čo to robí

- **Šifrovanie end-to-end** (kľúče majú len zariadenia účastníkov): správy, odpovede, úpravy, súbory, obrázky, videá, hlasové a okrúhle videosprávy v priamych rozhovoroch a súkromných skupinách, kanáloch vytvorených v psst a v skupinách a kanáloch komunít, uvítacie správy, hovory a zvuk vysielačky.
- **Šifrovanie pri prenose** (TLS) pre všetku komunikáciu so serverom.
- **Záloha kľúčov** (ak ju zapnete): server uloží vaše kľúče zašifrované kľúčom na obnovenie, ktorý máte len vy.

## Kde to nájdete

- Či je rozhovor šifrovaný, uvidíte v jeho detaile (ikona zámku, stav šifrovania).
- **Nastavenia → Šifrovanie:** záloha kľúčov a kľúč na obnovenie.
- Nastavenia súkromia rozhovoru (miznúce správy, ochrana obrazovky, zákaz preposielania) sú v detaile rozhovoru.
- Zásady: [psst.pro/privacy](/privacy), podmienky: [psst.pro/terms](/terms).

## Zapnutie a vypnutie

- Nové súkromné rozhovory a skupiny sú šifrované automaticky, netreba nič zapínať. Šifrovanie sa v izbe nedá vypnúť.
- **Miznúce správy** (5 minút, 1 hodina, 1 deň, 1 týždeň): server správy po uplynutí času zmaže.
- **Ochrana obrazovky:** Android zabráni snímke obrazovky, iPhone skryje obsah pri nahrávaní a v prepínači aplikácií, desktop zabráni snímke okna; ak sa snímka predsa podarí, ostatní dostanú upozornenie s menom. Web len zobrazí upozornenie.
- **Zákaz preposielania a ukladania:** aplikácie psst skryjú preposlanie, kopírovanie a ukladanie. Iné Matrix aplikácie ho ignorujú a snímke obrazovky nezabráni.

## Kto to môže používať

Šifrovanie platí pre všetkých. Miznúce správy, ochranu obrazovky a zákaz preposielania nastavujú v skupinách správcovia, v priamom rozhovore obaja.

## Platformy

| Platforma | Stav |
|---|---|
| iPhone | Šifrovanie, záloha kľúčov, ochrana obrazovky (prekrytie a upozornenie), zámok aplikácie Face ID. |
| Android | Šifrovanie, záloha kľúčov, ochrana obrazovky (zákaz snímky), voliteľný zámok aplikácie odtlačkom prsta alebo PIN. |
| Web | Šifrovanie a záloha kľúčov; ochrana obrazovky len ako upozornenie. |
| Desktop (Windows, macOS) | Šifrovanie, záloha kľúčov, ochrana obrazovky (zákaz snímky okna). |

## Obmedzenia

- **Verejné kanály v adresári servera** sú predvolene nešifrované, aby noví členovia videli históriu a fungovalo vyhľadávanie na serveri; tvorca môže šifrovanie zapnúť. Kanál vytvorený v psst cez **Nový kanál** je šifrovaný.
- **Miznúce správy** server zmaže a aplikácie psst ich prestanú zobrazovať. Zatiaľ sa však nemažú z lokálnej databázy niektorých aplikácií a prílohy v šifrovaných rozhovoroch ostávajú na serveri.
- Ochrana obrazovky nezabráni odfoteniu displeja iným zariadením.
- Kto správu dostal, má ju; zmazaním účtu nezmiznú správy u príjemcov.

## Súkromie: čo je šifrované a čo vidí server

**Server vidí:**

- váš účet, meno účtu, zobrazované meno a profilový obrázok;
- v ktorých izbách ste, s kým a kedy komunikujete, z akej IP adresy a aké zariadenie používate (IP a typ zariadenia najviac 28 dní);
- názvy, popisy a obrázky izieb, skupín, kanálov a komunít, ich členov, pozvánky a práva;
- veľkosť a čas šifrovaných správ, potvrdenia o prečítaní, písanie a reakcie;
- pri hovoroch a vysielačke, kto je pripojený a kedy (server hovorov LiveKit aj kto vysiela);
- obsah nešifrovaných verejných kanálov.

**Server nevidí** obsah šifrovaných správ, príloh, hovorov ani vysielačky. Nevidí ani vlastné mená, ktoré dáte kontaktom, a obsah Uložených – oboje je vo vašej šifrovanej súkromnej izbe. Priečinky sa synchronizujú cez údaje účtu, kde server vidí ich názvy, pravidlá a identifikátory izieb, nie správy.

**Tretie strany:**

- **Google (FCM), Apple (APNs)** a push služba prehliadača doručujú upozornenia; dostanú len identifikátor udalosti a miestnosti, nikdy text ani odosielateľa.
- **hCaptcha** chráni registráciu pred robotmi a spracúva pri nej IP adresu a údaje o prehliadači.
- **Mapy** (OpenStreetMap) idú cez server psst, poskytovateľ máp vidí len IP servera.

**Čo psst nerobí:** žiadna reklama, analytika, sledovanie, hlásenia o pádoch ani predaj údajov. Kontakty z telefónu sa nenahrávajú. Zoznam členov sa nedá prezerať; ľudia vás nájdu len podľa presného mena účtu.

**Kde sú údaje:** server Hetzner v dátovom centre v Helsinkách (Fínsko, EÚ). Zálohy sú šifrované. Prevádzkovateľ: MACET, s.r.o., kontakt [psst@psst.pro](mailto:psst@psst.pro).
