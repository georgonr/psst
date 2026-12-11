# PSST — rozhodnutia

Každé rozhodnutie: čo, prečo, dôsledok. Detailné rozhodnutia jednotlivých platforiem sú v
[docs/decisions/](docs/decisions/) a sú zhrnuté nižšie.

## Prostredie a stratégia

**D1 — Ťažké buildy bežia na GitHub Actions, nie lokálne.**
Lokálny stroj: Intel Mac (x86_64), macOS 15.7, **6,3 GB voľného miesta**, bez Dockeru, bez Android SDK,
Java len z `brew openjdk@17` (keg-only), Xcode 16.0. Build Element Web/Desktop (pnpm monorepo + Electron),
Element X Android (Gradle + SDK + NDK cache) aj Element X iOS (SPM, matrix-rust-sdk binárky) potrebuje
desiatky GB. Repo je verejné → runnery GitHub Actions (ubuntu/macos/windows) sú zadarmo a prostredie je
reprodukovateľné. Lokálne sa robí len to, čo sa zmestí: ikony, keystore, editácia forkov, dokumentácia.

**D2 — Forky ako samostatné GitHub forky + git submoduly v hlavnom repe.**
`georgonr/psst-web` (fork element-hq/element-web), `georgonr/psst-android` (fork element-x-android),
`georgonr/psst-ios` (fork element-x-ios). Úpravy sú na vetve `psst` založenej na najnovšom stabilnom tagu.
Prečo nie subtree: element-web má ~600 MB histórie; subtree by nafúkal hlavné repo a zlúčenia z upstreamu
sú cez fork + `git merge <tag>` priamočiarejšie. GitHub fork zároveň viditeľne zachováva AGPL pôvod.
Hlavné repo `georgonr/psst` drží ikony, server, CI a dokumentáciu; forky sú v `forks/*` ako submoduly.

**D3 — Žiadne samostatné repo psst-desktop.** `element-hq/element-desktop` je archivovaný; desktop bol
vrátený do monorepa element-web (`apps/desktop`). Fork `psst-web` preto pokrýva web aj desktop.

**D4 — Verzie upstreamov (najnovšie stabilné k 2026-11-13):** element-web **v1.12.35**,
element-x-android **v26.11.0**, element-x-ios **26.11.0** (tag `release/26.11.0`),
element-call **v0.28.2**, lk-jwt-service **v0.10.0**.

**D5 — CI workflowy sú v hlavnom repe**, nie vo forkoch. Forky obsahujú desiatky upstream workflowov
(publikovanie, Sentry, Localazy…), ktoré nechceme spúšťať; v hlavnom repe sa fork checkoutne na vetve `psst`.

**D6 — Overenie (bod 7) beží v efemérnych CI runneroch.** Docker lokálne nie je a na disku nie je miesto na VM
(colima). Runner `ubuntu-latest` má Docker, KVM pre Android emulátor a je to stále „lokálne" overenie,
nie nasadenie na server.

## Logo a ikony

**D7 — Piaty stĺpec (výška 8) má polomer 4, nie 6,5.** SVG pri `rx=6.5` na obdĺžniku 13×8 orezá `ry` na 4,
čím vznikne elipsa, nie zaoblený stĺpec. Polomer `min(6.5, h/2)` zachová „zaoblené konce" ako u ostatných.

**D8 — Generátor ikon bez závislostí.** Na stroji nie je rsvg/inkscape/ImageMagick/Pillow. `scripts/make-icons.sh`
volá čistý Python rasterizér (signed-distance funkcie zaoblených obdĺžnikov s analytickým anti-aliasingom),
ktorý **kreslí každú veľkosť z geometrie**, nič sa neprevzorkováva. `.icns` balí `iconutil`, `.ico` sa skladá
priamo (PNG záznamy 16–256). Android ikony sú VectorDrawable generované z tej istej geometrie.

**D9 — Varianty podľa platformy:** web/Windows/Linux/Android legacy = zaoblený štvorec ako master;
iOS, `apple-touch-icon`, PWA maskable a Android adaptívna ikona = pozadie cez celú plochu (OS si masku
robí sám; iOS ikony bez alfa kanála); macOS = mriežka Big Sur (dlaždica 824/1024, polomer 36/160 ≈ Apple 185/824).
Notifikačná a monochromatická ikona = plné biele stĺpce bez pozadia.

**D10 — Slovná značka** (`assets/psst-wordmark.svg`) má text „psst" ako geometrické ťahy (nie font), aby
nezávisela od písma; hrúbka ťahu 12 ladí so stĺpcami šírky 13.

## Podpisovanie

**D11 — Android release kľúč nikdy neopustí lokálny stroj.** Keystore je v `~/psst-keys` (mimo repa,
ignorovaný). CI stavia **nepodpísané** release APK/AAB a podpisujú sa lokálne skriptom
`scripts/android/sign-release.sh` (zipalign + apksigner, jarsigner pre AAB). Kľúč ani heslá sa nenahrávajú
do GitHub secrets — únik kľúča by znamenal stratu možnosti aktualizovať appku; lokálne podpisovanie je
jednoduchšia a bezpečnejšia hranica dôvery. Emulátorový test v CI používa jednorazový debug kľúč.

## Prierezové rozhodnutia počas práce

**D12 — Workflowy sú v `ci/workflows/`, nie v `.github/workflows/`.** Token `gh` účtu `georgonr` má scope
`repo`, `gist`, `read:org`, ale nie `workflow` — GitHub odmietne akýkoľvek push, ktorý mení `.github/workflows/*`.
Pridanie scope vyžaduje interaktívne prihlásenie v prehliadači (`gh auth refresh -s workflow`). V keychaine je aj
token iného účtu (`infomaxicz`) so scope `workflow` — **zámerne nepoužitý**, nie je to prístup vlastníka repa.
Aby sa dala pushnúť zvyšná práca, história bola prepísaná (len lokálne, pred pushom) tak, že workflowy ležia v
`ci/workflows/`; `scripts/enable-ci.sh` ich po pridaní scope jedným príkazom aktivuje a spustí.
Dôsledok: **žiadny klient ani serverový stack zatiaľ nebol skompilovaný/spustený** (viď REPORT.md).

**D13 — Kanály = verejné miestnosti a priestory v lokálnom adresári servera.** Federácia je vypnutá a registrácia
len cez tokeny, takže „verejná" miestnosť je viditeľná iba používateľom PSST. Web config povoľuje vytváranie
verejných miestností/priestorov (`UIFeature.allowCreatingPublicRooms/Spaces: true`), Synapse povoľuje publikovanie
do adresára (`room_list_publication_rules: allow`) a adresár nie je dostupný bez prihlásenia.

**D14 (nahradené D30) — Registrácia s tokenom prebieha na webe (app.macet.eu alebo desktop).** Element X (Android aj iOS)
podporuje vytvorenie účtu len cez Matrix Authentication Service (OIDC); stack MAS nepoužíva (jednoduchší provoz,
Synapse priamo vie `registration_requires_token`). Mobilné appky sa prihlasujú heslom k existujúcemu účtu.
Pozvánka = odkaz na `https://app.macet.eu/#/register` + token z `server/scripts/new-invite.sh`.

**D15 — App Links / Universal Links servíruje nginx na app.macet.eu.** `assetlinks.json` obsahuje SHA-256
odtlačok release certifikátu (verejný údaj) a `apple-app-site-association` čaká na `APPLE_TEAM_ID` v `server/.env`.

**D16 — Pracovné stromy forkov sú v hlavnom repe ako submoduly s `ignore = all`.** `~/Desktop` je synchronizovaný
s iCloudom a pri ~5 GB voľného miesta macOS odkladá súbory („dataless"); `git status` potom visí na tisícoch
súborov v `forks/web`. Zdrojom pravdy sú vetvy `psst` na GitHube.

**D17 (pre Android nahradené D32) — Push notifikácie bez Element/matrix.org infraštruktúry.** Android: len UnifiedPush (verejná gateway
`matrix.gateway.unifiedpush.org` alebo gateway distribútora, napr. ntfy) — bez distribútora chodia notifikácie len
pri otvorenej appke. iOS: push gateway nastavená na `https://chat.macet.eu`, ale Sygnal s APNs kľúčom nie je
súčasťou stacku (vyžaduje Apple Developer účet) → na iOS zatiaľ žiadne push notifikácie.

## Súhrn rozhodnutí po platformách

Plné znenie s dôvodmi: [web + desktop](docs/decisions/web-desktop.md) · [android](docs/decisions/android.md) ·
[ios](docs/decisions/ios.md) · [server](docs/decisions/server.md).

- **Web/Desktop:** config v `apps/web/psst/config.json` (CI ho kopíruje); homeserver napevno, `disable_custom_urls`;
  registrácia tokenom natívne (bez zmien kódu); bez PostHog/Sentry/rageshake/integrácií/máp/Jitsi; skupinové hovory
  len embedded Element Call; tmavá téma `custom-psst` s akcentom `#38BDF8` ako default; odkaz na zdroják v
  Help & About; desktop `appId eu.macet.psst`, URL schémy `eu.macet.psst` a `psst`, bez auto-updatera, Seshat
  ponechaný, nepodpísané buildy; upstream workflowy vo forku vypnuté.
- **Android:** zámok cez `DefaultEnterpriseService` (`accountProviderAllowList = [chat.macet.eu]`,
  `canConnectToAnyAccountProvider = false`) + spevnenie (ignorované `mobile.element.io` login linky, vypnutý
  Element Pro well-known); flavour `fdroid` (bez Firebase/Google služieb); analytika = noop modul; app links len
  `app.macet.eu`; release build nepodpísaný v CI, podpis lokálne (D11); ABI arm64, armv7, x86_64.
- **iOS:** `eu.macet.psst` + `.nse`, `.shareextension`, `group.eu.macet.psst`; žiadny `DEVELOPMENT_TEAM` v repe;
  `accountProviders = [chat.macet.eu]`, `allowOtherAccountProviders = false`; všetky analytické kľúče `nil`;
  mapy vypnuté; associated domains len `app.macet.eu`; odstránená migrácia z Element Classic; build v CI na
  `macos-26` s Xcode 27 (lokálny Xcode 16.0 nestačí).
- **Server:** jeden compose projekt, `./deploy.sh`; všetko v `server/data/`; federácia vypnutá na 3 úrovniach
  (bez listenera, nginx 404, bez 8448 navonok) s jedinou internou výnimkou pre OpenID userinfo (lk-jwt-service);
  E2EE predvolene vo všetkých miestnostiach; LiveKit `7881/tcp` + `7882/udp`, bez TURN; Element Call na
  `call.macet.eu`; admin API len na `127.0.0.1:8008` (SSH tunel).

## Build a overenie naostro (2026-11-13, druhá dávka)

**D18 — Repo presunuté do `~/psst` čistým klonom z GitHubu.** Proces stratil prístup k `~/Desktop` (TCC),
všetko bolo pushnuté, takže klon je ekvivalent presunu. Privátne vnorené submoduly Elementu
(`element-ios-enterprise`, `element-android-enterprise`) majú vo forkoch `update = none`, inak
`git clone --recurse-submodules` padá. Starú kópiu `~/Desktop/psst` treba zmazať ručne.

**D19 — Android emulátor s x86_64 image (API 33), nie arm64.** Intel Mac (HVF) arm64 system image nespustí.
API 33, lebo od API 34 sú systémové CA v APEX module a testovací self-signed certifikát sa nedá pridať do
`/system/etc/security/cacerts`. Testuje sa x86_64 split podpísaný rovnakým release kľúčom.

**D20 — JDK a Node mimo Homebrew.** Homebrew pre Intel Mac už nedodáva bottles (openjdk@21 by sa kompiloval
zo zdrojov aj s ~12 závislosťami). Temurin 21 a Node 24.22.0 sú oficiálne tarbally s overeným SHA-256 v `~/.local`.

**D21 — Lokálne overenie bez `/etc/hosts`.** Domény `*.macet.eu` sa mapujú na 127.0.0.1 len v testovacom
procese: Python (`socket.getaddrinfo`), Chromium/Electron (`--host-resolver-rules`), emulátor (`/system/etc/hosts`).
Systém ani produkčné domény sa tým nemenia; heslo správcu nebolo treba.

**D22 — Test-only limity prihlásení v Synapse.** Lokálne cez colima prichádzajú všetky požiadavky z IP brány
Dockeru, takže testovacie klienty zdieľajú `rc_login.address` (→ `M_LIMIT_EXCEEDED`). `compose.test.yml` pridáva
druhý config `templates/synapse/test-overrides.yaml`; produkcia ho nepoužíva (tam `x_forwarded` + reálne IP).

**D23 — `/widgets/` v nginx bez SPA fallbacku.** Embedded Element Call si pýta voliteľný
`widgets/element-call/config.json`; SPA fallback vracal `index.html` → JSON chyba → hovor visel na „Loading…".
Teraz 404 → Element Call použije predvolenú konfiguráciu. Skutočná produkčná chyba nájdená živým testom.

**D24 — Serverový default: každý člen sa môže pripojiť do hovoru.** `default_power_level_content_override`
(všetky presety) zachováva Synapse defaulty a nastavuje `org.matrix.msc3401.call.member` a `m.rtc.member` na 0.
Element Web to robí vo svojich miestnostiach sám, miestnosti od iných klientov/botov by inak hovor
nepovolili („You do not have permission to start video calls").

**D25 — Android: `ndk.abiFilters` len pre AAB.** Kombinácia s `splits.abi` zhadzovala konfiguráciu pri samostatnom
APK builde. APK = 3 splity (arm64-v8a, armeabi-v7a, x86_64), AAB obsahuje tie isté 3 ABI.

**D26 — iOS CI na runneri `xcode-27`, simulátor len arm64.** GitHub `macos-26` má najviac Xcode 26.6, upstream
26.11.0 vyžaduje Xcode 27 (GitHub ho ponúka ako public preview pod labelom `xcode-27`, rovnako ako upstream).
matrix-rust-sdk nemá x86_64 simulátorový slice → `ARCHS=arm64`.

**D27 — Kontrast prihlasovacej stránky.** Ľavý stĺpec s logom bol len rozmazané pozadie (sivý), biela slovná
značka bola zle čitateľná → tmavý poloprehľadný podklad `rgb(2,6,23,.72)` (`_AuthHeader.pcss`, `PSST:`).

**D28 — macOS desktop universal (x64 + arm64), nepodpísaný (ad-hoc).** Postavený lokálne na Intel Macu; jedna
appka pre Intel aj Apple Silicon. Gatekeeper pri prvom spustení vyžaduje pravý klik → Otvoriť.

## Server pripravený na nasadenie, registrácia na mobile, notifikácie (2026-11-13, tretia dávka)

**D29 — Projekt v `~/proj/psst`.** Presunutý z `~/psst`; v repe neboli absolútne cesty (len v dokumentácii).
`~/Desktop/psst` je pracovný adresár relácie — zmazanie zablokovala bezpečnostná kontrola, treba ho zmazať ručne.

**D30 — Matrix Authentication Service (MAS 1.29) na `auth.macet.eu`.** Element X vie vytvoriť účet len cez OIDC
(MAS). Synapse deleguje autentifikáciu (`matrix_authentication_service`, `enable_registration: false`,
`password_config.enabled: false`). Registrácia heslom je v MAS zapnutá, ale **vyžaduje registračný token**
(`password_registration_token_required`), e-mail sa nevyžaduje (žiadny SMTP). Pozvánky: `members.sh invite`.
Prihlásenie starších klientov ide cez MAS compat endpointy (`/_matrix/client/*/login|logout|refresh` → MAS).
Nahrádza D14.

**D31 — OIDC klienti: všetky appky majú `client_uri = https://app.macet.eu`, natívne redirect schémy `eu.macet.app`.**
Politika MAS vyžaduje, aby vlastná schéma bola obrátená doména `client_uri` — `eu.macet.psst:/…` (pôvodná
desktopová) MAS odmietol, preto desktop aj iOS používajú `eu.macet.app` ako primárnu schému (Android už mal).
`allow_host_mismatch: true` povoľuje metadáta (tos/policy/logo) na inom hoste. Overuje `tests/server/oidc_clients_test.py`.

**D32 — Android notifikácie: self-hosted ntfy (`ntfy.macet.eu`), predvolená Matrix push brána vo forku.**
ntfy povoľuje anonymne len témy `up*` (`auth-default-access: deny-all`), web UI aj registrácia sú vypnuté.
Člen potrebuje appku ntfy s *Default server* `https://ntfy.macet.eu` a vypnutou optimalizáciou batérie
(Android 13 inak nedovolí ntfy spustiť službu na pozadí — overené v emulátore). Synapse posiela len `event_id`
(`push.include_content: false`). Nahrádza D17 pre Android.

**D33 — iOS notifikácie: Sygnal (APNs) ako compose profil `apns`.** Zapne sa, keď deploy.sh nájde
`secrets/apns/AuthKey_<KEY_ID>.p8` a pozná Team ID (`--apple-team-id`); app_id `eu.macet.psst.ios.prod`
(production) a `.dev` (sandbox), topic `eu.macet.psst`. Push brána je `https://chat.macet.eu/_matrix/push/v1/notify`.

**D34 — Push brány sú za nginx; Synapse má v `ip_range_whitelist` len pevnú IP nginx (172.30.0.10).** Synapse
predvolene blokuje privátne rozsahy (ochrana pred SSRF); povolenie jedinej adresy reverznej proxy je minimálne.
Pevná IP + aliasy domén v Docker sieti chýbali (úprava compose sa pôvodne neaplikovala) — opravené a overené.

**D35 — TURN cez coturn v host sieti, nie vstavaný TURN LiveKit.** LiveKit ohlasuje relay adresu ako
`node_ip:port`; v Docker bridge sieti sa SFU k relay soketom nedostane (porty nie sú publikované) — test to
potvrdil (ICE páry „failed"). coturn v host sieti relayuje na IP servera, `denied-peer-ip` všetko okrem IP
servera (nie je otvorený relay), dočasné prihlasovacie údaje generuje LiveKit (TURN REST, `turn_servers.secret`).
**TURN/TLS na 443:** nginx `stream` rozlišuje SNI — `turn.macet.eu` ukončí TLS a pošle TURN-over-TCP na coturn
(brána Docker siete 172.30.0.1:3478, UFW povolené len z 172.30.0.0/24); ostatné domény idú na interný HTTPS
server 127.0.0.1:8443 s PROXY protocol (zachová IP klienta). Hovor s politikou „len relay" overený (médiá
tečú cez `relayProtocol=tls`) v Linux kontajneri s dôverou v testovací certifikát — WebRTC overuje TLS
certifikát TURN aj s `--ignore-certificate-errors`.

**D36 — `deploy.sh <IP> <email>` robí všetko:** pre-flight (Linux/root, inštalácia Dockeru na Debian/Ubuntu,
DNS 6 subdomén → IP cez 1.1.1.1, porty 80/443/7881/7882/3478, disk ≥ 20 GB, RAM), hardening, tajomstvá,
konfigurácie, PSST web z GitHub Release, štart, databáza `mas`, Let's Encrypt pre 6 domén, cron (zálohy 03:17,
healthcheck každých 10 min). `--contact`/`--hosting` vyplní právne stránky. `--local-test` = lokálny test.

**D37 — Hardening (scripts/harden.sh):** admin `psst` s kľúčmi roota, `sudo` bez hesla (nemá heslo), SSH len
kľúčom + `PermitRootLogin no` **len ak má admin kľúč** (inak varovanie, nikoho nezamkne), UFW, fail2ban (sshd),
unattended-upgrades s reštartom o 04:30. Overené v Debian 12 kontajneri vrátane idempotencie.

**D38 — Zálohy šifrované openssl AES-256-CBC + PBKDF2 (600 000 iterácií) heslovou frázou `secrets/backup.pass`.**
openssl je všade (žiadna ďalšia závislosť). Fráza sa nezálohuje (archív by inak nebol chránený) — deploy.sh
vyzve uložiť ju mimo servera. Rotácia 7 denných / 4 týždenné / 6 mesačných, overenie dešifrovania po každej
záloze, voliteľný rsync mimo servera. Obnova overená lokálne aj v CI (zhoda podpisového kľúča, účty, miestnosti).

**D39 — PSST web sa na server dostane cez GitHub Release** (`releases/latest/download/psst-web.tar.gz`), nie cez
`gh` CLI (na VPS nie je). Release obsahuje len web distribúciu; podpísané APK a desktopové inštalátory sa
nezverejňujú (zostávajú v `dist/` a CI artefaktoch). `fetch-web.sh` synchronizuje obsah do existujúceho `app/`
— nahradenie adresára (`mv`) rozbilo bind mount nginx (404), opravené.

**D40 — Právne stránky (SK + EN) servíruje nginx z `templates/app/legal/`** — nezávisle od web buildu, na
`app.macet.eu/terms.html` a `/privacy.html`; odkazujú na ne MAS (súhlas pri registrácii), web/desktop (Help &
About, päta prihlásenia), Android a iOS (Nastavenia → About/Legal).

**D41 — Desktop build bez nx cache (`NX_SKIP_NX_CACHE=true`).** nx považoval balenie desktopu za nezmenené aj po
výmene `webapp.asar` a vrátil starý dmg z cache (so starým webom). CI cache nepoužíva; lokálne je to nutné.

## Produkčné nasadenie na PSST (Hetzner CX33, 204.168.160.131) — 2026-11-13/14

**D42 — Produkcia beží len na 4 doménach: chat, app, call, push.macet.eu.** DNS (webglobe) má A záznamy len pre
tieto štyri mená; `auth.`, `ntfy.`, `turn.macet.eu` padajú na wildcard starého servera (195.181.248.25) a zmeniť
ich nevieme. Preto:
- **MAS** beží na ceste `https://chat.macet.eu/auth/` (MAS `listeners[].prefix: /auth`, `public_base`/`issuer`
  s cestou). Klienti ho nachádzajú dynamicky cez `/_matrix/client/v1/auth_metadata` — appky netreba meniť.
  Compat `/_matrix/client/*/login|logout|refresh` nginx prepíše na `/auth/_matrix/…`. Synapse volá MAS na
  `http://mas:8080/auth/`. Samostatná subdoména sa dá zapnúť v `.env` (`AUTH_DOMAIN=auth.… AUTH_PREFIX=`).
- **ntfy (UnifiedPush + Matrix push brána)** je na `push.macet.eu` (zadanie). Android fork: predvolená push
  brána `https://push.macet.eu/_matrix/push/v1/notify` → nový APK.
- **TURN/TLS na 443 zdieľa doménu `call.macet.eu`** s Element Call. nginx stream rozhoduje podľa SNI **a ALPN**:
  SNI call.macet.eu bez ALPN h2/http/1.x → TURN (coturn), inak HTTPS. Prehliadače vždy posielajú ALPN, TURN
  klient WebRTC nie. `TURN_DOMAIN=turn.…` v `.env` vráti samostatnú doménu.
- **TURN/UDP 3478 sa nepublikuje** — politika firewallu je len 22, 80, 443, 7881/tcp, 7882/udp. coturn počúva
  len na bráne Docker siete (172.30.0.1) pre nginx; LiveKit klientom ponúka iba `turns:call.macet.eu:443`.

**D43 — Docker nesmie obísť UFW.** `daemon.json`: `"ip": "127.0.0.1"` (port bez IP sa publikuje len na loopback),
`no-new-privileges`, `live-restore`, `userland-proxy: false`, `icc: false`, json-file 20m×5. Verejné porty sú
v compose explicitne `0.0.0.0:` (nginx 80/443, LiveKit 7881/tcp, 7882/udp). Navyše reťazec `DOCKER-USER`
(v `/etc/ufw/after.rules`) púšťa z eth0 do kontajnerov len nové spojenia na 80, 443, 7881/tcp, 7882/udp —
aj omylom publikovaný port zostane zvonka zatvorený. IPv6: AAAA záznamy nie sú, Docker IPv6 nemá → na IPv6
je dostupný len SSH.

**D44 — Hardening servera robí operátor mimo deploy.sh, deploy beží s `--skip-harden`.** Server už má
prísnejší hardening (`AllowUsers deploy`, sysctl, AIDE, ClamAV, auditd, noexec /tmp, swap — viď
`~/proj/psst-server-notes.md`); `harden.sh` by vytvoril ďalšieho používateľa a otvoril 3478/udp. Cron
(zálohy + healthcheck) teraz deploy.sh inštaluje aj pri `--skip-harden` (okrem `--local-test`).
`harden.sh` už 3478/udp neotvára.

**D45 — Žiadne externé notifikácie zo servera.** AIDE (denne), ClamAV (týždenne), healthcheck (systém denne +
stack každých 10 min) píšu len do `/var/log/psst/*.log` a `/var/log/psst-*.log` (logrotate týždenne, 12×).

**D46 — TLS: Mozilla intermediate.** nginx bez `ssl_ciphers` ponúkal v TLS 1.2 aj CBC/CAMELLIA/ARIA (testssl: LUCKY13).
Teraz len ECDHE + AES-GCM/ChaCha20 (HTTPS aj TURN/TLS listener), krivky X25519/P-256/P-384, TLS 1.2+1.3, HSTS.
SSL Labs: chat/app/push A+, call A (klient bez ALPN dostane TURN/TLS listener bez HSTS — dôsledok D42).
`deploy.sh` renderuje konfigurácie na mieste (bind mount jedného súboru) a reštartuje služby so zmenenou konfiguráciou.

## Android notifikácie cez Google FCM (2026-11-14, piata dávka)

**D47 — Android: FCM namiesto UnifiedPush/ntfy (nahrádza D32).** Zadanie: má stačiť jedna appka. UnifiedPush
vyžadoval druhú appku (ntfy) a vypnutú optimalizáciu batérie. Push brána zostáva **náš Sygnal**
(`https://chat.macet.eu/_matrix/push/v1/notify`, FCM HTTP v1), nie Element/matrix.org. Cena: Google vidí push token
zariadenia, čas notifikácie, ID udalosti a miestnosti a počet neprečítaných — obsah (ani šifrovaný) cez Google nejde
(pusher `event_id_only` je vo forku napevno + `push.include_content: false`). Stránka Ochrana súkromia to uvádza.

**D48 — Firebase projekt `psst-macet` je minimálny.** Vytvorený cez gcloud + Firebase Management API (účet
muckajur@gmail.com, bez Google Analytics). Po `addFirebase` Google zapol ~40 API — vypnuté všetko okrem
`fcm`, `fcmregistrations`, `firebaseinstallations`, `firebase` a správy projektu (IAM, serviceusage, logging…).
„Browser key" zmazaný; Android API kľúč obmedzený na balík `eu.macet.psst` + SHA-1 release certifikátu a len na
API `fcmregistrations` + `firebaseinstallations`. Service account `sygnal-fcm@…` má jedinú rolu
`roles/firebasecloudmessaging.admin` (najužšia predpripravená rola na odosielanie).

**D49 — Hodnoty Firebase sú vo forku ako `firebase.xml`, bez google-services pluginu.** Rovnako to robí upstream;
`google-services.json` je len v `~/psst-keys`. App ID, sender ID a API kľúč sú verejné údaje (sú v každom APK),
kľúč chráni obmedzenie z D48. Kľúč service accountu je len na serveri (`secrets/fcm/service-account.json`, 600 root —
Sygnal beží v kontajneri ako root) a v `~/psst-keys/sygnal-fcm-sa.json`; nikdy v repe.

**D50 — Variant `gplay` je predvolený a jediný distribuovaný; UnifiedPush modul sa nebalí.** V APK overené:
žiadne `org/unifiedpush`, žiadny Firebase Analytics/Crashlytics/measurement SDK (analytika bola z Firebase
závislostí vylúčená už v upstreame, manifest má `firebase_analytics_collection_deactivated`). Variant `fdroid`
zostáva v kóde, ale nemá žiadny push provider.

**D51 — ntfy odstránený zo servera; `push.macet.eu` len presmeruje (301) na app.macet.eu**, staré UnifiedPush
endpointy vracajú 410. Doména ostáva v certifikáte (DNS záznam existuje, netreba meniť certifikát ani DNS).
Sygnal má compose profil `sygnal` (FCM a/alebo APNs podľa nahraných kľúčov), zvonka je dostupný len cez nginx;
port 5000 je iba v Docker sieti. Zálohy už neobsahujú ntfy, obsahujú FCM kľúč (v `secrets/`).

**D52 — Dôsledok pre existujúce inštalácie:** APK z 13. 11. (UnifiedPush) po tejto zmene nedostáva notifikácie —
treba nainštalovať nové APK (rovnaký podpis, dá sa nainštalovať cez staré). `versionCode` zostal 202611004.

**D53 — Notifikácie na fyzických telefónoch (2026-11-14): server bol v poriadku, chyba bola v správaní appky.**
Diagnostika: Synapse doručil každý push (Android → náš Sygnal → FCM, iPhone → brána Elementu na matrix.org), obe
brány vrátili 200 bez odmietnutia a telefón sa po každom pushi do sekundy ozval na server. Firewall ani egress nič
neblokuje, push pravidlá sú predvolené. Android do 08:13 nemal žiadny funkčný pusher (starý ntfy zanikol s ntfy, D52).
V psst-android (fork) dve zmeny voči upstream Element X 26.11:
- kanál pre správy má `IMPORTANCE_HIGH` (upstream `DEFAULT` = zvuk, ale žiadne vyskakovacie okno) a nové ID
  `PSST_NOISY_NOTIFICATION_CHANNEL_ID_V3` — starý kanál sa zmaže, čím sa vynulujú aj stlmené nastavenia z inštalácie,
- prichádzajúci hovor zvoní, ak appka do 12 s (upstream 3 s) zistí aktívny hovor v miestnosti; ak to nestihne,
  zvoní, kým samotné zvonenie neexpiruje (max. 30 s). Na lacných telefónoch appka spustená pushom 3 s nestihla
  a hovor sa zobrazil len ako bežná notifikácia „📹 Incoming call".

**D54 — Verzovanie artefaktov.** Číslo buildu = `github.run_number` CI workflowu danej platformy (web a desktop
zdieľajú `web-desktop.yml`), iOS = posledný build v TestFlighte + 1 (Apple vyžaduje rastúce číslo). Dátum = deň buildu
v UTC. Názov `psst-<platforma>-<RRRRMMDD>-b<N>[-<abi>].<prípona>`; ABI skrátené na `arm64`/`armv7`/`x86_64`.
Číslo a dátum sú vidieť v appke (About). Android `versionCode = (21 000 000 + N) × 10 + ABI` — nad pôvodnou
schémou Element X (`202611xxx`), aby sa každé nové APK nainštalovalo cez staré; `versionName` `26.11.0-bN (RRRR-MM-DD)`.
Lokálny build bez CI má `b0` a `publish.py` ho odmietne, takže dve rôzne verzie s rovnakým číslom nevzniknú
(re-run toho istého behu CI postaví rovnaký commit s rovnakým číslom). `dist/<platforma>/` = len najnovšia verzia,
staršie v `dist/archive/<platforma>/`, prehľad `dist/LATEST.md` (generuje `scripts/release/publish.py`).

**D55 — iOS: príprava TestFlightu.** Tím `MHV67VMY8T` je zdieľaný → len pridávame a meníme výhradne objekty „psst …"
(bundle ID `eu.macet.psst`, `.nse`, `.shareextension`; distribučný certifikát `K2778R2L24`, súkromný kľúč len
v `~/psst-keys/ios-dist`; profily „psst AppStore <bundle>"). Apple cez API nedovolí vytvoriť App Group ani záznam
appky (`apps` nemá CREATE) a Xcode v CI odmieta API kľúč pri automatickom podpisovaní → tieto dva kroky robí človek
raz ručne (`scripts/ios/README.md`), všetko ostatné `scripts/ios/release-testflight.sh`. Podpisovanie manuálne
(certifikát + profily v GitHub secrets), build na runneri `xcode-27`, upload `altool` s API kľúčom.
Entitlementy, ktoré profil nemá (NSE filtering — vyžaduje súhlas Apple; Communication Notifications — len cez portál),
workflow pred buildom vynechá; App Group je povinná a bez nej build skončí chybou.
**Exportná zhoda:** `ITSAppUsesNonExemptEncryption = false` (ako Element X) — appka používa len štandardné
algoritmy (AES, Curve25519, SHA-2 v Olm/Megolm/vodozemci a TLS), nič proprietárne, a celý kryptografický kód je
verejne dostupný open source (AGPL, GitHub). Takýto softvér podľa US EAR §734.3(b)(3)/§742.15(b) nepodlieha
kontrole a od 2021 nevyžaduje ani oznámenie BIS/NSA; žiadny výročný self-classification report.
Povinnosť voči úradom pre TestFlight a EÚ teda nevzniká. **Pred verejným vydaním v App Store vo Francúzsku** treba
overiť, či netreba ohlásenie ANSSI (Apple sa pri distribúcii vo Francúzsku pýta na francúzsku deklaráciu).
**APNs:** Sygnal `eu.macet.psst.ios.prod` (production) a `.ios.dev` (sandbox), topic `eu.macet.psst`, kľúč
`NVM823LAXK` na serveri v `secrets/apns/` (600 root), overené odpoveďou APNs `BadDeviceToken` na falošný token.
`apple-app-site-association` už obsahuje `MHV67VMY8T.eu.macet.psst`.

**D56 — Administračná stránka https://app.macet.eu/admin.** Malá služba `server/admin` (FastAPI, server-rendered
HTML bez externých skriptov, kontajner `admin` ako UID 10001, dostupný len cez nginx na app doméne — žiadna nová
DNS ani port). Prihlásenie výhradne cez MAS: statický dôverný klient `01KPSSTADM1N0000000000000A`
(authorization code + PKCE, scope `openid`); prístup len pre účty s admin právom v MAS (`can_request_admin`, teraz
`geo`), servisný `psstadmin` vylúčený, ostatní dostanú 403; admin právo sa overuje znova každých 5 min.
Ten istý klient má cez `policy.data.admin_clients` prístup k MAS admin API (client_credentials, `urn:mas:admin`)
— pozvánky sú priamo **registračné tokeny MAS** (tie isté ako `members.sh invite` a registrácia v appkách).
Kto sa ktorou pozvánkou zaregistroval: read-only rola `psst_admin_ro` s SELECT len na `user_registrations` a
`user_registration_tokens`. Blokovanie = MAS lock/unlock + príznak `locked` v Synapse (ako `members.sh`); `geo`,
servisný účet ani adminov zablokovať nejde. Bezpečnosť: session len na serveri (cookie = náhodné ID, Secure,
HttpOnly, SameSite=Strict, Path=/admin, max. 30 min, 15 min nečinnosti), CSRF token vo formulároch + kontrola
Origin (preto `Referrer-Policy: same-origin` — pri `no-referrer` posiela prehliadač `Origin: null`), rate limiting
(120 GET / 20 POST / 10 prihlásení za minútu na IP), prísna CSP, audit log `data/admin/audit.log` (kto, čo, kedy,
IP; JSON lines, zálohuje sa), poznámky „pre koho" v `data/admin/notes.sqlite`. Tajomstvá (klient, DB heslo,
Synapse admin token) len v `secrets/` na serveri, kontajner dostáva kópie `secrets/admin-run/` (400).
Kódy pozvánok `XXXX-XXXX` (bez zameniteľných znakov). MAS obmedzuje počet registrácií z jednej IP (ochrana proti
zneužitiu) — ponechané.

**D57 — Prichádzajúci hovor na zamknutom telefóne ako bežný hovor.** Príčina: od Androidu 14 smie appka zobraziť
hovor cez celú zamknutú obrazovku (rozsvietený displej, volajúci, Prijať/Odmietnuť) len s povolením „Upozornenia
na celú obrazovku" (`USE_FULL_SCREEN_INTENT`). Samsung ho appkám nainštalovaným z APK nechá vypnuté → systém ukáže
len notifikáciu na zamknutej ploche. Upstream Element X na to upozorní iba prehliadnuteľným bannerom v zozname
konverzácií. Oprava v psst-android: (1) `IncomingCallActivity` má `showWhenLocked`/`turnScreenOn` v manifeste aj cez
API 27+ (staré window flagy sú na nových Androidoch nespoľahlivé); hovor sa zobrazí a prijme bez odomknutia,
`ElementCallActivity` už nad zámkou beží. (2) `PsstCallReadiness`: pri prvom spustení a po každej aktualizácii, ak
povolenie chýba, jedna veta + priamo obrazovka `ACTION_MANAGE_APP_USE_FULL_SCREEN_INTENT`; potom žiadosť o výnimku
z optimalizácie batérie (`ACTION_REQUEST_IGNORE_BATTERY_OPTIMIZATIONS`, povolenie appka už mala). (3) Keď zazvoní
hovor bez povolenia: notifikácia s priamym odkazom na nastavenie a pri ďalšom otvorení appky výzva znova.
Notifikácia hovoru už bola správna (CallStyle, kanál „Ringing calls" `IMPORTANCE_MAX` s vyzváňaním,
`fullScreenIntent` na `IncomingCallActivity`) — bez zmeny. **Self-managed ConnectionService nie:** ani s ním
Android nezobrazí hovor nad zámkou inak než cez ten istý full-screen intent (vyžaduje rovnaké povolenie), pridal by
len Bluetooth/auto integráciu za cenu veľkého zásahu do Element X (ten telecom integráciu nemá) — samotný problém
by nevyriešil.

**D58 — Prihlásenie nového zariadenia QR kódom.** Synapse `experimental_features`: `msc4108_enabled: true`
(verzia 2024) a `msc4388_mode: open` (bezpečný kanál pre novšie klienty); MAS už podporoval device-code grant.
„open" = rendezvous môže založiť aj ešte neprihlásené zariadenie; dáta sú krátkodobé, šifrované medzi zariadeniami
a obmedzené rate limitom. Overené na produkcii: web „Link new device → Show QR code" → Android (nové zariadenie)
naskenuje → 2-ciferný kód na webe → overovací kód a „Grant access" v MAS → Android prihlásený. Kontakt cez QR:
Element X nemá vlastný skener kontaktov; QR v dialógu „Share" na webe/desktope je odkaz `https://app.macet.eu/#/user/…`
(`permalink_prefix`), ktorý Android po naskenovaní fotoaparátom otvorí priamo v psst (App Links overené) na profile
s tlačidlom „Message" — bez zmeny.

**D59 — Stránka na stiahnutie https://app.macet.eu/download.** Statická stránka generovaná na serveri
(`server/scripts/downloads.py`, bez JS, anglicky), súbory v `/opt/psst/server/downloads` (mimo `data/`, nezálohujú
sa — sú v `dist/archive`). Nahráva výhradne používateľ `psst-dl` cez SSH kľúč s forced command (nič iné nespustí),
ten istý kľúč používa lokálny podpisový skript Androidu aj CI (GitHub secret, hostiteľský kľúč pripnutý). Server
overí SHA-256 prijatého súboru, odmietne starší build a zmaže predošlú verziu; klient potom súbor stiahne cez HTTPS
a SHA-256 porovná — inak build zlyhá. Kontrola „stránka nie je pozadu" lokálne aj v CI (`release/latest.json`
v gite). Na prihlasovacej obrazovke webu/desktopu odkaz „Download apps" (`branding.auth_footer_links`).
**Aktualizácie desktopu:** Elementov updater (Squirrel/packages.element.io) je vypnutý (žiadne `update_base_url`)
a pre MSI ani nepodpísaný macOS by nefungoval; namiesto neho appka po štarte a raz denne prečíta
`/download/latest.json` a pri novšom builde ukáže systémovú notifikáciu s odkazom na stránku.

**D60 — Windows desktop E2E na `windows-latest`.** Workflow *Desktop Windows E2E* nainštaluje MSI (msiexec /qn),
spustí appku s CDP, prihlási sa cez MAS (URL zachytená v rendereri, callback vrátený appke), partner je Element Web
v headless Chromiu (E2EE na oboch stranách skutočné klienty). Testovacie účty sú **nové pre každý beh**
(`scripts/desktop/e2e-accounts.sh create|cleanup`): po druhom prihlásení Element vyžaduje potvrdenie identity
(iné zariadenie/recovery key), čo je správne pre ľudí, ale blokuje opakované automatické behy. Nájdené a opravené:
About na desktope ukazoval len verziu Electronu bez buildu (teraz `1.12.35-bN (dátum)`); Android `versionName`
so zátvorkami rozbíjal User-Agent (názov zariadenia „psst on 2026-11-15) (…") → teraz `26.11.0-bN+RRRR-MM-DD`.

## Tri chyby z telefónov a audit funkcií (2026-11-16, desiata dávka)

**D61 — Android: sprievodca nastavením a kanál správ.** (1) Nastavenia sa otvárali s `FLAG_ACTIVITY_NEW_TASK`;
One UI ich potom nechá v úlohe aplikácie Nastavenia a „Späť" nevráti do psst, takže ďalší krok neprišiel (na AOSP
sa to neprejaví). Teraz sa otvárajú v úlohe psst (bez NEW_TASK) a `MainActivity.onResume` po návrate sám zistí
skutočný stav a ukáže ďalší chýbajúci krok: upozornenia + vyskakovacie okno kanála správ → upozornenia na zamknutej
obrazovke (globálny prepínač → systémová stránka Upozornenia) → celoobrazovkové hovory → batéria. Každý krok
najviac raz za verziu; „Neskôr" pokračuje ďalším krokom hneď. (2) Kanál správ dostal nové ID `PSST_MESSAGES_V4`
(Android si pamätá nastavenia kanála, vrátane ručne zníženej dôležitosti), `IMPORTANCE_HIGH`, názov „Správy/
Messages"; staré `PSST_NOISY_*_V3` a `DEFAULT_NOISY_*_V2` sa pri štarte mažú. `lockscreenVisibility` appka nastaviť
nemôže (Android ju pri vytvorení kanála nahradí „bez prepísania" = rozhoduje nastavenie telefónu), preto ju
kontroluje sprievodca. Notifikácia je `CATEGORY_MESSAGE` s `MessagingStyle` (upstream). Overené v emulátore
(Android 14): vyskakovacie okno, zamknutá obrazovka, aktualizácia b13 → b18 → b20 (starý kanál zmazaný).
Samsung One UI má navyše vlastné „Štýl vyskakovacích upozornení" a „Upozornenia na zamknutej obrazovke → Skryť obsah"
— tie appka nevidí ani nezmení; na skutočnom A05 treba overiť.

**D62 — Neoverená relácia na webe/desktope sa nesmie tváriť ako overená.** Príčina zle zobrazeného stavu: keď
iné zariadenie resetuje digitálnu identitu (Element X: „Can't confirm?" → reset — v databáze to vidno aj na dvoch
skutočných účtoch), existujúca relácia na počítači prestane byť overená, ale upstream Element ukáže len odložiteľný toast
„Verify this device" (Later/Continue) a appka ďalej normálne funguje — vyzerá ako overená. `force_verification`
upstream platí len pri čerstvom prihlásení. Fork: s `force_verification` sa zablokuje aj existujúca relácia,
ktorá stratila overenie — pri štarte (`shouldForceVerification`) aj počas behu (DeviceListener →
`psst_force_verification` → obrazovka „Confirm your digital identity"). Nasadené (web b13, desktop b15) a overené
na produkcii: reset identity z Androidu → web sa okamžite prepne na potvrdenie identity → „Use another device" →
telefón (otvorený) → emoji → späť v appke. Skutoční používatelia: všetky ich aktívne webové/desktopové relácie sú
podpísané aktuálnym kľúčom (overené read-only v DB), zmena ich nezablokuje.

**Chýbajúca notifikácia o žiadosti o overenie (bez zmeny kódu — obmedzenie protokolu a upstreamu).** Žiadosť
o overenie zariadenia je *to-device* správa; Matrix push (pravidlá aj Sygnal) existuje len pre udalosti
v miestnostiach, MSC na push to-device správ neexistuje. Element X ju preto zobrazí len pri bežiacej synchronizácii
(otvorená appka) a s limitom 1 minúta; staršiu žiadosť zahodí. Neoverené nové zariadenie Element X navyše vôbec
neregistruje push (až po overení). Postup pre ľudí: overovať tak, že **na novom zariadení** zvolíte „Use another
device" a **na starom zariadení appku otvoríte**. Možné rozšírenie (navrhnuté, nenasadené): malá služba za nginx
(`mirror` na `PUT /sendToDevice/m.key.verification.request/…`) pošle cez Sygnal „budíček" na pushery cieľového
používateľa a fork Androidu zobrazí notifikáciu „Žiadosť o overenie — otvorte psst"; iOS NSE by bez entitlementu
na filtrovanie ukázal len všeobecný text.

**D63 — Android: kontrola novej verzie.** APK sa inštaluje mimo obchodu, nič neupozorní na novší build (zastarané
APK boli príčinou výpadku push v D52). Appka najviac raz za 12 h (pri `onResume`, keď sprievodca nič neukazuje)
prečíta verejné `https://app.macet.eu/download/latest.json` (bez cookies a údajov o používateľovi); ak je
`android.build` vyšší než nainštalovaný (`versionCode/10 − 21 000 000`), ponúkne „Stiahnuť" → stránka na stiahnutie.
Ten istý build ponúkne znova najskôr o 3 dni. iOS rieši aktualizácie TestFlight/App Store.

**D64 — Audit funkcií (docs/FEATURE-MATRIX.md).** Testuje sa na produkcii, výhradne na nových testovacích účtoch
(`qa-au*`), ktoré sa po audite deaktivujú; skutočných používateľov ani ich miestnosti sa test nedotkne. Web:
`scripts/audit/web-audit.mjs` (Playwright, partner = ďalšia webová relácia). Windows/macOS: workflow *Desktop audit*
nainštaluje MSI/DMG na GitHub runneri a spustí rovnakú sadu (`features.mjs`) cez CDP; hovor s blokovaným UDP cez
firewall OS. Android: emulátor API 34 s Google Play services, ručne riadený cez adb/uiautomator + webový partner
(`scripts/audit/call-partner.mjs` pre hovory), blokované UDP cez iptables. iOS: workflow *iOS audit* — XCUITest
`PsstAuditTests` v simulátore + partner Element Web (`ios-partner.mjs`); podpísaný build nie je (zmluva v App Store
Connect), takže bez APNs, kamery a mikrofónu. Prihlasovacie údaje testovacích účtov len ako šifrované GitHub
secrets, po audite zmazané. Bunka „funguje" len po skutočnom teste.

**D65 — Server: adresár členov, nešifrované verejné kanály.** (1) `limit_profile_requests_to_users_who_share_rooms`
+ `search_all_users: false` spôsobovali, že Element X pri platnom používateľovi písal „This Matrix ID can't be found"
a nový kontakt sa nedal nájsť menom. Na uzavretom serveri (registrácia len pozvánkou) je zoznam členov ako firemný
adresár → `search_all_users: true`, profily členov viditeľné aj bez spoločnej miestnosti; mimo prihlásených
členov sa nič nezverejňuje (`require_auth_for_profile_requests`). (2) `encryption_enabled_by_default_for_room_type:
invite` (predtým `all`): súkromné miestnosti a DM sú šifrované automaticky, verejné kanály nie — noví členovia
kanála vidia históriu a funguje serverové vyhľadávanie; šifrovanie kanála môže tvorca zapnúť ručne.

**D66 — QR prihlásenie: relácia 5 minút namiesto 60 s.** Synapse drží rendezvous reláciu MSC4108 natvrdo 60 s od
vytvorenia QR kódu (zápisy ju nepredlžujú, voľba v konfigurácii neexistuje). Celý postup — naskenovať, opísať
2 číslice, opísať overovací kód v MAS, „Grant access" — musel stihnúť do minúty, inak „The sign in was not
completed in time" (v produkčných logoch: posledný zápis telefónu 63 s po vytvorení → 404). `server/synapse/
Dockerfile`: oficiálny image + jediná zmena `RendezvousHandler(self, ttl=5 min)`; build zlyhá, ak sa riadok
v novej verzii Synapse zmení. Overené: prihlásenie cez QR prešlo pri 96 s. MSC4388 má už 120 s (bez zmeny).

## Chyby z testov na skutočných zariadeniach (2026-11-16, dvanásta dávka)

**D67 — Samsung: zvuk bez vyskakovacieho okna — diagnostika v appke a tichá súhrnná notifikácia.** Samsung A05 nebol
počas dávky pripojený cez adb, takže dôkaz zo samotného telefónu chýba. Porovnanie s upstreamom Element X v26.11.0
(`docs/android-notifications-upstream.md`): cesta push → WorkManager → resolver → renderer je v psst nezmenená; líšime
sa len kanálom (HIGH namiesto DEFAULT, D61). Našla sa upstream chyba: `GROUP_ALERT_CHILDREN` je nastavené na
notifikáciách miestností, kde nemá účinok, a súhrnná notifikácia skupiny (rovnaký HIGH kanál, `GROUP_ALERT_ALL`) tak
sama zvoní pri každej prvej správe po vyčistení. Na AOSP ju stlmí len limit 1 upozornenie/s na appku (emulátor:
`notification_alert` len pre notifikáciu miestnosti). Na One UI s pomalým telefónom môže zvoniť súhrn, ktorý sa nikdy
neukáže ako vyskakovacie okno → presne „pípne, ale nič nevyskočí". b24: súhrn má `GROUP_ALERT_CHILDREN` (nikdy
nezvoní). Keďže príčinu na Samsungu nemožno potvrdiť bez telefónu, b24 pridáva Nastavenia → Upozornenia →
„Diagnostika upozornení (psst)": stav systému, všetky kanály (dôležitosť, zamknutá obrazovka, zmenené používateľom),
čitateľné nastavenia telefónu (vrátane Samsung pop-up / lock screen), aktívne notifikácie, záznam pushov a
zobrazených notifikácií (kanál, dôležitosť, onlyAlertOnce, skupina, fallback, stav zámku — bez obsahu správ a mien),
voliteľne prístup k upozorneniam (zaznamená, ako systém notifikáciu zaradil: efektívna dôležitosť, kanál konverzácie,
potlačené efekty), dva testy o 10 s (ako správa / jednoduché) a „Uložiť a odoslať" (Stiahnuté + zdieľanie).

**D68 — Budíček pri žiadosti o overenie zariadenia (rozšírenie D62).** nginx zrkadlí
`PUT …/sendToDevice/m.key.verification.request/…` do novej služby `server/wake` (psst-wake, stdlib Python, profil
sygnal). Služba overí token cez `/whoami`, budí len zariadenia **toho istého používateľa** (overovanie vlastných
zariadení; cudzích ľudí nikdy), načíta jeho pushery cez Synapse admin API (token zostáva na serveri), vynechá
žiadajúce zariadenie a pošle cez Sygnal high-priority push s označením `!psst-verification:<doména>` len pusherom
psst Android; max. 1× za 20 s na používateľa; v logoch žiadne celé ID. Android (b24) pre takýto push nič nesťahuje ani
nesynchronizuje (inak by žiadosť mohol spotrebovať notifikačný klient) a ukáže „Žiadosť o overenie — otvorte psst"
(kanál „Overenie zariadenia", HIGH, platnosť 10 min); ťuknutie otvorí psst, ktorý po synchronizácii zobrazí obrazovku
„Verification requested". Overené na produkcii: zastavená appka v emulátore dostala notifikáciu 0,5 s po žiadosti
z webu, ťuknutie otvorilo overenie. iPhone (oficiálny Element X ani psst iOS) budíček nedostane — tam treba appku
otvoriť (web/desktop to teraz hovorí, D71). Staršie Android buildy (≤ b23) by takýto push zobrazili ako „nová správa"
(fallback) — aktualizácia na b24 to rieši.

**D69 — macOS: Developer ID podpis + notarizácia, dovtedy návod na stránke.** Certifikát Developer ID Application
nejde vytvoriť cez App Store Connect API (POST /v1/certificates → 403 „This operation can only be performed by the
Account Holder.", aj pre G2); vytvorí ho Account Holder GexPay SE z nášho CSR (`~/psst-keys/macos-devid/devid.csr`,
súkromný kľúč neopúšťa Mac). CI (`web-desktop.yml`) podpisuje a notarizuje automaticky, keď existujú secrets
`PSST_MAC_CERT_P12_BASE64` + `PSST_MAC_CERT_PASSWORD` (notarizácia existujúcim ASC kľúčom U4SWSW9CRM, overené, že
notarytool sa ním prihlási); bez nich build ostáva nepodpísaný (warning). Po každom publikovaní `macos-gatekeeper.yml`
stiahne DMG z app.macet.eu cez HTTPS s quarantine a spustí spctl/codesign/stapler. Stránka na stiahnutie zobrazuje
slovenský návod (Súkromie a bezpečnosť → Napriek tomu otvoriť), kým `latest.json` nemá `"signed": true` — to nastaví CI
len pre overený podpísaný build. Postup: `docs/build/macos-signing.md`, `scripts/desktop/macos-devid-secrets.sh`.

**D70 — Nové heslo pre člena z administrácie.** https://app.macet.eu/admin → pri členovi „Nastaviť nové heslo"
(potvrdenie, CSRF + Origin ako ostatné akcie). Náhodné dočasné heslo (4×4 znaky bez l/1/o/0/i, ≈ 79 bitov) sa nastaví
cez MAS admin API `set-password` a zobrazí adminovi **raz** s tlačidlom „Kopírovať" (len v pamäti session, nikdy
v URL, logu ani na disku). Audit log: `user_password_reset` (kto, kedy, komu — bez hesla). Nedá sa použiť na chránené,
admin, servisné, vlastné ani deaktivované účty. Relácie člena ostávajú (typicky zabudnuté heslo pri prihlásenom
telefóne — zachová si zariadenia aj kľúče); pri podozrení na zneužitie treba „Zablokovať". `members.sh password` ostáva
ako záloha cez SSH. Overené na produkcii: prihlásenie novým heslom prešlo, staré odmietnuté.

**D71 — Overenie „Použiť iné zariadenie": jasná výzva, odpočet a „Poslať znova".** Hlásenie: po prihlásení na Windows
sa žiadosť na iPhone (oficiálny Element X) prvýkrát neotvorila. Príčina (bez chyby v kóde): web/desktop pošle
nešifrovanú to-device `m.key.verification.request` všetkým vlastným cross-signed zariadeniam (okrem seba); to-device
správy sa nepushujú a iPhone ju spracuje až pri otvorenej appke. matrix-sdk-crypto 0.19.1: žiadosť platí 10 min
u odosielateľa (potom `m.timeout`), príjemca ignoruje žiadosť staršiu ako 10 min (alebo > 5 min v budúcnosti).
Element X iOS ďalší limit nemá — údaj „1 minúta" v D62 platí len pre obrazovku Element X Android (odpočet „Time limited
action"), nie pre samotnú žiadosť. Fork web/desktop: počas čakania výzva otvoriť psst/Element na druhom zariadení,
poznámka, že psst na Androide ukáže upozornenie (D68), inde nie, zostávajúci čas a „Poslať znova" (zruší aktuálnu,
pošle novú) aj po zrušení/vypršaní. Overené Playwrightom lokálne aj na produkcii. Podrobnosti:
`docs/verification-request-notes.md`.

## Upozornenia a hovory na všetkých platformách, nočný beh (2026-11-16/17, trinásta dávka)

Samsung A05 nebol pripojený (adb videl len emulátor); Android testovaný v emulátore Android 14.

**D72 — Android: obrazovka „Upozornenia a hovory".** Nastavenia → App settings → „Upozornenia a hovory" (aj z diagnostiky
a z pripomienky po zmeškanom hovore). Riadky = prepínače, ktoré vždy ukazujú skutočný stav (čítaný pri každom návrate
na obrazovku a po výsledku povolenia): upozornenia povolené (POST_NOTIFICATIONS + appka), vyskakovacie okno (kanál
Správy ≥ HIGH), zamknutá obrazovka (kanál nie je „tajný" + systémové `lock_screen_show_notifications`), hovory na celú
obrazovku (`canUseFullScreenIntent`), bez obmedzenia batérie, zvuk a vibrácie správ (kanál), zvonenie hovorov (kanál
zvonenia ≥ HIGH so zvukom), rozsvietiť obrazovku (D73), mikrofón, kamera. Zapnutie: runtime povolenie, inak presná
systémová stránka (bez NEW_TASK → „Späť" vedie do psst); po trvalom odmietnutí stránka appky. Viac položiek ide za
sebou (fronta, pokračuje po návrate). Tlačidlá: „Zapnúť všetko potrebné", „Poslať testovacie upozornenie" (rovnaký
tvar ako správa), „Otestovať zvonenie" (kanál zvonenia, opakovaný tón 8 s), „Diagnostika upozornení" (D67, podstránka).
Vypnutie: otvorí systémovú stránku (appka povolenie sama odobrať nemôže), okrem rozsvietenia (naša voľba).

**D73 — Android: rozsvietenie obrazovky pri novej správe.** One UI nerozsvieti displej pri upozornení appky. psst pri
zobrazení upozornenia správy (kategória msg, nie súhrn, nie tichá aktualizácia, kanál ≥ DEFAULT), keď je displej
vypnutý a filter Nerušiť = „všetko", získa na 3 s wake lock SCREEN_BRIGHT + ACQUIRE_CAUSES_WAKEUP. Android 14+ to
podmieňuje špeciálnym prístupom „Zapnúť obrazovku" (`android.permission.TURN_SCREEN_ON`, normal|appop; stránka
`android.settings.TURN_SCREEN_ON_SETTINGS` s `package:`), bez neho sa wake lock získa, ale displej ostane zhasnutý.
Predvolene zapnuté, ak je povolenie udelené; prepínač si ho vyžiada. Každé rozsvietenie (alebo dôvod, prečo nie) je
v zázname diagnostiky.

**D74 — Android: chýbajúce povolenia hneď po inštalácii a po aktualizácii.** Pôvodný sprievodca (D57/D61) bol reťaz
dialógov: krok sa označil ako „opýtaný" už pri zobrazení, dialóg sa dal zrušiť dotykom mimo / prekryť systémovým
dialógom (napr. povolenie upozornení) a statický príznak „dialóg sa zobrazuje" sa nulovať len v dismiss callbacku,
ktorý pri zničení aktivity nebeží. V emulátore sa krok „hovory na celú obrazovku" po aktualizácii b23→b24 zobrazil
(appop zamietnutý), na Samsungu podľa hlásenia nie — presnú príčinu bez telefónu potvrdiť nemožno, uvedené slabiny
ju vysvetľujú. Teraz: MainActivity.onResume otvorí obrazovku D72 so zvýraznenými chýbajúcimi položkami, ak chýba
niečo potrebné (upozornenia, vyskakovacie okno, zamknutá obrazovka, celá obrazovka, batéria) — raz za verziu (prvé
spustenie aj každá aktualizácia) a znova po hovore, ktorý nemohol zazvoniť na celú obrazovku; obrazovka si chýbajúce
položky hneď vyžiada jednu po druhej. Žiadny dialóg, ktorý by sa dal omylom zrušiť.

**D75 — Web a desktop: Nastavenia → „Upozornenia a hovory".** Nová karta v nastaveniach používateľa so skutočným
stavom: upozornenia (web `Notification.permission`; Windows register `PushNotifications\ToastEnabled` +
`Notifications\Settings\eu.macet.psst`; macOS `com.apple.ncprefs`, najlepší dostupný signál) spolu s nastaveniami
Element, zvuk správ, zvonenie (pravidlo `.m.rule.call`; podľa neho po novom zvoní aj Element Call), na desktope beh
v lište po zatvorení okna a spustenie po prihlásení, mikrofón a kamera; Windows Nerušiť (WNF + SHQueryUserNotificationState),
macOS Sústredenie bez Full Disk Access zistiť nejde — obrazovka to povie. Zapnutie si vyžiada povolenie alebo otvorí
systémovú stránku, viac žiadostí za sebou. Tlačidlá test upozornenia a test zvonenia (5 s). Pri prvom spustení
a po každej aktualizácii sa karta otvorí sama, ak chýbajú upozornenia — raz za verziu; značka verzie prežije aj
odhlásenie (b26 ju na macOS po opätovnom prihlásení otváral znova a dialóg prekryl prichádzajúci hovor — b27).

**D76 — Web Push pre psst web.** Pri zapnutých upozorneniach si web vytvorí push subscription (VAPID kľúč len na
serveri, `secrets/webpush/`, verejná časť `https://app.macet.eu/psst-push.json`) a pusher `eu.macet.psst.web`
(event_id_only). Synapse → Sygnal (pushkin webpush, `allowed_endpoints` len FCM/Mozilla/WNS/Apple) → service worker:
„psst — Nová správa" bez obsahu, jedno na miestnosť, klik otvorí miestnosť; ak je okno appky vpredu, worker nič
neukáže. psst-wake budí aj web („Žiadosť o overenie"). Pusher sa ruší pri odhlásení a pri vypnutí upozornení;
desktop pusher neregistruje. Prehliadač musí bežať; overené v Chrome, Firefox/Safari netestované. Zároveň nginx
v sieti psst má pevnú IP 172.30.0.250 (predtým .10, ktorú pri čistom štarte stihol zabrať iný kontajner) — D34 platí
s novou IP.

**D77 — iOS: „Upozornenia a hovory", audit v simulátore, TestFlight jedným skriptom.** Obrazovka v Nastaveniach so
skutočným stavom iOS (upozornenia, zvuk, zamknutá obrazovka, bannery, CallKit, mikrofón, kamera), žiadosti za sebou,
kde iOS nedovolí, jedna veta + nastavenia appky; test upozornenia a CallKit test hovoru; otvorí sa raz za verziu, ak
niečo chýba. Simulátor (run 43972090982): overenie zariadenia iOS↔web end-to-end, úprava, blokovanie, odpoveď,
reakcia, mazanie potvrdené partnerom. `scripts/ios/release-testflight.sh` (`--check`) v zdieľanom tíme len pridáva
(nič nemaže); chýba iba záznam appky v App Store Connect od Account Holdera.

**D78 — macOS: cesta Developer ID overená suchým behom.** `macos-signing-dryrun.yml` spustil produkčné kroky
macOS jobu s jednorazovým certifikátom „Developer ID Application: PSST CI Test (MHV67VMY8T)": import, kontrola
identity, podpis appky (hardened runtime) aj DMG a `codesign --verify` prešli; `spctl` odmietol podľa očakávania
(chýba dôvera Apple a notarizácia). Po vložení `PSST_MAC_CERT_*` netreba v CI nič meniť; testovacie secrets zmazané,
do `PSST_MAC_CERT_*` sa nikdy nesmú dať testovacie hodnoty.

**D79 — Upstream obmedzenia z auditu: čo sa doplnilo a čo nie.**
- **Web — upozornenia pri karte na pozadí / zatvorenej, upozornenie na žiadosť o overenie:** doplnené Web Pushom (D76),
  ohraničená zmena (service worker + pusher + Sygnal webpush), otestované v Chrome na produkcii.
- **Android — vyhľadávanie v správach (šifrované aj kanály):** Element X v26.11 má vyhľadávanie rozpracované (feature
  flag `MessageSearch`, upstream `isFinished = false`; v našom builde je zapnuté). V teste b27 sa lokálny index (tantivy)
  vytvoril, ale vyhľadávanie vrátilo 0 výsledkov ani pre správy odoslané z telefónu. Chyba je v nedokončenej upstream
  funkcii (Rust SDK search service + UI), nie v našom forku. Vlastná oprava = zásah do matrix-rust-sdk a vlastný build
  natívnej knižnice: odhad 1–2 týždne, vysoké riziko (šifrovaný index, migrácie). Nerobené; počkať na upstream
  (funkcia je v aktívnom vývoji). Obchádzka: vyhľadávanie na desktope (Seshat) a na webe v nešifrovaných miestnostiach.
  **→ Vyriešené v D80 (dávka 14):** príčina nebola v nedokončenej funkcii, ale v analyzátore; malá záplata Rust SDK
  bez zmeny FFI + doplnky vo forku.
- **Android — zdieľanie obrazovky v hovore:** Element Call beží v Android WebView, ktorý `getDisplayMedia` nepodporuje.
  Riešenie = natívny MediaProjection + foreground service + most do LiveKit v Element Call (zmeny vo forku Element X aj
  Element Call). Odhad 2–3 týždne, vysoké riziko (Android 14 obmedzenia projekcie, údržba dvoch forkov). Nerobené.
- **Android — overenie zariadenia QR kódom:** FFI `SessionVerificationController` v26.11 vie len SAS (emoji); QR
  overenie by vyžadovalo nové FFI v matrix-rust-sdk + UI (kamera, zobrazenie QR). Odhad 1–2 týždne, stredné riziko.
  Nerobené; emoji overenie funguje a je rovnako bezpečné.
- **Web — vyhľadávanie v šifrovaných miestnostiach:** Element Web nemá lokálny index (Seshat je natívny modul len pre
  desktop). Riešenie = index v prehliadači (IndexedDB + vlastný indexer) s rizikom úniku obsahu do úložiska
  prehliadača. Odhad 3+ týždne, vysoké riziko. Nerobené; obchádzka: desktop appka.

## Android: vyhľadávanie v správach (2026-11-17, štrnásta dávka)

**D80 — Dokončené upstreamové vyhľadávanie, nie vlastný index.** Element X v26.11 + matrix-rust-sdk už majú celý
mechanizmus: šifrovaný tantivy index na miestnosť v telefóne (kľúč relácie), indexovanie z event cache (nové, odoslané,
upravené, zmazané správy), dopĺňanie histórie (`run_search_backfill`, ~13 týždňov), globálne hľadanie a otvorenie
správy. Prázdne výsledky v D79 neboli chyba indexu, ale analyzátora: predvolený tokenizér len delí slová a mení na malé
písmená a parser hľadá celé slová — „cislo“ nikdy nenájde „číslo“, „ob“ nenájde „obed“ (overené na b29 s 930 správami).
Diakritiku ani začiatok slova nevie Kotlin obísť (regex aj prefix sú v parseri vypnuté), preto:
- **Malá záplata Rust SDK** (`scripts/android/rust-sdk/psst-search.patch`, 2 súbory v `matrix-sdk-search`): tokenizér
  tela správy `psst_folded` = predvolený + `AsciiFoldingFilter` (aj pre dopyt), každé slovo dopytu = prefix
  (`set_field_fuzzy(prefix, vzdialenosť 0)`); vlastný unit test. **FFI sa nemení** — workflow
  `android-rust-sdk.yml` postaví len `libmatrix_sdk_ffi.so` (arm64, armv7, x86_64) z commitu oficiálneho vydania,
  overí, že vygenerované Kotlin väzby sú bajt po bajte zhodné s oficiálnym sources jar, a vymení `.so` v
  **oficiálnom** AAR. Výsledok je GitHub release `android-rust-sdk-26.11.05-psst1` (AAR + SHA-256); `android.yml` ho
  stiahne podľa `libraries/rustsdk/psst-rust-sdk.properties` vo forku, overí hash a skontroluje, že APK obsahuje
  presne tieto `.so`. Prečo nie vlastný build celého SDK: menej času v CI (~15 min), žiadna zmena Kotlin väzieb,
  pri aktualizácii stačí zmeniť pin (docs/android-search.md).
- **Fork** (všetko označené `PSST (D80)`): dopyt sa delí na slová rovnako ako index (`PsstSearchQuery.kt`, každé
  slovo povinné); starý index (bez značky `psst-folded-v1`) sa raz zmaže a SDK ho postaví znova z uložených udalostí
  a histórie; história sa indexuje aj počas používania appky (upstream len pri otvorenom hľadaní alebo na nabíjačke
  cez Wi-Fi) — `FOREGROUND` stratégia, zastaví sa na pozadí; úryvok so zvýraznením; riadok
  „Staršie správy sa ešte indexujú“; nová obrazovka „Hľadať v konverzácii“ (lupa v hlavičke konverzácie aj Detail →
  Hľadať v správach) nad upstream `createMessageSearch(roomId)`.
- **Záloha kľúčov naraz (`ONE_SHOT`).** Upstream sťahuje kľúč zo zálohy len po chybe dešifrovania v časovej osi.
  Preto po novom prihlásení ostala história stiahnutá dopĺňaním zašifrovaná a nevyhľadateľná: test našiel 38 z 56,
  zvyšok až po prelistovaní konverzácií. psst stiahne celú zálohu raz po zadaní kľúča na obnovenie; redecryptor potom
  správy dešifruje a zaindexuje. Rizikom je kľúč, ktorý sa do zálohy dostane až neskôr (zriedkavé); pri účtoch psst je
  sťahovanie celej zálohy malé.
- **Šetrenie batérie.** Jeden prechod históriou znovu číta celú uloženú históriu (~10 s CPU na ~930 správ v emulátore).
  psst ho spustí najviac raz za deň na zariadenie a aj upstreamové spustenie pri otvorení hľadania podmieňuje tým
  istým pravidlom. Nové správy sa indexujú priebežne pri prijatí.
- **Obmedzenia:** história ~3 mesiace (upstream limit backfillu); indexuje sa len dešifrovaná správa; predpona len
  pre jednotlivé slová; hľadanie v miestnosti filtruje globálny prúd výsledkov (pri psst počte miestností dosť rýchle).

## Android: overenie zariadenia QR kódom (2026-11-17, pätnásta dávka)

**D81 — Štandardné Matrix QR overenie: Rust FFI rozšírené, obrazovky doplnené.** Rust crypto aj `matrix-sdk` majú QR
overenie (`m.qr_code.show.v1` / `m.qr_code.scan.v1` / `m.reciprocate.v1`) hotové; chýbalo vo FFI pre Kotlin (len SAS,
feature `qrcode` vypnutý) a v obrazovkách Element X. Riešenie (podrobne docs/android-qr-verification.md):
- **Záplata FFI** `scripts/android/rust-sdk/psst-qr-verification.patch` — len doplnky (QR delegát, `qr_options`,
  `generate_qr_code`, `scan_qr_code`, `confirm_qr_scanned`), žiadosti/prijatie ponúkajú SAS + QR ako Element Web,
  emoji ostáva možné aj po zobrazení QR. Keďže sa menia Kotlin väzby, AAR sa už nestavia výmenou `.so`, ale
  oficiálnym projektom `matrix-rust-components-kotlin` (rovnaký tag); CI zastaví vydanie, ak by sa väzby líšili mimo
  `matrix_sdk_ffi.kt`. Spoločné vydanie s D80: `android-rust-sdk-26.11.05-psst3`.
- **Obrazovky:** po prijatí žiadosti sa podľa schopností druhej strany ukáže náš QR kód, „Naskenovať QR kód“ a vždy
  „Porovnať emoji“; ak druhá strana pozná len emoji (Element X iOS), spustí sa rovno emoji. Kamera sa pýta až pri
  skenovaní; chybové hlášky pre cudzí/neplatný kód, kód iného overenia (nezhoda kľúčov), vypršanie, zrušenie druhou
  stranou, nezhodu emoji. SK/EN.
- **Upstream chyba opravená:** nové neoverené zariadenie (obrazovka „Potvrďte, že ste to vy“) zahadzovalo žiadosť o
  overenie začatú z už overeného zariadenia (čakalo na domovskú obrazovku). Žiadosť sa teraz zobrazí aj nad FTUE a po
  overení FTUE pokračuje.
- **Prihlásenie QR kódom (MSC4108) nezmenené** a otestované (sken QR z webu → kód → MAS → prihlásený a overený).
- **Obmedzenia:** Element Web/Desktop nevedia skenovať (bez kamery), s nimi vždy skenuje telefón. Element X nemá
  vstup „overiť iné moje zariadenie“ — overenie medzi dvoma telefónmi začína nový telefón (alebo web/desktop).

## Prezentačná stránka psst.macet.eu (2026-11-17, šestnásta dávka)

**D82 — Statická prezentačná stránka na `psst.macet.eu`, bez cudzích zdrojov.** `pst.macet.eu` smeruje na cudzí server
(195.181.248.25), `psst.macet.eu` na náš (204.168.160.131) → použitá `psst.macet.eu`.
- **Zdroj** `server/www/`: texty SK/EN v `build.py` (generuje `sk/`, `en/`, koreň a `404.html`), CSS, `lang.js`,
  písmo Inter (OFL, rovnaké súbory ako v Element Call), logo, ikony. Žiadne cudzie písma/skripty/analytika/cookies;
  CSP `default-src 'none'` + len `'self'` (overené: žiadna požiadavka mimo domény, žiadne chyby CSP).
- **Jazyk:** koreň `/` presmeruje podľa uloženej voľby (localStorage `psst-lang`), inak podľa jazyka prehliadača
  (sk/cs → SK, inak EN); bez JS ostanú odkazy Slovenčina/English. Prepínač v hlavičke voľbu uloží. Samostatné URL
  `/sk/` a `/en/` s `hreflang`, `canonical`, OG/Twitter náhľadom (`og-sk.png`, `og-en.png`) pre každý jazyk.
- **Texty pravdivé:** obsah šifrovaný medzi zariadeniami, server ho neprečíta; sekcia „Čo server vidí a čo nie“
  (kto s kým a kedy, názvy a členovia skupín, pripojenie; notifikácie doručuje Google/Apple bez obsahu). Žiadna
  anonymita, „100 %“ ani superlatívy. Prístup len na pozvánku, bez formulára/kontaktu. Pätička len
  „Powered by GG & TT“. Odkaz na zdrojový kód (AGPL) je na stránke `/download` (pätička) a v appkách, nie tu.
- **Snímky** zo skutočnej appky (web + Android emulátor) s testovacími účtami qa-* a vymyslenými menami/správami
  (Eva, Tomáš, Mária); účty a miestnosti boli po nasadení zmazané.
- **Nasadenie bez výpadku:** vlastný certifikát `psst-web` (zdieľaný `psst` pre app/chat/call/push sa nemení),
  obnovuje ho existujúci kontajner certbot. Obsah sa kopíruje do už pripojeného `/srv/app-default/www` — nový
  bind mount by vyžadoval znovuvytvorenie kontajnera nginx (výpadok všetkých služieb vrátane TURN). Vhost
  `templates/nginx/www.conf` sa zapne až s certifikátom; `WEB_DOMAIN` v `.env` je voliteľné. `deploy.sh` odteraz
  pri zmene konfigurácie nginx robí `nginx -t` + graceful reload namiesto reštartu a reštartuje admin len pri zmene
  jeho tajomstiev (predtým každé nasadenie krátko prerušilo /admin). Overené sondou počas nasadenia: 954 požiadaviek
  na app/chat/call/push/download bez chyby, žiadny kontajner nebol znovu vytvorený.
- **Indexovanie:** `psst.macet.eu` indexovateľná (robots + sitemap). `app.macet.eu/robots.txt` povolí len
  `/download/` a právne texty, web app (prihlasovacia stránka) a `/admin` majú `X-Robots-Tag: noindex, nofollow`,
  rovnako prihlásenie MAS na `chat.macet.eu/auth/`; `chat.macet.eu/robots.txt` zakazuje všetko. Predtým
  `app…/robots.txt` vracal HTML web appky.
- **Healthcheck:** obe jazykové verzie + platnosť certifikátu `psst-web`.

## Android: Google Play Protect blokoval inštaláciu (2026-11-17, šestnásta dávka)

**D83 — Žiadne SMS, notification listener ani accessibility v manifeste; kontrola v CI.** Samsung A05 (Android 14)
zablokoval inštaláciu b37 zo stránky /download („App blocked to protect your device“); b24 prešla. Play Protect
(rozšírená ochrana pred podvodmi) blokuje aplikácie nainštalované z prehliadača, správ alebo správcu súborov, ktoré
deklarujú `RECEIVE_SMS`, `READ_SMS`, službu notification listener alebo accessibility.
- **Príčina:** vlastný kód psst — `PsstNotificationListener` (služba s `BIND_NOTIFICATION_LISTENER_SERVICE`), voliteľná
  časť diagnostiky upozornení (D67), pridaná vo forku 2026-11-16 (`7df57a358`). Prvý build s ňou je **b25** (prvý
  úspešný b27). V b24 nebola. SMS ani accessibility nie sú nikde (náš kód, upstream ani knižnice).
  `REQUEST_INSTALL_PACKAGES` je upstream (otvorenie APK prílohy), bola už v b24 a nie je na zozname → ostáva.
- **Zmena:** služba odstránená. Diagnostika namiesto „ranking“ z listenera vypíše efektívny kanál každého aktívneho
  upozornenia vrátane kanála konverzácie (`getNotificationChannel(kanál, shortcutId)`). Stratené: per-upozornenie
  `suppressed`/`intercepted` (DND sa ďalej zapisuje pri každom upozornení). Žiadna funkcia pre používateľa nechýba.
- **Názov v dialógu:** Play Protect ukázal `io.element.android.x.ElementXApplication`. Štítok aplikácie bol
  `@string/app_name` (správne „psst“), ale dialógy, ktoré čítajú APK pred inštaláciou bez zdrojov, padnú v
  `loadLabel()` na `android:name`. Štítok je teraz doslovný `android:label="psst"` (rovnaký vo všetkých jazykoch).
- **Kontrola:** `scripts/android/check-manifest.py` číta zlúčený manifest vo vydanom APK (aapt2) aj AAB (protobuf
  manifesty všetkých modulov) a zlyhá pri ktorejkoľvek zo štyroch položiek alebo nedoslovnom štítku. Beží v CI
  (`android.yml`, oba joby) a v `sign-release.sh` pred podpisom. Na b42 zlyhá, na b43 prejde.
- **Reprodukcia:** emulátor Android 14 s Google Play (bez Google účtu), overovanie Play Protect zapnuté aj pre ADB:
  b42 aj b43 → `VerifyApps … response=0` (povolené). Blok sa **nezopakoval** — rozšírená ochrana platí len v
  niektorých krajinách a pre inštalácie z prehliadača/správ/súborov; Chrome v emulátore na tomto Macu nevykresľoval
  stránky. Rozhodujúca je preto kontrola manifestu.
- **Stránka /download:** postup pre hlásenia pri inštalácii (prehliadač „súbor môže poškodiť zariadenie“, neznáme
  zdroje, Play Protect sken / odoslanie na kontrolu, Samsung Automatické blokovanie, čo robiť pri „App blocked“), SK + EN.

## Android: „vyhľadávanie nefunguje“ v b42/b43 (2026-11-18, sedemnásta dávka)

**D84 — Vyhľadávanie sa nepokazilo. Chyba bola v teste a v zavádzajúcej hláške upstreamu. Pred vydaním odteraz beží
automatická kontrola hľadania.** Dávka 16 hlásila, že b42 aj b43 nenájdu nič, ani práve prijatú správu.
- **Overenie po buildoch:** b38 až b41 som stiahol z CI (artefakty) a podpísal len na test. Na jednom účte som
  postupne aktualizoval b37 → b38 → … → b43. Každý build našiel staré správy aj správu prijatú hneď po aktualizácii.
  Nájdu sa aj po čistej inštalácii b43, po novom prihlásení s kľúčom na obnovenie a po resete identity.
  **Prvý pokazený build neexistuje.** Rust knižnica (psst2/psst3 s QR) obsahuje záplatu hľadania (`psst_folded`
  v `.so` b37 aj b42) a Kotlin zmeny QR behu sa hľadania nedotýkajú.
- **Skutočná príčina hlásenia:** test v dávke 16 napísal slovo a čítal obrazovku bez prepnutia na kartu
  **Správy**. Obrazovka hľadania sa otvára na karte **Konverzácie**, ktorá hľadá len názvy konverzácií. Upstream
  (Element X) pri prázdnom výsledku ukazuje na oboch kartách hlášku pre správy: „No results in the last 3 months –
  There are no results for “…” in your recent messages“. Overené na b43: karta Konverzácie ukáže presne texty
  z dávky 16 (vrátane poradia prvkov), karta Správy výsledky. QR beh (dávka 15) prepol na Správy a výsledok 5/5 bol
  správny.
- **Oprava v appke (b44):**
  - karta Konverzácie má vlastný prázdny stav „Žiadna konverzácia s týmto názvom – Slová môžu byť vo vašich
    správach“ s tlačidlom **Hľadať v správach**;
  - obrazovka hľadania je po slovensky (Localazy pre ňu SK nemá, texty sú v `psst_search_strings.xml`).
  Prečo nie automatické prepnutie na Správy: zoznam konverzácií hneď po zmene dopytu najprv vráti medzistav a
  prepnutie by preskakovalo kartu aj pri hľadaní názvu. Tlačidlo je jednoznačné.
- **Oprava testov:** `scripts/android/search_ui.py` vždy prepne na Správy. Počet uzná len vtedy, keď vidí hlavičku
  „Z vašich správ“ alebo prázdny stav pre správy. Výsledky prejde posúvaním a pred aj po dopyte sa vráti na zoznam
  konverzácií, takže sa dopyty nespájajú.
- **Kontrola pred vydaním:** `scripts/android/search-gate.sh` beží v `sign-release.sh` hneď po kontrole manifestu.
  Ak zlyhá, build sa nepodpíše ani nenahrá na /download. Postup:
  - čistá inštalácia vydávaného x86_64 APK (podpísaného jednorazovým kľúčom) v emulátore Android 14;
  - nový účet `qa-sg…`, ktorému partner cez nio s E2EE pošle 8 známych správ do šifrovanej miestnosti;
  - dopyty bez diakritiky a začiatkom slova (`cislo` 3, `stastn` 2, `ob` 2, `zlty kon` 1, `dvanast` 2) a slovo,
    ktoré tam nie je (0);
  - po reštarte appky prijatá správa (1) a nový súčet pre `cislo` (4).
  Očakávané počty počíta `search_check.py` z textov správ podľa pravidiel indexu. Účty a miestnosť sa zmažú aj pri
  chybe. Kontrola potrebuje Mac s emulátorom, ssh `psst` a test venv. V GitHub Actions nebeží, lebo by
  potrebovala prístup na produkčný server na zakladanie účtov.

## Presun na finálnu doménu psst.pro (2026-11-19, osemnásta dávka)

**D85 — psst beží na psst.pro, založený načisto. Staré adresy na macet.eu sú vypnuté.**
- **Adresy (natrvalo):**
  - Matrix `server_name` je **psst.pro**, ID majú tvar `@meno:psst.pro`;
  - homeserver a prihlasovanie (MAS na `/auth/`) bežia na **chat.psst.pro**;
  - web, `/download` a `/admin` sú na **app.psst.pro**;
  - hovory (Element Call) a TURN/TLS na 443 sú na **call.psst.pro**;
  - úvodná stránka a `.well-known/matrix/{client,server}` sú na **psst.pro**, `www.psst.pro` presmeruje na psst.pro;
  - bývalá doména `push.` (ntfy) sa už nezakladá.
- **Prečo server_name ≠ homeserver:** ID sú krátke (`@geo:psst.pro`) a na psst.pro je úvodná stránka.
  - Klienti nájdu homeserver cez `/.well-known/matrix/client`.
  - `m.server` ukazuje na `chat.psst.pro:8448`. Port 8448 je zvonka zatvorený (UFW, nepublikovaný), takže
    federácia nefunguje.
  - V Docker sieti tú istú cestu používa lk-jwt-service na overenie OpenID tokenov hovorov: psst.pro → .well-known
    → chat.psst.pro:8448 → interný vhost so samotným `openid/userinfo`. Oba názvy sú v sieti alias nginx.
- **Certifikát:** jeden Let's Encrypt certifikát (`psst`) pre všetkých päť názvov, s automatickou obnovou
  (kontajner certbot). Samostatný certifikát pre úvodnú stránku (D82) už netreba.
  - Registrácia v LE je **bez e-mailu** (`deploy.sh … none`). LE expiračné e-maily aj tak už neposiela a
    `healthcheck.sh` stráži platnosť.
  - Kontakt prevádzkovateľa na stránkach Podmienky a Súkromie je **@geo:psst.pro** (správa v psst). Predtým tam bol
    e-mail na starej doméne a reťazec „macet.eu“ nesmie ostať.
- **Neznáme názvy nedostanú nič:** nginx na 443 odmietne TLS handshake pre neznámy SNI (`ssl_reject_handshake`) a
  na :80 vráti 444 (bez presmerovania). Bývalé názvy, ktorých DNS ešte ukazuje na server, tak nedostanú obsah psst
  ani certifikát.
- **Načisto:** nová databáza, nový podpisový kľúč Synapse a nové tajomstvá (MAS kľúče, VAPID, LiveKit, TURN, DB,
  admin). Účty, správy, miestnosti, pozvánky ani relácie sa nepreniesli.
  - Prenesené sú len kľúče, ktoré nesúvisia s doménou: FCM service account, APNs kľúč, verejný kľúč na nahrávanie
    na `/download` a heslová fráza záloh.
  - Heslová fráza ostala rovnaká, aby otvorila novú aj poslednú zálohu starého stavu.
- **Posledná záloha starého stavu:** `/opt/psst/archive-macet-final/` na serveri, mimo rotácie.
  - Je to šifrovaný archív + `.sha256`, `backup.pass` a `README.txt` (root, 700/600).
  - Overené: SHA-256 sedí, archív sa dešifruje a rozbalí, `pg_restore --list` prečíta obe databázy (177 a 34
    tabuliek s dátami), podpisový kľúč aj médiá (749 súborov) sú v ňom.
  - Ponechať do 2026-12-19, potom ho zmazať ručne (príkaz je v README).
- **Identifikátory sa nemenia:**
  - balík a bundle `eu.macet.psst` (+ `.nse`, `.shareextension`), App Group `group.eu.macet.psst`;
  - pusher app_id `eu.macet.psst*`, keystore, Firebase projekt, APNs kľúč.
  - Zmenila sa len **URL schéma OAuth callbacku** desktopu, Androidu a iOS: `eu.macet.app` → `pro.psst.app`
    (reverse-DNS `app.psst.pro`, client_uri). Je to adresa, nie identifikátor appky.
- **Android:** povolený je jediný account provider `Managed(serverName = psst.pro, baseUrl = https://chat.psst.pro,
  canUseServerName = false)`.
  - Tlačidlo hovorí „Sign in to psst.pro“ a appka sa pripája priamo na homeserver bez .well-known.
  - QR prihlásenie z webu nesie URL homeservera, takže sa zhoduje.
- **Aktualizácia zo starej appky:**
  - **Android:** `AppMigration11` pri aktualizácii zmaže lokálne každú reláciu, ktorej ID nie je `@…:psst.pro`.
    Zmaže záznam, súbory relácie a naplánované úlohy, k starému serveru sa nepripája. Appka sa otvorí na
    prihlásení nového servera.
  - **Web a desktop:** `restoreSessionFromStorage` zahodí uloženú reláciu pre iný homeserver, než má build v
    konfigurácii (vlastné servery sú vypnuté), a ukáže prihlásenie.
  - Staré buildy (Android b44, desktop b27) o novej verzii samy nevedia, lebo kontrolujú adresu na starej doméne,
    ktorá už neodpovedá. Členov treba upozorniť priamo; odkaz je https://app.psst.pro/download/.

## macOS Developer ID, iOS TestFlight, podklady pre Google Play (2026-11-19, devätnásta dávka)

**D86 — macOS je podpísaný a notarizovaný, iOS b1 je v TestFlighte, podklady pre Play sú v `play-listing/`.**

**macOS:**
- Certifikát `developerID_application.cer` patrí ku kľúču `devid.key` (zhodný verejný kľúč). Je to Developer ID
  Application (OID 1.2.840.113635.100.6.1.13), subjekt „GexPay, SE (MHV67VMY8T)“, platný do 2027-12-19.
- `macos-devid-secrets.sh` vytvoril p12 a nastavil šifrované tajomstvá `PSST_MAC_CERT_*`. Oprava v skripte:
  kontrola tajomstiev cez `gh secret list | grep -q` padala pod `pipefail` na SIGPIPE, teraz sa zoznam načíta
  najprv do premennej.
- Prvý podpísaný build je **b31**.
  - Gatekeeper na čistom runneri v CI (7/7) aj lokálne na stiahnutom DMG s karanténou: `accepted, source=Notarized
    Developer ID`, `stapler validate` OK pre DMG aj appku, hardened runtime.
  - Stránka /download sama zahodila návod „Napriek tomu otvoriť“ (`signed: true` v latest.json).
- macOS joby na GitHube dvakrát nedostali runner do 15 minút (runnery práve vyťažoval iOS archív). Pomohol
  `gh run rerun --failed`, build číslo ostalo b31.
- **Kľúčenka pri aktualizácii z nepodpísanej verzie** (z kódu a zo správania macOS, naostro neoverené, aby sa
  nemenila skutočná položka „psst Safe Storage“ v kľúčenke na tomto Macu):
  - položku „psst Safe Storage“ vytvorila ad-hoc podpísaná verzia a jej ACL dôveruje len tomuto podpisu;
  - podpísaná verzia má iný podpis, preto macOS **raz** ukáže dialóg „psst chce použiť vaše dôverné údaje
    uložené v ‚psst Safe Storage‘ v kľúčenke“. Po zadaní hesla a **Vždy povoliť** všetko funguje a ďalšie
    podpísané verzie sa už nepýtajú (požiadavka na podpis = Team ID);
  - pri **Zamietnuť** upstream kód tajomstvo nezahodí (`SafeStorageDecryptionError`), reláciu však nevie
    obnoviť a ukáže chybu obnovenia relácie. Po novom spustení a povolení v kľúčenke sa obnoví bez straty
    správ.

**iOS:**
- `release-testflight.sh` nájde appku podľa bundle ID (`eu.macet.psst`), názov v App Store Connect („psst secure
  chat“) mu nevadí. Názov na ploche ostáva `psst` (`CFBundleDisplayName`).
- **Build b1:**
  - spracovanie Apple: VALID za ~4 min;
  - interná skupina „psst“ s testerom Geo M;
  - export compliance: `ITSAppUsesNonExemptEncryption = false` (výnimka, štandardné algoritmy);
  - entitlement `aps-environment: production`, applinks `app.psst.pro`, NSE v App Group `group.eu.macet.psst`.
- **APNs:** Release build registruje pusher `eu.macet.psst.ios.prod`. Sygnal ho má ako APNs `production`, topic
  `eu.macet.psst`; NSE dostáva ten istý push (mutable-content), samostatný topic nemá. Skúšobný push s vymysleným
  tokenom: Apple odpovedalo `BadDeviceToken` (nie `InvalidProviderToken`), takže kľúč, tím a produkčné prostredie
  sú prijaté.

**Google Play** (len podklady, do konzoly nič):
- `play-listing/` obsahuje:
  - texty EN/SK; tvrdenia sú overené, bez sľubu anonymity a s výslovným „psst vás nerobí anonymnými“;
  - ikonu 512 (RGBA) a feature grafiku 1024×500;
  - 5 snímok z emulátora (vymyslené osoby, správy z overených webových relácií, aby pri nich nebol varovný
    otáznik).
- `FACTS.md` obsahuje overené fakty s dôkazmi z AAB b47.
- **Zistené, neimplementované:**
  - pre Play treba odstrániť alebo zdôvodniť `REQUEST_INSTALL_PACKAGES`, polohu (funkcia je bez mapového kľúča
    skrytá) a `REQUEST_IGNORE_BATTERY_OPTIMIZATIONS`; vyhlásiť full-screen intent a typy služieb v popredí;
  - chýba verejná stránka s postupom zmazania účtu (pre pole „Delete account URL“);
  - nahlásenia obsahu sa nezobrazujú na admin stránke.
- **Zmazanie účtu:** v appke cez Nastavenia → Manage account & devices → MAS → Delete account, na webe
  chat.psst.pro/auth/account. Overené naostro: deaktivácia v MAS aj Synapse + `erased_users`.
- **Play App Signing:** nahrať **existujúci** kľúč cez PEPK (postup v FACTS.md, nespustené), aby verzia z Play a
  z /download mali rovnaký podpis a fungovali App Links.

**D87 — psst pripravený na Google Play a App Store: prevádzkovateľ, verejné právne stránky, povolenia, nahlásenia.**

**Prevádzkovateľ a kontakt:** všade MACET, s.r.o., IČO 35953781, Slovenská republika; kontakt `psst@psst.pro`
(bez ulice, telefónu a mena osoby). Úvodná stránka psst.pro ostáva bez mena prevádzkovateľa, pod „Powered by GT“
má len dva malé odkazy Súkromie / Podmienky. Let's Encrypt účet má kontaktný e-mail `psst@psst.pro`
(`certbot update_account`, `deploy.sh` ho nastaví aj pri existujúcom certifikáte).

**Právne stránky na psst.pro** (`server/www/legal.py` → `build.py`; jedna URL = SK aj EN na jednej stránke, aby
jeden odkaz stačil v obchodoch aj v appkách):
- `/privacy` „Zásady ochrany súkromia / Privacy Policy“, `/terms`, `/delete-account`, `/support` (Support URL pre
  App Store). Obsah podľa `play-listing/FACTS.md`: čo je E2EE a čo server vidí (aj reakcie, verejné kanály),
  server v EÚ (Hetzner, Helsinki), push cez Google FCM / Apple APNs bez obsahu, IP 28 dní, zálohy 7/4/6 → zo záloh
  zmizne najneskôr do 6 mesiacov, práva GDPR a ÚOOÚ SR, 18+, len na pozvánku, žiadna anonymita.
- Staré `app.psst.pro/{privacy,terms}.html` → 301 na psst.pro. **OAuth metadáta klientov** (web `oidc_metadata`,
  Android/iOS `BuildTimeConfig`/`AppSettings`) ostávajú na `app.psst.pro/*.html`: MAS politika registrácie
  klienta vyžaduje tos/policy URI na hostiteľovi `client_uri` (app.psst.pro); presmerovanie ich dovedie na
  psst.pro. Odkazy, ktoré vidí používateľ (O aplikácii, Help & About, pätička), idú priamo na psst.pro.
- Šablóny `templates/app/legal/` a voľby `--contact/--hosting` sa už nepoužívajú (voľby sa prijmú a ignorujú).

**Android povolenia (b51):**
- `REQUEST_INSTALL_PACKAGES` odstránené (príloha .apk ide do systému ako iný súbor; aktualizácia psst cez
  prehliadač).
- Poloha odstránená úplne: povolenia, služba `LiveLocationSharingService`, čítanie polohy (`createLocationProvider`
  vracia „povolenie zamietnuté“). Funkcia bola skrytá (bez mapového kľúča).
- `REQUEST_IGNORE_BATTERY_OPTIMIZATIONS` **odstránené**: Android dokumentácia, na ktorú odkazuje Play politika
  Device and Network Abuse, uvádza pre „Instant messaging, chat, or calling app“, ktorá FCM používa, „Not
  Acceptable“ (developer.android.com/training/monitoring-device-state/doze-standby#exemption-cases). Krok
  „Bez obmedzenia batérie“ zobrazí návod (Batéria → Bez obmedzení) a otvorí systémovú stránku appky; upstream
  banner otvára systémový zoznam optimalizácie.
- `app/src/main/AndroidManifest.xml` ich odstraňuje aj z knižníc (`tools:node="remove"`), `check-manifest.py`
  zlyhá, ak sa vráti ktorékoľvek z nich alebo AD_ID (CI aj pred podpisom).
- O aplikácii (Android aj iOS): Zmazanie účtu → psst.pro/delete-account, Kontakt → mailto:psst@psst.pro.

**Nahlásenia na /admin:** sekcia Nahlásenia číta Synapse `event_reports`, `room_reports`, `user_reports` cez
read-only rolu `psst_admin_ro` (stĺpcové práva len na metadáta: odosielateľ, miestnosť, čas, typ, názov
miestnosti; k obsahu udalostí prístup nemá). Stav vybavené/nevybavené a posledná akcia sú v `notes.sqlite` admina.
Akcie: Zablokovať (MAS lock + Synapse locked; nie chránené účty a admini), Zmazať správu (Synapse admin
`user/<odosielateľ>/redact` s `before_ts = after_ts = čas správy`, `limit 1`; pri nejednoznačnom čase sa nič
nezmaže), Zmazať miestnosť (purge), Zmazať správy člena (redakcia vo všetkých jeho miestnostiach). Dôvod redakcie
„Odstránené správcom psst po nahlásení“. Všetko do `audit.log`. Klienti vedia nahlásiť správu a miestnosť
(iOS miestnosť len pri skupinách, nie pri DM); nahlásenie používateľa majú len cez API → stránky to tak aj píšu.

**Účty pre kontrolórov:** `review` a `review-partner` (silné heslá, nie admin, nedeaktivujú sa), šifrovaná DM
a skupina „Weekend trip“ zo zálohovaných webových relácií; údaje + kľúče na obnovenie + anglický návod v
`~/proj/psst-review.txt` (600). V repozitári len návod bez hesla (`appstore-listing/APP-REVIEW-NOTES.txt`).

**Overenie D87:**
- **Android b51**, emulátor Android 15:
  - inštalácia cez prihlásený b47 (b47 aj sám ponúkol b51);
  - správa pri zhasnutom displeji: displej sa rozsvietil, `notification_alert` s vibráciou a zvukom;
  - hovor na celú obrazovku cez zamknutý displej (`IncomingCallActivity`);
  - hovor na pozadí: `CallForegroundService` typu microphone, médiá tečú;
  - QR overenie (sken QR z webu) a QR prihlásenie (kód 2 číslice + MAS);
  - search-gate PASS;
  - nahlásenie správy aj miestnosti;
  - O aplikácii;
  - krok batérie: návod → App info → Allow background usage → Unrestricted → psst vo `deviceidle whitelist`.
- **Videá pre Play** sú nahraté cez `adb emu screenrecord` (zachytí aj zamknutý displej, `screenrecord` v zariadení
  pri zhasnutom displeji nenahrá nič).
- **iOS** (CI `ios-store.yml`, XCUITest `PsstStoreTests`):
  - snímky App Store v natívnom rozlíšení na 3 simulátoroch, história obnovená kľúčom na obnovenie;
  - Report room funguje, odkazy v O aplikácii sú;
  - „Report content“ v menu správy sa otvára.
- **Web:**
  - nahlásenie správy a miestnosti;
  - akcie admina: zmazanie len nahlásenej udalosti (overené v DB), purge miestnosti, zablokovanie, vybavené/znova;
  - Help & About má odkazy a kontakt.
- **Testovacie nástroje:**
  - `search-gate.sh` a `emulator-test.sh` poznajú nový dialóg batérie;
  - `search-gate.sh` vyplní formulár MAS podľa polohy, keď Chrome nesprístupní web v strome prístupnosti;
  - psst34 so `swiftshader` visel pri studenom štarte (snapshot bol z `-gpu host`), preto som použil psst35.
- **/download** má pri Androide aj armv7 APK a AAB toho istého buildu (`android-armv7`, `android-aab` v
  latest.json, upload skript ich pozná).
- **Drobnosť na ďalší build:** dialóg batérie hovorí „Batéria → Bez obmedzení“. Na Android 15 je medzi tým ešte
  „Allow background usage“.

**D88 — Otvorená registrácia s hCaptcha namiesto pozvánok, hľadanie ľudí len podľa presného mena účtu.**

**Registrácia (MAS 1.29.0; názvy volieb overené v `docs/reference/configuration.md` tagu v1.29.0 a cez
`mas-cli config check`):** `password_registration_enabled: true`, `password_registration_email_required: false`,
`password_registration_token_required: false`; `captcha.service: hcaptcha` so `site_key` a `secret_key`.
`rate_limiting.registration` burst 3 / `per_second` 0.0008 (3 naraz z jednej IP, potom 1 za ~21 min); limity
prihlásenia (`rate_limiting.login.per_ip` 3 / 0.05, `per_account` 1800 / 0.5) sú v šablóne výslovne, rovnaké ako
predvolené; `username_availability` 5 / 1.0. MAS nepozná `secret_key_file`, preto `deploy.sh` dosadí secret do
vyrenderovaného `data/config/mas/config.yaml` (adresár len pre root/MAS) zo `secrets/mas/hcaptcha_secret` (600,
UID 65532), rovnako ako tajomstvo admin klienta. Bez oboch súborov `deploy.sh` skončí — otvorená registrácia bez
ochrany sa nedá nasadiť omylom. `--local-test` (CI smoke) používa verejné testovacie kľúče hCaptcha. Kľúče z
`.hcaptcha-keys.txt` sú v `~/psst-keys/hcaptcha.txt` (600); súbor v repe nikdy nebol commitnutý (história overená
podľa názvu aj obsahu).

**Súhlas s Podmienkami a vek 18+:** natívna voľba MAS `branding.tos_uri: https://psst.pro/terms` pridá do
registrácie povinné políčko (MAS ho uloží v `user_terms`). Samostatné potvrdenie veku MAS nemá → je v texte
políčka: „Mám aspoň 18 rokov a súhlasím s Podmienkami používania“ / „I am at least 18 years old and I agree to the
Terms and Conditions“ (ostatné jazyky po anglicky). Formulár je React a preklady sú skompilované v assets so SRI
hashom v manifeste, preto `server/scripts/mas-assets.py` pri každom deployi vezme assets z image MAS, nahradí text
(a v slovenčine aj hlášky hCaptcha), zmaže .br/.gz upravených súborov, prepočíta integrity a výsledok sa read-only
pripojí do kontajnera (`data/config/mas-ui`). Pri novej verzii MAS sa to zopakuje; ak kľúč chýba, deploy skončí.

**Pozvánky preč:** admin stránka bez sekcie Pozvánky, formulára, stĺpca „Pozvánka“ a endpointov `/admin/invites*`
(členovia, nové heslo a nahlásenia ostávajú); rola `psst_admin_ro` stratila SELECT na tabuľky registrácií MAS.
`members.sh invite` a `new-invite.sh` zrušené. Všetky registračné tokeny v MAS zneplatnené (10 nezrušených z 11, z
toho 6 ešte použiteľných). Odkazy s kódom sa nikdy nerozosielali (kód sa písal ručne do kroku MAS), staré odkazy
na app.psst.pro / „Create account“ vedú na bežnú registráciu. Appky nemali vlastné pole na kód — krok s tokenom
bol na stránke MAS, ktorý sa vypnutím `password_registration_token_required` neukáže.

**Hľadanie ľudí:** Synapse 1.165 `user_directory.enabled: false` (podľa kódu `rest/client/user_directory.py` vráti
prázdny zoznam) → členov sa nedá vylistovať ani hľadať podľa časti mena. Profil zostáva dostupný prihláseným aj
bez spoločnej miestnosti (`limit_profile_requests_to_users_who_share_rooms: false`, D65), inak by presné meno
nefungovalo. Appky: krátke meno sa doplní na `@meno:<server>` a ukáže sa len vtedy, ak profil existuje (aby sa pri
písaní neponúkali neexistujúce účty): Android `MatrixUserRepository` („jana“ aj „@jana“, aj kratšie ako 3 znaky),
iOS `UserDiscoveryService` + prah hľadania 1 znak (start chat, pozvanie do miestnosti), web/desktop `InviteDialog`
(návrhy, Enter) a `useProfileInfo` (vyhľadávanie). Na webe len tvar „jana“ — „@jana“ ostáva upstream správaniu
(upstream testy pri ňom počítajú s neplatným ID a pri písaní znak po znaku by sa robilo veľa zbytočných dopytov).
Plné `@meno:psst.pro` fungovalo vo všetkých appkách aj predtým. Zistenie: priame hľadanie profilu umožňuje overiť,
či účet s presným menom existuje — to je pri začatí rozhovoru menom nevyhnutné a prijateľné.

**hCaptcha v Zásadách a formulároch obchodov:** podľa hcaptcha.com/privacy a docs.hcaptcha.com/faq hCaptcha
(Intuition Machines, Inc., USA, sprostredkovateľ podľa GDPR) spracúva IP adresu, údaje o prehliadači a zariadení
(typ prehliadača, OS) a signály práce s overením (pohyby myši, dotyky, stlačenia klávesov); prenos do USA cez
EU-U.S. Data Privacy Framework a SCC. Presne toto je v `/privacy` (body 2, 4, 5, 9, 10), dátum účinnosti 20. 11.
2026. Obchody: Google vyžaduje deklarovať údaje z webview otvoreného z appky, Apple „data collected via web
traffic“ (registrácia beží v Custom Tab / ASWebAuthenticationSession) → opatrne deklarujeme jednu položku navyše:
Play **App activity → App interactions** (Fraud prevention, security, and compliance; nezdieľané — service
provider), Apple **Usage Data → Product Interaction** (App Functionality, linked, bez sledovania). IP sa nikde
nepoužíva na polohu → Location ostáva „Not collected“. Podrobne `play-listing/FORMS.md` §7 a
`appstore-listing/FORMS.md` §3.

**Texty:** všade namiesto „len na pozvánku“ pravdivo: účet si vytvorí ktokoľvek od 18 rokov, ľudia sa nájdu podľa
presného mena účtu (psst.pro SK/EN, /privacy, /terms — aj zákaz hromadného/automatizovaného zakladania účtov,
/support — nová otázka „Ako začnem rozhovor?“, /download, obchody, poznámky pre kontrolórov, feature grafika „For
adults 18+“). /delete-account sa nemenil (pozvánky nespomínal).

**D88 — zistenia pri overení (opravené / zapísané):**
- **Cache a SRI pri úprave textov MAS:** prvá verzia `mas-assets.py` prepisovala preklady pod pôvodnými menami súborov.
  MAS posiela assets s `Cache-Control: public, immutable, max-age=31536000`, takže prehliadač, ktorý ich už mal
  (Chrome v emulátore po skorších prihláseniach), odmietol `modulepreload` pre nesúhlasný SRI a stránka registrácie
  ukazovala surové kľúče prekladov (`common.username`…). To isté by postihlo správu účtu `/account` (`app.html`
  prednačítava jazyk rovnako). Oprava (nasadená, overená v emulátore aj Playwright): upravené súbory dostanú nové
  meno `…-p<tag>.js` a premenuje sa aj každý súbor, ktorý na ne odkazuje (mapa jazykov `mountIsland`, vstupné
  body, chunky účtu — spolu 52 súborov), manifest dostane nové mená a SRI; pôvodné súbory ostávajú nezmenené
  (overené: pôvodný `en-DUv-zzDo.js` má opäť pôvodný hash), takže staré cache nič nerozbijú.
- **Testovacie kľúče hCaptcha v MAS nefungujú:** MAS 1.29 po overení tokenu porovná `hostname` z odpovede hCaptcha
  so svojou doménou (`crates/handlers/src/captcha.rs`); testovacie kľúče vracajú `dummy-key-pass`, preto MAS
  odmietne každú registráciu s nimi. Celú registráciu s testovacími kľúčmi teda overiť nejde. Smoke 1.3 v CI
  overuje: bez tokenu a s neplatným tokenom odmietnuté, testovací token hCaptcha potvrdí, MAS ho odmietne (token
  overuje na serveri), a celú registráciu bez kroku s kódom na lokálnom stacku s dočasne vypnutou captcha.
- **iOS Debug assert:** pri vytvorení DM s človekom, ktorý ešte nemá kryptografickú identitu (nikdy sa neprihlásil),
  upstream `RoomScreenViewModel.updateVerificationBadge` volá `MXLog.failure` → v Debug builde (XCUITest) pád, v
  release (TestFlight) len záznam v logu. Nesúvisí s D88 (rovnako pri plnom MXID); test používa adresáta s identitou.
- Web: v predvolenom vyhľadávaní (Ctrl+K) sa profil hľadá až vo filtri „Ľudia/People“ — upstream správanie, ako pri
  plnom MXID. Hlavná cesta „Začať rozhovor“ nájde krátke meno priamo.

**D89 — Značka psst na stránkach MAS, overenie iOS Release pri novom kontakte.**

**Ako (MAS 1.29.0, bez forku MAS):** titulok karty je serverový preklad `app.name` („matrix-authentication-service“)
→ upravené serverové preklady (`translations/*.json`: `app.name` = `app.human_name` = „psst“, „Matrix ID“ → „meno
účtu“, „matrix-authentication-service“ v texte rozsahu admin → „psst“) a dve šablóny (`base.html` pre serverové
stránky, `app.html` pre správu účtu): `<html class="cpd-theme-dark">` (tmavá téma Compound, ktorú CSS MAS už
obsahuje — vynútená bez ohľadu na systém), favicon a apple-touch-icon z psst.pro, `theme-color`, logo psst (malé
inline SVG + „psst“) nad obsahom a krátky inline skript, ktorý nastaví titulok „psst – <nadpis h1 stránky>“ (aj keď
React nadpis zmení). Šablóny samy titulok podstránok nemajú (stránky neprepisujú `block title`), preto skript;
bez JS ostáva titulok „psst“. Všetko robí `server/scripts/mas-assets.py` pri deployi z image MAS (rovnako ako D88)
a pripojí sa read-only na predvolené cesty `/usr/local/share/mas-cli/{templates,translations}` — pri novej verzii
MAS sa zopakuje; ak sa nájdu očakávané miesta v šablónach, inak deploy skončí. MAS neposiela CSP, inline štýl a
skript prejdú. Šablóny a serverové preklady sa renderujú na serveri → žiadny problém s cache (poučenie z D88).
`mas-cli templates check` s upravenými šablónami: 1585 renderov bez chyby.
**Frontend texty (React, s novými menami súborov ako v D88):** dialóg zmazania účtu bez „(MXID)“ a bez bodu
„You will be removed from the identity server…“ (psst identity server nepoužíva, bod by nebol pravdivý);
„Confirm your Matrix ID“ → „Confirm your account name“ / „Potvrďte meno svojho účtu“ (pole sa ukazuje len účtom
bez hesla). Staršie generácie premenovaných súborov (`-p<tag>`) sa pri synchronizácii nemažú.
**E-maily:** MAS žiadne neposiela (`email.transport: blackhole`); šablóny e-mailov aj tak neobsahujú Element/Matrix.
**Matrix ostáva** len vo formáte mena `@meno:psst.pro` a v licenčných hlavičkách šablón (nezobrazujú sa).
**Známe drobnosti (upstream):** časť textov MAS nemá slovenský preklad (napr. „Your account“, dialóg zmazania,
pätička „Privacy Policy / Terms & Conditions“) — ostáva anglicky; widget hCaptcha volí tému podľa systému (pri
svetlom systéme je na tmavej stránke svetlý); chyby z neplatných URL (napr. `authorize` bez `scope`) vracia MAS ako
holý text bez šablóny — bežný používateľ sa k nim nedostane.
**D89 — výsledky:** web (Chromium) EN aj SK 45/45 v čistom profile a 41/41 s cache z predchádzajúcej verzie
(prihlásenie, registrácia, obnovenie, chybové stránky, súhlas, účet, zariadenia, zmena hesla, reset identity,
dialóg zmazania); Android b54 (Chrome Custom Tab): „psst – Create an account“, „psst – Sign in“, „psst – Your
account“, tmavé, logo psst; iOS simulátor: registrácia a prihlásenie so značkou psst, súhlas so značkou (snímka).
**iOS Release (konfigurácia TestFlightu) pri novom kontakte nepadá:** build Release pre simulátor (CI ios-store,
`configuration=Release`, `ONLY_ACTIVE_ARCH=YES`), Start chat „qa-d89b“ (účet, ktorý sa nikdy neprihlásil) → QA
Novak → Send invite → DM vytvorený a správa odoslaná, test prešiel, žiadny crash report. Debug assert z D88 sa v
Release nekompiluje (`#if DEBUG`) → nič nemením, b4 netreba.
**Zistenie mimo MAS:** systémový dialóg iOS „„ElementX“ Wants to Use „chat.psst.pro“ to Sign In“ — iOS v ňom
ukazuje `CFBundleName`, ktorý je v b3 „ElementX“ (`CFBundleDisplayName` je „psst“). Oprava je vo forku
(`CFBundleName = $(APP_DISPLAY_NAME)`), do TestFlightu pôjde s ďalším buildom (táto dávka nové buildy nerobí);
v simulátore ju dokončiť overiť nestihol test (spadol na systémovom „Save Password?“).

**D91 — Registrácia s hCaptcha nefungovala: MAS porovnával hostname prísne, hCaptcha vracia nadradenú doménu.**
Príznak: po vyriešení hCaptcha MAS vrátil „CAPTCHA verification failed“; nikto sa nevedel zaregistrovať (dávka 21
celú registráciu s ostrými kľúčmi neoverila — testovacie kľúče MAS odmietal, čo bol ten istý problém).
Príčina: MAS 1.29.0 (`crates/handlers/src/captcha.rs`) po úspešnom `siteverify` vyžaduje `hostname == chat.psst.pro`;
hCaptcha vracia registrovateľnú doménu (`psst.pro`) aj pri subdoméne v nastaveniach — upstream issue #3549 (otvorené,
oprava PR #5376 zatvorená bez zlúčenia; `main` aj 1.30.0-rc.0 majú stále prísnu kontrolu). Handler výsledok iba
prevedie na `is_ok()`, preto v logoch nič nebolo. Secret je platný (siteverify s neplatným tokenom → `invalid-input-
response`, nie `invalid-input-secret`), site key sedí (d49cfb64-…), MAS posiela secret, response a remoteip klienta.
Hodnotu hostname z ostrého tokenu som priamo nevidel: automat dostal obrázkovú výzvu a CAPTCHA neobchádzam.
Oprava: vlastný build MAS 1.29.0 s malým patchom (`server/mas/psst-captcha-hostname.patch`): hostname sa prijme, ak
je doménou stránky alebo jej nadradenou doménou (s bodkou, bez rozlíšenia veľkosti písmen; holá TLD nie), hostname
testovacích kľúčov „dummy-key-pass“ len pri oficiálnom testovacom sitekey; dôvod zamietnutia sa loguje (WARN).
Binárka zostavená oficiálnym Dockerfile v CI (`mas-build.yml`, unit test funkcie), release `mas-1.29.0-psst1`, SHA-256
pripnutý v `server/mas/mas-cli.sha256`; `server/mas/Dockerfile` = oficiálny obraz + táto binárka (šablóny, preklady,
assets a politika ostávajú oficiálne). Pred nasadením záloha DB MAS (`backups/mas-pre-d91-20261120T1650Z.dump`).
Overenie na produkcii: na <1 min testovacie kľúče, registrácia cez webový formulár v prehliadači (súhlas 18+,
hCaptcha) → účet qa-d91a vznikol so súhlasom s podmienkami → deaktivovaný; ostré kľúče späť (hash = ~/psst-keys).
Iné formuláre s CAPTCHA MAS nemá (obnova hesla je vypnutá). Pri aktualizácii MAS treba patch preniesť alebo overiť,
či upstream chybu opravil.

**D92 — Správca psst je odteraz účet `gg` (namiesto `geo`).** Majiteľ si 21. 11. 2026 o 07:20 UTC vytvoril cez
otvorenú registráciu účet `@gg:psst.pro` a o 07:24 UTC si sám deaktivoval `@geo:psst.pro` (MAS `deactivated_at`,
Synapse `deactivated=1`; nič som na ňom nemenil — ostáva deaktivovaný, s príznakom admin v MAS, prihlásiť sa nedá).
Správcovské práva v psst sú jediné: MAS `can_request_admin` (z neho MAS vydáva rozsah `urn:synapse:admin:*` pre
Synapse admin API a admin stránka `/admin` ho overuje cez MAS admin API každých 5 min); Synapse príznak `admin` sa
pri MAS nepoužíva (aj geo mal 0). `gg` dostal `mas-cli manage promote-admin gg` → MAS admin API: `admin=true`,
aktívny. Admin stránka: `gg` pridaný do chránených účtov (`ADMIN_PROTECTED_USERS` predvolené `gg,geo,psstadmin` —
nedá sa zablokovať ani mu resetovať heslo z /admin), kontajner `admin` prestavaný a reštartovaný. `.env`
`OPERATOR_CONTACT` a príkaz nasadenia v poznámkach: `@gg:psst.pro`. Záložný servisný správca `psstadmin` funguje
(MAS admin, Synapse admin token cez `members.sh list`). `review` a `review-partner` bez zmeny (nie sú admin).
Poznámka: deaktivované testovacie účty `qa-rpadm`, `qa-d88adm` majú v MAS ešte príznak admin — prihlásiť sa nedajú.

**D93 — Deaktivované účty natrvalo vymazané (104: `geo` + 103 testovacích `qa-*`).** Majiteľ potvrdil, že ich
nepotrebuje. Pred mazaním zoznam (`DELETED-ACCOUNTS.md`, MAS a Synapse zhodne 104, bez gg/psstadmin/review/
review-partner a bez aktívnych účtov — overené skriptom) a záloha oboch databáz (`backups/*-pre-d93-20261121T0822Z.dump`).
Synapse: deaktivácia s GDPR vymazaním (`erase: true`) pre všetkých — meno, avatar a príznak erased (správy erased
používateľov Synapse noví členovia nevidia), zariadenia 237 → 0, tokeny 0; udalosti v ostávajúcich miestnostiach
žiadne. Synapse ani MAS 1.29 neumožňujú zmazať samotný riadok používateľa (MAS: admin API a CLI bez delete) → v MAS
ostávajú deaktivované a zamknuté, bez admin príznaku, e-mailov a relácií; meno účtu sa tým nedá znova zaregistrovať
(MAS ho drží obsadené), čo je pri zmazaných účtoch žiadúce. Miestnosti bez aktívneho člena neboli (4 miestnosti,
všetky s aktívnym členom). Overené: zmazaný účet sa neprihlási (403) ani nenájde (profil 404), správcovia len gg a
psstadmin, review a review-partner sa prihlásia s rozhovorom a skupinou na mieste.

**D94 — Zvyšky značky Element (26.11.1).** Spoločná špecifikácia `docs/psst-26.11.1-spec.md`. Zoznamy nájdených
a opravených miest: `forks/{android,ios,web}/PSST-ELEMENT-REMNANTS.md`. Android: prepisy v app module
(`psst_overrides.xml`, Localazy ich neprepíše) — názov aktivity hovoru, texty hovoru, zvuky „psst (predvolený)“,
názov zariadenia „psst Android“. iOS: `InfoPlist.strings` vo všetkých jazykoch prebíjali texty povolení „Element X“;
dialóg zdieľania obrazovky v hovore („Element X, file://“) je výzva WebKitu s `CFBundleName`, ktorý je od D89/b4
„psst“ — vlastné broadcast rozšírenie psst nemá. Web/desktop: logo a alt chybovej stránky a prihlásenia, mobilný
sprievodca, názov widgetu hovoru, konfiguračné chyby, macOS texty povolení (kamera, mikrofón, poloha). Ostáva
licenčný text „upravená verzia Element“ a nedosiahnuteľné Element Pro / Classic texty a vývojárske nastavenia.

**D95 — Miznúce správy, základ (rozsah potvrdil majiteľ).** Štandard MSC1763 `m.room.retention` {max_lifetime}
(5 min, 1 h, 1 deň, 1 týždeň; vypnuté = {}), meniť môže, kto smie poslať tento stav (v DM obaja). Server: Synapse
`retention` (allowed 5m–1w, purge každých 5 min) + `experimental_features.msc1763_enabled`; mazanie aj v šifrovaných
rozhovoroch (nečíta obsah); nemaže stavové udalosti, poslednú udalosť miestnosti (ostane skrytá) ani médiá.
Klienti: voľba v nastaveniach rozhovoru, text v časovej osi, skrytie expirovaných správ (aj offline; web: js-sdk
MSC1763 maže aj z IndexedDB). NIE v tejto verzii (ďalšia etapa, odhad 6–8 týždňov): mazanie z lokálnej DB a
vyhľadávacieho indexu v Element X (Rust SDK nemá podporu, iOS by potreboval vlastný build SDK), z indexu desktopu
(Seshat), mazanie príloh v šifrovaných rozhovoroch na serveri (server nevie, ku ktorej miestnosti patria).

**D96 — Ochrana obrazovky.** Vlastný stav `eu.macet.psst.screen_protection` {enabled}. Android: FLAG_SECURE, kým je
otvorený chránený rozhovor (zdieľané so zámkom PIN cez `PsstSecureWindow`), Android 14+ ScreenCaptureCallback
→ upozornenie (pri FLAG_SECURE sa snímka spravidla nepodarí, upozornenie je pre prípad, že áno). iOS: prekrytie pri
nahrávaní/zrkadlení a v prepínači appiek, upozornenie pri `userDidTakeScreenshotNotification` — len verejné API, nie
trik s isSecureTextEntry (App Review 2.5.1). Desktop: `setContentProtection` počas chráneného rozhovoru (IPC
`psstScreenProtection`). Web: len pravdivé upozornenie. Upozornenie o snímke = `m.notice` s `eu.macet.psst.screenshot`.

**D97 — Poloha späť, len na vyžiadanie.** Poslať polohu + živé zdieľanie 15/60 min (Matrix beacons), povolenie až
pri prvom použití s pravdivým textom; Android FINE/COARSE + FOREGROUND_SERVICE_LOCATION, nikdy
ACCESS_BACKGROUND_LOCATION (`check-manifest.py`). Mapy: OpenFreeMap (OpenStreetMap, bez kľúča, nie reklamná firma)
cez proxy psst `app.psst.pro/maps/` (nginx prepíše URL v JSON, cache 7 dní) — poskytovateľ máp vidí len IP servera.
Statické náhľady sa vykresľujú v zariadení (MapLibre snapshotter), nie cez MapTiler static API. Obchody: poloha
„collected“ (Google: E2EE výnimka neplatí pre verejné kanály; Apple: výnimku nemá) — `play-listing/FORMS.md`,
`DECLARATIONS.md` §2d (služba v popredí typu location, video), `appstore-listing/FORMS.md`.

**D98 — Appky len po slovensky a anglicky.** Element X dodával ~40 jazykov (Android `localeFilters`, iOS `*.lproj`);
tieto preklady stále hovorili „Element X“ a nemali texty psst, takže napr. pri nemčine v telefóne by sa zobrazila
zmes Element a anglických textov psst. Android: `localeFilters` en, sk + `locales_config.xml` (výber jazyka appky
v systéme ponúkne len tieto dva); iOS: odstránené ostatné `Localizations/*.lproj` a `Settings.bundle/*.lproj`, testy
lokalizácie prepnuté na sk. Ostatné jazyky systému dostanú angličtinu. Web/desktop: Element Web používa názov
značky (`brand` psst) cez premennú, preto ostáva bez zmeny; psst texty tam majú len SK/EN (ostatné jazyky → EN).
Súčasne opravené zobrazenie psst nastavení v časovej osi Android/iOS: Rust SDK hlási `m.room.retention` ako
`org.matrix.msc1763.retention` a filter Element X Android vyraďoval všetky vlastné stavy (aj ochranu obrazovky).

## psst 26.11.2: LoRa na iOS a Androide, upratovanie (2026-11-28, dávka 29)

**D99 — LoRa (Meshtastic) v ostrej psst pre iOS.** Kód z psst lab (vetva `lab/meshtastic`, L1-01 … L1-24) je
v ostrej appke `eu.macet.psst` ako balík `Components/PsstLab` (bez ikony lab, názov appky v textoch z
`CFBundleDisplayName`). Vstup: tlačidlo s anténou na domovskej obrazovke; obrazovka sa otvára cez
`NavigationSplitCoordinator.setFullScreenCoverCoordinator` (poučenie L1c — inak ju SwiftUI pri zmene hierarchie
zavrie), navigácia NavigationStack bez sheetov. V detaile priameho rozhovoru „Prepojiť s LoRa“ pošle kartu
`psstlab1:` ako šifrovanú správu `m.text` s `eu.macet.psst.lab.lora_card`; karta z časovej osi sa prijme len od
používateľa, ktorého Matrix ID nesie, nie vlastná, a len ak je novšia ako existujúce prepojenie. Voliteľná: appka
bez rádia funguje celá, povolenie Bluetooth sa pýta až pri hľadaní rádia. `NSBluetoothAlwaysUsageDescription`
pravdivo (EN/SK: pripojenie k vlastnému rádiu Meshtastic na posielanie správ bez internetu); režim na pozadí
`bluetooth-central` **nie** (len pri otvorenej appke — menej povolení a menej otázok pri kontrole). Texty LoRa
(~140 kľúčov) v `Resources/{en,sk}.lproj`, testy: žiadny slovenský literál v kóde, texty obrazoviek lokalizované.
Overené v IPA buildu 7: NSE.appex, ShareExtension.appex, aps-environment, App Groups, communication notifications,
UIBackgroundModes (audio, fetch, processing, voip, location) a balík `PsstLab_PsstMesh.bundle` en/sk — push,
rozšírenia, hovory, miznúce správy, ochrana obrazovky a poloha sa nestratili.

**D100 — LoRa v Androide, ten istý formát.** `libraries/psstmesh` (čisté JVM, bez Androidu — dá sa testovať na Macu
cez sériový port) + `features/lora` (api/impl/test). Oficiálne protobufy Meshtastic v2.8.3 bez úprav (GPL-3.0,
kompatibilná s AGPL-3.0) ako Java lite, Client API rovnako ako iOS (want_config → config_complete, heartbeat 60 s,
stop-and-wait: jeden rámec naraz, timeout rámca 75 s, ACK 120 s), zoznam rádií v poradí prvého výskytu, max
2 obnovenia/s. Kryptografia **BouncyCastle 1.85** (Bouncy Castle Licence = MIT): platforma na minSdk 24 nemá X25519
ani ChaCha20-Poly1305 s vlastným nonce. Súkromný kľúč vznikne v appke, uložený zašifrovaný kľúčom AES-GCM
z Android Keystore v `noBackupFilesDir` (Keystore na API 24 neudrží exportovateľný X25519). **Žiadna AdminMessage**:
Android nenastavuje región rádia, len povie, nech ho používateľ nastaví v appke Meshtastic. Vstup: tlačidlo LoRa
v hornej lište domovskej obrazovky (na hornom back stacku, zmena domovskej obrazovky ho nezavrie), „Prepojiť
s LoRa“ v detaile priameho rozhovoru — odmietnuté v nešifrovanom rozhovore a kým nebolo pripojené rádio; karty
z časovej osi s tými istými pravidlami ako iOS. Povolenia: BLUETOOTH_SCAN s `neverForLocation`, BLUETOOTH_CONNECT,
staré BLUETOOTH/BLUETOOTH_ADMIN s `maxSdkVersion 30`, pýtané až pri „Hľadať rádiá“; na Androide ≤ 11 systém pre
BLE sken chce FINE polohu, tá je už deklarovaná pre polohu (D97) — nič nové, žiadna poloha na pozadí.
`scripts/android/check-manifest.py` povolí presne tieto Bluetooth povolenia (SCAN musí mať neverForLocation,
staré musia mať maxSdk 30), akékoľvek iné zhodí build. Chýba oproti iOS: lokálne upozornenie na správu LoRa na
pozadí a riadok „Otvoriť LoRa“ v detaile rozhovoru (ďalšia verzia).

**D101 — Kompatibilita iOS ↔ Android: spoločné testovacie vektory a test cez Heltec.** `TestVectors/
psst-lora-vectors-v1.json` (psst-ios `Components/PsstLab`, kópia bez zmeny v psstmesh `src/test/resources`):
identity a (Heltec !bd460df0) a b (T-LoRa !ea251718) s verejnými testovacími kľúčmi, kľúče smerov, správy (1, 2
a 8 rámcov, prázdna s počítadlom 70000), karty, okno proti opakovaniu, poškodené rámce. Obe implementácie musia
vyrobiť a prijať tie isté bajty (Swift 38 testov, JVM 61 testov). Cez skutočné rádio: Android (JVM, psstmesh) poslal
cez Heltec 1- a 3-rámcovú správu, každý rámec potvrdený uzlom !ea251718, presné bajty zo vzduchu dekódoval Swift
(`psst-mesh decode`); Swift poslal 1- a 3-rámcovú správu, rámce dekódoval JVM (`gradlew :libraries:psstmesh:decodeFrames`).
Obidva smery PASS. Prvý beh Swiftu: 3-rámcová správa bez ACK od uzla (rádiová linka), opakovanie hneď OK.
Príjem psst správy zo vzduchu nejde: druhé rádio nemá klienta psst. Rádio ani MQTT sa nemenili.

**D102 — Android R8: obfuskácia ostáva zapnutá.** Odstránené `-dontobfuscate`, zmenšovanie bolo zapnuté už predtým;
explicitné keep pravidlá: Rust SDK / uniffi / JNA, JNI opusencoder, polia protobuf-lite, Parcelable CREATOR (Element
Call, matrix-rtc, WebRTC a kotlinx.serialization majú vlastné). Overené release APK (obfuskované) na emulátore API 34
a 35: prihlásenie MAS, zoznam miestností, E2EE správy oboma smermi, miznúce správy, ochrana obrazovky, poloha,
obrazovky LoRa, nastavenia, licencie, odhlásenie — bez FATAL a bez chýb R8 v logcat. `ndk.debugSymbolLevel =
SYMBOL_TABLE`, AAB nesie mapovací súbor R8. Natívne symboly v lokálnom AAB **nie sú**: Mac nemá NDK a všetky
pribalené .so okrem libjnidispatch sú už stripnuté (Play ich teda nedostane ani z CI). Mapovací súbor sa archivuje
s každým buildom (`dist/android/mapping-b<N>.txt`) — stack trace z APK mimo Play sú obfuskované.

**D103 — Android: drobnosti pred 26.11.2.** Slovenčina: „Noví členovia vidia históriu“ a ~290 ďalších textov
upstreamu, pre ktoré Localazy slovenčinu nemá — ako prekrytia v module app (synchronizácia Localazy ich nevráti do
angličtiny); vynechané obrazovky, na ktoré sa v psst nedá dostať. Ťuknutie na upozornenie živej polohy otvorí
miestnosť bežiaceho zdieľania (ten istý deep link ako pri správach). Návod na batériu podľa skutočných textov
Android 14 a 15 (EN/SK): „Spotreba batérie aplikáciou“, na Androide 15 navyše „Povoliť používanie na pozadí“ pred
voľbou Bez obmedzení. Variant **fdroid sa nezostaví** (Metro: chýba `Set<PushProvider>`, od 84208b65 je Firebase len
v gplay a UnifiedPush vypnutý) — psst dodáva len gplay; oprava alebo odstránenie z dokumentácie je na ďalšiu verziu.

**D104 — Staré adresy na macet.eu: v repozitároch psst už nie sú, server ich nepozná, DNS záznamy treba zmazať.**
- **Stav repozitárov:** v georgonr/psst (mimo histórie v DECISIONS.md a REPORT.md, ktoré sú záznamom minulosti a
  nemenia sa) ani v psst-web nie je žiadna adresa `*.macet.eu`. Ostávajú len identifikátory, ktoré sa meniť
  nesmú (D85): balík / bundle `eu.macet.psst`, App Group, pusher app_id, typy udalostí `eu.macet.psst.*`,
  Firebase projekt `psst-macet`, podpisový certifikát Android s `O=macet.eu`. Názov firmy MACET, s.r.o. sa nemení.
- **Server (repo):** šablóny nginx nemajú pre staré názvy vhost, certifikát ani presmerovanie (D85). Zvyšok bol
  len `NTFY_DOMAIN` (bývalé `push.macet.eu` → 301): `deploy.sh` ho už nečíta a `healthcheck.sh` preň nečaká 301.
- **Presmerovanie 301 nie (úsudok):** overené zvonka 28. 11. 2026 — `chat|app|call|push|psst|ntfy.macet.eu` stále
  ukazujú na server psst (204.168.160.131) a dostanú na :443 odmietnutý TLS handshake (`unrecognized name`), na :80
  prázdnu odpoveď (444). Presmerovanie by na HTTPS potrebovalo certifikát pre staré názvy, teda vrátiť macet.eu do
  certifikátu psst, a nemalo by komu slúžiť: staré relácie sú pre iný server_name a nedajú sa preniesť (D85), staré
  buildy (Android b44, desktop b27) pýtajú `latest.json` na starej doméne cez HTTPS a z presmerovania na nový
  server by im nič nevzniklo bez novej inštalácie; členovia dostali odkaz priamo. Čistejšie je záznamy zmazať.
- **DNS záznamy na zmazanie** (zóna macet.eu u Webglobe; overené `dig` priamo na ns1.webglobe.sk, TTL 3600; iné typy
  — AAAA, CNAME, TXT, MX, CAA, `_acme-challenge`, SRV `_matrix` — pre ne neexistujú):
  | Názov | Typ | Hodnota |
  |---|---|---|
  | chat.macet.eu | A | 204.168.160.131 |
  | app.macet.eu | A | 204.168.160.131 |
  | call.macet.eu | A | 204.168.160.131 |
  | push.macet.eu | A | 204.168.160.131 |
  | psst.macet.eu | A | 204.168.160.131 |
  | ntfy.macet.eu | A | 204.168.160.131 |
  - **Nemazať:** koreň `macet.eu`, `www`, `fx`, `zakazky` a wildcard `*.macet.eu` (195.181.248.25, hosting firmy) —
    nepatria psst. `turn.`, `auth.`, `pst.macet.eu` (a ďalšie) samostatný záznam nemajú, odpovedá za ne wildcard.
  - Po zmazaní budú aj tieto názvy odpovedať cez wildcard (hosting Webglobe: HTTP 301 na https, HTTPS s cudzím
    certifikátom) — obsah psst ani certifikát psst tam nebude. API token na DNS nie je, zmazanie robí majiteľ ručne.

**D105 — Autorské práva psst sú „© 2026 GT“.** Tam, kde psst ukazuje vlastné autorské práva: pätička psst.pro
(úvodná SK/EN, /privacy, /terms, /delete-account, /support — namiesto „Powered by GT“), web a desktop (Pomocník a O
aplikácii → Verzie, pätička prihlasovacích obrazoviek), desktop metadáta (macOS O aplikácii
`NSHumanReadableCopyright`, Windows `LegalCopyright` — predtým „Copyright © 2026 psst“ z autora v package.json),
App Store pole Copyright `2026 GT` (Apple pridá „©“), koniec úplného popisu v Google Play (Play pole Copyright nemá).
Nemenia sa licenčné texty (AGPL, „psst is free software based on Element…“), hlavičky zdrojových súborov upstreamu
ani prevádzkovateľ MACET, s.r.o. v Podmienkach, Súkromí a kontaktoch. Android: O aplikácii → Copyright „© 2026 GT“;
iOS: Právne informácie → riadok Copyright „© 2026 GT“.

**D106 — Chýbajúce slovenské texty na webe a desktope.** Element Web 1.12.35 mal v sk.json 182 nepreložených
kľúčov, shared-components 190 a desktop 7 (v slovenskom rozhraní sa ukazovali anglicky: filtre a ponuky zoznamu
miestností, výber emoji, dlaždice hovorov, chyby dešifrovania, šifrovanie a obnovenie, odhlásenie zariadenia,
prihlásenie QR, pozvánky, sekcie, vlákna…). Preložené všetky okrem labs, devtools a Element Call mock (v psst
skryté). Kontrola: zástupné symboly `%(…)s` a značky `<…>` sedia s angličtinou, oxfmt OK, `matrix-gen-i18n` OK
(zmazal nepoužívaný kľúč `powered_by_matrix`). Nadpis „Source code“ v Pomocníkovi je preložený („Zdrojový kód“),
licenčná veta ostáva anglicky. Výrazy podľa existujúceho prekladu: rozhovor, miestnosť, kľúč na obnovenie,
úložisko kľúčov, digitálna identita, poskytovateľ účtu.

**D107 — Slovenčina na stránkach MAS (prihlásenie, registrácia, účet).** MAS 1.29.0 nemá v serverových
prekladoch `translations/sk.json` 112 kľúčov (pätička Zásady / Podmienky, chyby mena a CAPTCHA, súhlas, prepojenie
zariadenia, zablokovaný / zmazaný účet, obnovenie…) a v React jazyku sk je 227 textov po anglicky („Your account“,
dialóg zmazania účtu, sila hesla, zariadenia, chyby…). Tým istým mechanizmom ako D88/D89 (bez forku MAS):
- texty sú v `server/mas/sk-server.json` (111) a `server/mas/sk-frontend.json` (231 vrátane slovenského
  množného čísla `:few`); `scripts/mas-assets.py` ich pri deployi doplní — serverové do `translations/sk.json`,
  React do skompilovaného `assets/sk-*.js`: modul (`var e={…}` s reťazcami v \`…\` a `JSON.parse(\`…\`)`) sa
  rozoberie na dáta, doplní a zapíše späť ako JSON v tom istom module s tým istým exportom;
- upravený jazyk dostane nové meno `…-p<tag>` (tag zahŕňa aj nové texty) — staré immutable assets v cache nič
  nerozbijú (poučenie D88);
- každá cesta kľúča musí byť v anglickom origináli, inak deploy skončí (pri novej verzii MAS);
- dialóg zmazania účtu je po slovensky bez „(MXID)“ a bez bodu o identity serveri (ako D89 v angličtine);
  text políčka 18+ a hlášky hCaptcha nastavuje ďalej D88.
- Overené lokálne na kópii živých assets psst (moduly en/sk) a šablónach / prekladoch MAS v1.29.0: parser vráti
  presne upstream preklady, prepis späť je zhodný, modul sa načíta v node (`default.frontend.account.title` =
  „Váš účet“), manifest a SRI prepočítané.
- **Nasadené 28. 11. 2026** podľa pravidiel servera: pred zmenou záloha databáz a konfigurácie, reštart len
  kontajnera MAS, potom overené prihlásenie, registrácia s hCaptcha (SK aj EN stránka), správy, hovory (rtc foci,
  lk-jwt) a healthcheck — všetko OK; účty gg, psstadmin, review, review-partner, milan nedotknuté.

**D108 — App Store 26.11.2: poznámka pre kontrolu o LoRa a „Čo je nové“.** `appstore-listing/26.11.2/`:
anglický odsek do App Review Notes (LoRa je voliteľná, potrebuje vlastné rádio Meshtastic cez BLE, appka bez neho
funguje celá, povolenie Bluetooth až po „Search for devices via Bluetooth…“ na obrazovke LoRa; kontrolór ju otvorí
tlačidlom s anténou na domovskej obrazovke aj bez rádia) a What's New EN/SK. Pravdivo: šifrovanie psst end-to-end
platí pre priame správy medzi prepojenými kontaktmi psst, kanály majú len šifrovanie Meshtastic. Vkladá majiteľ
ručne; žiadny skript metadáta nemení.

**D109 — Google Play: deklarácia presnej polohy a Data safety pre LoRa.** Podklady v `play-listing/DECLARATIONS.md`
§4 a `play-listing/FORMS.md` §7 (LoRa):
- **Presná poloha:** od 27. 1. 2027 musí každá appka s `ACCESS_FINE_LOCATION` vyplniť deklaráciu v Play Console
  (Minimum Scope, support.google.com/googleplay/android-developer/answer/17033915; oznámenie 29. 10. 2026,
  answer/18100766). Odpoveď psst: Live tracking (živé zdieľanie 15/60 min) a One-time location sharing (poslať
  polohu), obe spustené používateľom, s odôvodnením, prečo približná poloha / tlačidlo polohy nestačí. psst cieli na
  API 37 (Android 17), kde je pre jednorazové žiadosti tlačidlo polohy požadovaná minimálna cesta — tímu Androidu
  odporúčam do 27. 1. 2027 posúdiť „Poslať polohu“ cez tlačidlo polohy (živé zdieľanie zostáva na FINE).
- **LoRa a Data safety:** správy LoRa idú z telefónu cez BLE do vlastného rádia používateľa a odtiaľ rádiom, nikdy
  cez servery psst ani tretej strany; prevádzkovateľ k nim nemá prístup. Google definuje „collect“ ako odoslanie
  z appky mimo zariadenia, o priamom prenose medzi zariadeniami / do periférie nehovorí. Opatrne: **formulár sa
  nemení** — „Messages → Other in-app messages“ je už deklarované ako Collected (Required, App functionality),
  takže pokrýva aj správy LoRa pri ľubovoľnom výklade; karta s verejným kľúčom pri „Link with LoRa“ ide ako
  bežná správa psst (už deklarované). Appka neposiela polohu cez LoRa; BLE sken s `neverForLocation` polohu
  neodvodzuje → Location bez zmeny (deklarované kvôli D97).
- **Bluetooth:** pre BLUETOOTH_SCAN / BLUETOOTH_CONNECT Play deklaráciu nevyžaduje (nie sú v zozname politiky
  Permissions and APIs that Access Sensitive Information, answer/16558241). Ak by Android držal spojenie s rádiom
  na pozadí službou v popredí (typ connectedDevice), treba deklaráciu služby v popredí s videom (answer/13392821).

**D110 — Buildy 26.11.2 na tomto Macu, GitHub len pre iOS.** Podľa pokynu (procesor tohto počítača, GitHub len na
nutné) sa web, desktop a Android zostavili lokálne, rovnakými krokmi ako workflowy: web b39 (nasadený na
app.psst.pro), macOS b39 (`scripts/desktop/build-mac-local.sh`: Developer ID, notarizácia, staple; dočasná keychain
sa po builde zmaže), Android b59 (gplay, `PSST_BUILD_NUMBER=59`, podpis lokálne `scripts/android/sign-release.sh`).
Aby CI neopakovalo tieto čísla, workflowy web-desktop a android berú `run_number + 1`. iOS ide len cez GitHub Actions
(Xcode na tomto Macu nie je): build 7 a 8 (2 zo 4 povolených behov). `publish.py` po novom zapisuje do sledovaného
`release/latest.json` len svoju platformu (čerstvý `dist/` na tomto Macu predtým zmazal záznamy macOS/Windows/
Android). Stránka na stiahnutie sa nemení: Android b59 a macOS b39 sú len v `dist/` (Play ešte kontroluje b54).

**D111 — Vlastné odkazy psst.pro namiesto matrix.to.** Pozvánka z appky ukazovala náhľad matrix.to (logo a texty
Matrixu). Všetky odkazy, ktoré appky vytvárajú (pozvať priateľa, zdieľať profil, odkaz na miestnosť a správu, QR,
pätička pozvánky na webe), sú teraz na psst.pro — cez nastavenie permalinkov, nie prepisovaním textu:
- **Formát:** používateľ `https://psst.pro/u/@meno:psst.pro`, miestnosť `https://psst.pro/r/%23alias:psst.pro` alebo
  `/r/!id:psst.pro?via=psst.pro`, správa `/r/<miestnosť>/$udalosť`. Každý identifikátor je jeden segment cesty
  (kódovanie ako `encodeURIComponent`, `@ ! $ :` ostávajú), `#` vždy ako `%23` (inak by začal fragment). Parsery
  berú aj tvar `/r/#alias…`, `www.psst.pro`, staré matrix.to, `matrix:` URI a `app.psst.pro/#/room|user/…`.
- **Text pozvánky:** SK „Ahoj, porozprávajme sa na psst: <odkaz>“, EN „Hi, let's talk on psst: <link>“.
- **Web/desktop:** `PsstPermalinkConstructor` vyberie `permalink_prefix: https://psst.pro` (config.json vo forku aj
  serverový default); odkazy psst.pro v správach sa otvárajú v klientovi a zobrazujú ako pill.
- **iOS:** balík `Components/PsstLinks` (32 testov), most `PsstPermalinks.swift`; odkazy na miestnosti a správy
  počíta SDK (výber via serverov) a hneď sa prevedú na psst.pro; Associated Domains `applinks:psst.pro`
  (+ app.psst.pro).
- **Android:** `PsstPermalinks` + `DefaultPermalinkBuilder`, SDK odkazy cez `SdkPermalinkConverter`; App Links
  `autoVerify` pre psst.pro a www.psst.pro (`/u/`, `/r/`) v samostatnom filtri.
- **Výnimka — zmienky v editore formátovaného textu (iOS, Android wysiwyg):** knižnica editora (matrix-rich-text-
  editor, `matrix_mentions`) rozpozná zmienku len z adresy matrix.to / `matrix:`. S psst.pro by sa pill zmenil na
  obyčajný odkaz a stratilo by sa `m.mentions` (označený človek by nedostal upozornenie). Preto v HTML zmienky
  (`formatted_body`, používateľ ho nevidí, vidí len pill) ostáva matrix.to; web a obyčajný editor Androidu píšu psst.pro.
  Všetky appky zobrazia obe podoby ako pill. Ak editor raz pribudne podpora vlastnej domény, výnimka sa zruší.
- **Server (psst.pro):** `/.well-known/apple-app-site-association` (MHV67VMY8T.eu.macet.psst, `/u/*`, `/r/*`) a
  `/.well-known/assetlinks.json` (presne zadaný obsah; upload kľúč = ten istý kľúč `3A:64:…:38:99`, iný na Macu nie
  je) — 200, `application/json`, bez presmerovania. Stránka `/u/…` a `/r/…` (`link.html` + `assets/link.js`): logo,
  SK/EN podľa prehliadača, tlačidlá Otvoriť v psst (Android `intent://…;package=eu.macet.psst`, inak `matrix:` URI),
  Stiahnuť pre iPhone, Android (app.psst.pro/download), Otvoriť na webe. Profily používateľov psst nie sú verejné
  (`/profile` chce token) — stránka ukáže len ID z odkazu; pri miestnosti len verejný súhrn (MSC3266). Open Graph a
  Twitter značky sú pre všetky odkazy rovnaké (náhľad neprezradí, o koho ide), obrázok `og-link.png` 1200×630.
  Vlastná CSP (len `connect-src` na homeserver), `noindex`, žiadne externé zdroje, cookies ani analytika.
- **Brány:** každá platforma má kontrolu, ktorá zlyhá na matrix.to mimo allowlistu s dôvodom pri každej položke
  (parsery starých odkazov, výnimka zmienok, testy, upstream dokumenty, validátor `navigateTo` v matrix-widget-api
  Element Call): iOS `scripts/psst-check-no-matrix-to.sh` (zdroje v `ios-unit`/`ios-release`, hotové IPA
  `--built`), Android `tools/psst/check-no-matrix-to.sh [apk]`, web `scripts/psst/check-no-matrix-to.mjs
  [--bundle]` (aj ako unit test).

**D112 — psst 26.11.2 (10): oprava pádu pri zmene nastavení miestnosti (prenesené z psst lab L2-16).**
`PsstRoomSettingsStore.apply` sa volá aj z vlákien Rust SDK (odber stavu miestnosti) a posielal notifikáciu na tom
vlákne; pozorovatelia sú view modely na hlavnom aktore s Combine `.filter` pred `.receive(on:)` — v režime Swift 6
môže kontrola izolácie appku ukončiť, keď niekto iný zmení miznúce správy alebo ochranu obrazovky pri otvorenom
rozhovore alebo detaile. Oprava je jediný riadok: notifikácia sa posiela cez `DispatchQueue.main.async`. Nič iné sa
v ostrej psst nemenilo (okrem čísla buildu a `release/latest.json`). Rovnaká oprava je v psst lab od buildu 3. Android chybu nemá (stav v `MutableStateFlow`, UI zbiera cez Compose `collectAsState` na hlavnom vlákne).
Build 10 je len v TestFlighte (interná skupina psst); výmenu buildu vo verzii na kontrole robí majiteľ.

## Administrácia psst — filtre, počty, rezervované mená (2026-11-29, dávka ADM-1)

**D113 — Zoznam členov s filtrami a počty na vrchu /admin.** Zdroj je priamo DB (read-only rola `psst_admin_ro`,
stĺpcové práva v `deploy.sh`): v DB `mas` len `users` (meno, časy, zablokovaný/deaktivovaný, správca) a časy relácií
(`user_sessions`, `user_session_authentications`, `oauth2_sessions`, `compat_sessions`), v DB `synapse` len
`profiles(full_user_id, displayname)` a `devices(user_id, last_seen, hidden)` — žiadne heslá, tokeny, e-maily, IP ani
user agent. Predtým sa účty čítali cez MAS admin API (max. 5000) a Synapse admin API (limit 1000).
- **Hľadanie** v @mene aj zobrazovanom mene, časť textu, bez diakritiky a veľkosti písmen (NFKD + casefold; „ľudo“ nájde
  „Ťestovací Účet Ľudo“, `@meno:psst.pro` funguje tiež).
- **Stav:** všetky okrem deaktivovaných (predvolené), aktívne, zablokované, deaktivované, správcovia, všetky.
- **Zoradenie:** registrácia alebo posledné prihlásenie, najnovšie alebo najstaršie; účty bez údaja sú vždy na konci.
  Posledné prihlásenie = posledné zadanie hesla v MAS alebo prihlásenie nového zariadenia (OAuth / starší login).
- **Stránkovanie** po 50 v URL (`?q=&stav=&zoradit=&strana=`). Účty sa načítajú raz za 15 s do pamäte a filtrujú tam;
  test s 5000 účtami. Zablokovať, odblokovať a nové heslo sa nezmenili, len po akcii vrátia na ten istý filter a stranu
  (`back` sa skladá znova len z povolených parametrov, nie je to otvorené presmerovanie).
- **Počty:** používatelia bez deaktivovaných, deaktivovaní zvlášť (servisný `psstadmin` sa nepočíta, ako v zozname),
  **online teraz** = rôzne nedeaktivované účty, ktorých aspoň jedno zariadenie bolo aktívne za 5 minút: MAS
  `oauth2_sessions`/`compat_sessions.last_active_at` (nekončené relácie) ∪ Synapse `devices.last_seen`. Presence sa
  nepoužíva (dá sa vypnúť a appky ju neposielajú spoľahlivo). Obnova každých 30 s cez `/admin/stats.json`; táto
  požiadavka nepredlžuje nečinnosť session (odhlásenie po 15 min ostáva), po 3 chybách sa obnova zastaví.
- Testy: `server/admin/test_app.py` (8, lokálne bez servera); na ostrom serveri overené v kontajneri admin vlastnou
  inštanciou aplikácie so session len v pamäti (prístup do /admin ostáva len pre gg, nič sa naň nemenilo).

**D114 — Rezervované mená (/admin → Rezervované mená) a MAS 1.29.0-psst2.** Správca pridá meno, ktoré ešte nemá účet;
kým je rezervované, nikto si ho nezaregistruje. Po odblokovaní sa dá normálne zaregistrovať — preto žiadny
deaktivovaný ani zástupný účet (ten by meno v Synapse spálil natrvalo).
- **Kde je zoznam:** dynamické dáta politiky MAS (admin API `POST /api/admin/v1/policy-data`, tabuľka `policy_data`
  v DB `mas`), kľúč `registration.banned_usernames.literals`. Overené v kóde MAS 1.29.0: dynamické dáta sa zlúčia so
  statickými z `config.yaml` (polia sa spoja, systémové mená admin, root, psst… ostávajú), politika sa prepne hneď pri
  uložení, pri štarte sa načíta z DB a potom každú minútu (`load_policy_factory_dynamic_data_continuously`). Zmena teda
  platí bez reštartu a prežije reštart (overené: reštart MAS → „Loaded dynamic policy data from the database“).
  Ostatné kľúče dynamických dát administrácia zachová. Kto a kedy meno pridal: `data/admin/notes.sqlite`.
- **Porovnanie** bez ohľadu na veľkosť písmen: MAS meno pri registrácii oreže a zmenší, administrácia ukladá malými
  (`@Meno:psst.pro` → `meno`). Kontroluje rovnaké pravidlá ako politika (znaky, nie len číslice, dĺžka).
- **Meno s účtom** (MAS vrátane deaktivovaných alebo Synapse) sa nerezervuje; administrácia povie stav účtu a odkáže
  na Zablokovať.
- **Rovnaká odpoveď ako obsadené meno:** samotná politika by vrátila chybu `policy`/`username-banned` (iný text aj kód
  v odpovedi) a GraphQL `usernameAvailable` by vrátil `INVALID` + `username-banned` — dalo by sa zistiť, že meno je
  rezervované. Patch `server/mas/psst-username-reserved.patch` (2 miesta, mení len hlásenie, rozhoduje stále
  politika): formulár → `FieldError::Exists` („Toto používateľské meno je už obsadené“), GraphQL → `TAKEN` bez kódov. Odpovede pre
  rezervované, obsadené aj systémové meno sú teraz bajtovo rovnaké. Ak by sa patch pri aktualizácii MAS stratil,
  rezervácia platí ďalej, len s textom „pravidlá servera zakazujú“.
- **Build:** mas-cli 1.29.0-psst2 = v1.29.0 + captcha patch (D91) + tento patch, zostavený na tomto Macu (x86_64,
  colima) `server/scripts/build-mas-local.sh` z upstream Dockerfile, bez GitHub Actions; release `mas-1.29.0-psst2`
  (SHA-256 `1dd6cecc…` v `mas/mas-cli.sha256`), image `psst-mas:1.29.0-psst2`. Workflow `mas-build.yml` aplikuje
  oba patche (pre prípad, že by sa stavalo na GitHube).
- Overené na ostrom serveri: rezervácia `qa-adm1-rez` → registrácia (POST /register, aj `QA-ADM1-REZ `) a GraphQL
  vracajú to isté ako obsadené `qa-adm1a`; po reštarte MAS stále rezervované; po odblokovaní je meno voľné (ostáva len
  captcha). Celú registráciu s hCaptcha automat na produkcii neprejde (D88) — to skúša človek.

**D115 — Značka GEOTON natrvalo namiesto GT.** Doplnok k dávke ADM-1, nahrádza „GT“ z D105.
- **Hneď (web):** úvodná stránka psst.pro SK/EN a stránka odkazov `/u/`, `/r/`: pätička „Powered by GEOTON“ (od D105
  tam bolo „© 2026 GT“, predtým „Powered by GT“). Súkromie, Podmienky, Zmazanie účtu, Podpora: „MACET, s.r.o. ·
  psst@psst.pro · © 2026 GEOTON“ — prevádzkovateľ MACET, s.r.o. ostáva. Element Web na app.psst.pro (b41): pätička
  prihlasovacích obrazoviek a Pomocník a O aplikácii „© 2026 GEOTON“ (`apps/web/src/utils/psstCopyright.ts`).
  Prihlasovacie stránky MAS a stránka na stiahnutie podpis GT nemali (overené), nemenili sa.
- **Od verzie 26.11.3 copyright „2026 GEOTON“ všade**; v appkách sa teraz nič nemení ani nestavia. Miesta na zmenu:
  iOS `LegalInformationScreen.swift` („© 2026 GT“), Android `features/preferences/impl/.../psst_strings.xml`
  (`psst_about_copyright`), desktop `apps/desktop/electron-builder.ts` `copyright` (macOS `NSHumanReadableCopyright`,
  Windows `LegalCopyright`). Desktop berie text v O aplikácii z rovnakej konštanty ako web, takže ďalší desktop build
  ho už bude mať.
- **Texty obchodov na budúcu verziu upravené:** `appstore-listing/FORMS.md` a `README.md` — pole Copyright
  `2026 GEOTON` od 26.11.3 (vo verzii 26.11.2 ostáva `2026 GT`, App Store Connect sa nemenil), `play-listing/{sk,en-US}/
  full-description.txt` — posledný riadok „© 2026 GEOTON“ (do Play Console sa nič neposlalo).

## Zálohy mimo servera (2026-11-29, dávka BKP-1)

**D116 — Denná šifrovaná záloha na Backblaze B2 (restic).** Lokálna záloha `backup.sh` (03:17, disk servera) ostáva;
pribudla kópia mimo servera, bez ktorej by strata servera znamenala stratu všetkého.
- **Nástroj:** restic 0.18.1 z oficiálneho archívu Ubuntu 26.04 (apt overuje podpisy, nainštalovaný len tento balík,
  bez upgrade). Repozitár `s3:s3.eu-central-003.backblazeb2.com/psst-zalohy-macet/ubuntu-tt` (súkromné úložisko,
  kľúč B2 obmedzený naň). Šifrovanie a kompresia robí restic na serveri, Backblaze vidí len šifrované bloky.
- **Tajomstvá:** `/etc/psst-backup/b2.env` a `/etc/psst-backup/restic.pass` (root, 600, priečinok 700) — mimo gitu,
  compose aj samotnej zálohy. Heslo repozitára (64 znakov) má majiteľ v `~/psst-keys/restic-psst.txt`. **Bez neho sa
  záloha nedá obnoviť.**
- **Obsah** (`server/scripts/offsite-backup.sh`): pg_dump Synapse a MAS za chodu (+ roly bez hesiel), konzistentná kópia
  `notes.sqlite` administrácie, celý `/opt/psst/server` (`.env`, `secrets/` vrátane podpisových kľúčov MAS a
  APNs/FCM, media store a podpisový kľúč Synapse, `data/config` — nginx vhosty, Synapse, MAS, LiveKit, coturn —,
  `data/admin`, certifikáty, web `app/`, `downloads/`, `www/`, patchnutá MAS), `/opt/psst/archive-macet-final`,
  `/etc/cron.d/psst` a jednotky timera. Rezervované mená sú v DB MAS (`policy_data`) aj v `notes.sqlite`. Bez
  `data/postgres` (živé súbory DB → namiesto nich dumpy), `backups/` (lokálne zálohy), logov a cache; obrazy Dockeru
  sa nezálohujú (stiahnu/zostavia sa). Volumes Dockeru majú len pracovné dáta certbota a prázdnu DB coturn (TURN
  používa zdieľané tajomstvo zo `secrets`) — vynechané. Iné psst dáta na serveri nie sú.
- **Plán:** systemd `psst-offsite-backup.timer` denne 03:30 + `RandomizedDelaySec=15min`, `Persistent=true` (dobehne
  po výpadku), potom `restic forget --prune --keep-daily 10 --keep-weekly 4`, v nedeľu `restic check`. Nice 10,
  zámok proti súbežnému behu. `deploy.sh` timer nainštaluje sám, ak prístupy existujú (`scripts/offsite-setup.sh`).
- **Stav v /admin** (len správca, gg): čas posledného behu, OK/chyba (aj ak je posledná záloha staršia ako 26 h),
  veľkosť, nové dáta, veľkosť úložiska, počet záloh, posledná kontrola; pri chybe aj posledná úspešná. Skript píše
  `data/admin/offsite-backup.json` (UID 10001), `--check` údaje zálohy nemení. Chybová vetva overená zlým heslom
  repozitára (stav do dočasného súboru).
- **Prvá záloha 29. 11. 2026:** 2547 súborov, 1,21 GB → 874 MB v B2 (komprimované, šifrované), 33 s; druhá o 5 min
  pridala 2 MB (deduplikácia).
- **Skúška obnovy** (`server/scripts/offsite-restore-test.sh`, ostrú DB nemení): restore celého snapshotu do
  `/var/tmp`, dočasný PostgreSQL 18.7 bez siete, `pg_restore` oboch dumpov → zhoda s ostrým serverom: Synapse 157
  používateľov (22 aktívnych), 30 miestností, 587 udalostí; MAS 157 účtov (22 aktívnych), 4 rezervované mená; podpisový
  kľúč Synapse, kľúče MAS a `.env` bajtovo rovnaké; 102 súborov médií. Dočasný kontajner aj priečinok zmazané.
- **Návod na obnovu celého psst na nový server:** `docs/OBNOVA.md`.

**D117 — healthcheck bez falošných chýb.** `scripts/healthcheck.sh` od 21. 11. občas hlásil „/privacy (/terms,
/delete-account, /download) neobsahuje …“, hoci stránky boli v poriadku: `printf | grep -q` pri `pipefail` — grep
po prvej zhode zavrie rúru, printf dostane SIGPIPE a celá podmienka zlyhá (rovnaká chyba ako v CI psst lab, L2).
Teraz `grep … >/dev/null` (dočíta vstup). Rovnako pri kontrole logov Sygnalu, kde by tá istá chyba naopak skryla
skutočnú chybu konfigurácie. Po oprave 9 behov za sebou bez chyby.

**D118 — Odkazy na Google Play a App Store na psst.pro (2026-11-29, dávka WEB-GP).** psst je od 29. 11. 2026 na
Google Play (`https://play.google.com/store/apps/details?id=eu.macet.psst`) a v App Store
(`https://apps.apple.com/app/id6836805351`).
- **Úvodná stránka SK/EN:** pod tlačidlami oficiálne lokalizované odznaky („Stiahnuť na App Store“ / „Download on the
  App Store“, „Získajte to na Google Play“ / „Get it on Google Play“; alt „Stiahnuť z Google Play“). App Store je prvý
  (pravidlo Apple pre viac odznakov), čierne verzie. Oba majú viditeľnú výšku 48 px; Google Play je 161 px široký a
  App Store 144 px (Google: rovnako veľký alebo väčší ako ostatné, min. 28 px, okraj ¼ výšky). PNG od Google majú
  priehľadný okraj, ten vyrovnávajú záporné okraje v CSS, súbory sa nemenia. Pod nimi je veta o ochranných známkach
  Apple a Google. V zozname platforiem pribudol iPhone.
- **Odznaky** sú uložené u nás (`www/assets/badges/`, zdroje v README; CSP bez cudzích domén):
  - Google: `play.google.com/intl/en_us/badges/static/images/badges/{sk,en}_badge_web_generic.png`;
  - Apple: `toolbox.marketingtools.apple.com/api/badges/download-on-the-app-store/black/{sk-sk,en-us}`;
  - pravidlá Google sú dnes na partnermarketinghub.withgoogle.com, stará adresa partnermarketing.google.com
    neexistuje.
- **Stránka na stiahnutie** (`scripts/downloads.py`):
  - iPhone má odznak App Store namiesto „Coming soon“ a je prvá;
  - Android má odznak Google Play a vetu (EN aj SK), že odporúčaná cesta je Google Play kvôli automatickým
    aktualizáciám a APK je pre telefóny bez Google Play;
  - priame stiahnutie APK sa nezmenilo: tlačidlo „Download APK“, ten istý súbor, `latest.json` bajtovo rovnaký;
  - odznaky sú vložené ako data: (CSP `/download` povoľuje `img-src 'self' data:`).
- **Náhľad pozvánky `/u/…`, `/r/…`:**
  - tlačidlo Android = „Stiahnuť z Google Play“ / „Get it on Google Play“;
  - nové tlačidlo „Android bez Google Play (APK)“ vedie na `download/#android`;
  - „Otvoriť v psst“ na Androide bez nainštalovanej appky vedie cez intent fallback na Google Play (predtým na
    stránku s APK).
- `site.css` a `link.js` majú `?v=118` (assets sa cachujú deň, staré CSS by nové odznaky zobrazilo v plnej veľkosti).
- Podpis „Powered by GEOTON“ sa nezmenil.
- **Overené naživo:** 34/34 (desktop, Pixel 7, iPhone 14; SK/EN; poradie a ciele odkazov, načítanie odznakov,
  pozvánka, intent), stiahnuté APK b58 má SHA-256 `f656f6b4…` rovnaký ako `release/latest.json`, obchody vracajú
  200, healthcheck OK. Záloha pred zmenou: `server/backups/web-pre-webgp-20261129T1359Z.tgz`.

**D119 — APK na stránke na stiahnutie nikdy nezaostáva za Google Play; testovací kanál psst lab (2026-11-29, dávka
WEB-APK).** Nahrádza voliteľné nahrávanie z D111.
- **Pravidlo:** APK na https://app.psst.pro/download nesmie zaostávať za verziou v Google Play ani za verziou
  poslanou do Google Play na kontrolu.
  - **Vydanie:** `scripts/android/sign-release.sh` vyžaduje `PSST_RELEASE_CHANNEL`:
    - `stable` (Play) → povinne `scripts/release/publish-android-page.sh`: nahrá APK arm64, armv7, x86_64 a AAB, každý
      stiahne cez HTTPS a porovná SHA-256, potom `check-download-page.py --android`;
    - `test` (psst lab) → testovací kanál;
    - `none` → len lokálne, nikdy nezverejnené, vyžaduje výstupný adresár.
  - **Pri zlyhaní:** `RELEASE-INCOMPLETE-b<N>.txt` a koniec s chybou. Do Play Console sa nahráva len AAB z vydania,
    ktoré skončilo „RELEASE COMPLETE“.
  - **Poistka:** CI *Download page check* (denne a pri zmene manifestov) porovná `release/latest.json` a
    `release/latest-test.json` so stránkou pre všetky súbory a oba kanály. Do D119 nekontrolovala x86_64 ani
    testovací kanál.
- **Identifikátor appky rozhoduje o kanáli:** `eu.macet.psst` len do stabilného, `eu.macet.psst.lab` len do
  testovacieho. Kontrolujú to `sign-release.sh` aj `upload-download.sh` (aapt2), takže testovací build nikdy neprepíše
  psst v telefóne.
- **Testovacia verzia (Android):**
  - samostatná sekcia na stránke s upozornením (SK a EN): psst lab je samostatná appka „psst lab“ s inou ikonou,
    inštaluje sa vedľa psst a nikdy ju neprepíše, prihlasuje sa zvlášť;
  - súbory `psst-lab-android-<dátum>-b<N>-{arm64,armv7,x86_64}.apk`, kanál `latest-test.json` na serveri a
    `release/latest-test.json` v gite (publish.py: platforma `lab-android`, adresár `dist/lab-android/`);
  - kým build neexistuje, stránka ukazuje „Zatiaľ žiadna testovacia verzia“. Build sa teraz nevyrábal.
  - **Pred prvým testovacím buildom treba v Androide dorobiť:**
    - variant `eu.macet.psst.lab` s názvom „psst lab“ a inou ikonou;
    - v `check-manifest.py` povoliť štítok „psst lab“ (dnes vyžaduje doslovne „psst“).
- **Archív:** server predošlé súbory už nemaže, presúva ich do `downloads/archive/` (nie sú na stránke; ponechajú sa 2
  staršie buildy na súbor). b58 (arm64, armv7, AAB) je tam.
- **Zverejnené 29. 11. 2026 cez `publish-android-page.sh`:** 26.11.2 b59 ako „Aktuálna verzia“ — arm64
  `77f60a2b…`, armv7 `cb0b8530…`, x86_64 `a0d38036…` (na stránke prvýkrát), AAB `d9a23ca1…`. `release/latest.json`
  android = b59.
- Odkazy na App Store a Google Play ani „Powered by GEOTON“ sa nemenili.

**D120 — macOS b40 na stránke; pravidlo D119 aj pre desktop; testovací kanál Androidu bez variantu lab
(2026-11-29, dávka WEB-MAC).**
- **macOS 26.11.2 b40 zverejnený ako aktuálna verzia pre Mac** (`psst-macos-20261128-b40.dmg`, SHA-256
  `cc69d2d3…`); b38 je v `downloads/archive/`.
  - **Overenie pred zverejnením:** `codesign --verify --strict` (DMG) a `--deep --strict` (app) OK; `spctl` DMG
    (primary-signature) aj app (exec) „accepted, Notarized Developer ID“ (Developer ID Application: GexPay, SE,
    MHV67VMY8T); `xcrun stapler validate` OK pre DMG aj app; `webapp.asar` neprázdny.
  - **Stránka:** označila build ako podpísaný (D69), návod na nepodpísanú appku zmizol.
  - **Naživo:** DMG stiahnutý zo stránky má rovnaký SHA-256 ako `release/latest.json`. S príznakom karantény
    (ako pri stiahnutí z prehliadača) ho Gatekeeper prijal a `syspolicy_check distribution` hlási „ready for
    distribution“.
- **Pravidlo pre desktop:** stránka nikdy nesmie ponúkať starší hotový a overený build macOS ani Windows než najnovší.
  - `scripts/desktop/build-mac-local.sh` vyžaduje `PSST_NOTE` a na konci vždy spustí `publish.py` a
    `scripts/release/publish-desktop-page.sh`.
  - Ten pred nahratím overí podpis, notarizáciu, staple a `webapp.asar`. Neoverený build nenahrá
    (`RELEASE-INCOMPLETE-macos-b<N>.txt`, exit 1), overený nahrá, skontroluje SHA-256 cez HTTPS, označí ako podpísaný
    a spustí `check-download-page.py --desktop`.
  - Windows sa stavia len v CI, ktoré build nahrá po každom behu na `main` (job *Publish to app.psst.pro/download*).
    Denná kontrola v CI porovnáva `release/latest.json` vrátane macOS a Windows.
- **Testovací kanál Androidu (mení D119):** variant `eu.macet.psst.lab` sa nerobí.
  - Testovacie APK má rovnaký identifikátor ako psst (`eu.macet.psst`), od ostrého buildu ho odlišuje značka `-test`
    vo versionName (napr. `26.11.3-test-b60+…`).
  - Súbory `psst-test-android-<dátum>-b<N>-<abi>.apk`, `dist/test-android/`, `release/latest-test.json`.
  - `sign-release.sh` a `upload-download.sh` kontrolujú: identifikátor vždy `eu.macet.psst`; build so značkou `-test`
    len do testovacieho kanála (nikdy do stabilného ani do Play), build bez značky len do stabilného.
  - Pri testovacej verzii je na stránke upozornenie: „Nainštaluje sa len na telefón bez psst z Google Play;
    odinštalovanie psst zmaže rozhovory a kľúče v telefóne.“ (EN: „It installs only on a phone without psst from
    Google Play; uninstalling psst deletes the conversations and keys on the phone.“). Kým build neexistuje, platí
    „Zatiaľ žiadna testovacia verzia“.
  - **Technická poznámka:** ak Play podpisuje naším kľúčom (PEPK, `play-listing/FACTS.md`, odtlačok `3A:64…`), Android
    by testovací build s vyšším versionCode nainštaloval ako aktualizáciu cez psst z Play. Ak Play podpisuje vlastným
    kľúčom Google, inštalácia zlyhá a psst treba odinštalovať (stratia sa dáta). Upozornenie platí pre oba prípady.
  - **Pred prvým testovacím buildom:** build Androidu musí vedieť vložiť značku `-test` do versionName (dnes ju nevloží).

## psst 26.12 — funkcie z psst lab na všetkých platformách (dávka R-2612, od 2026-11-29)

**D121 — Opravy pred 26.12 (časť B).**
- **Povinné hardvérové funkcie na Androide (Google Play):**
  - Problém: `aapt2 dump badging` b59 ukázal oproti b54 dve nové povinné funkcie, ktoré si Play odvodí z oprávnení —
    `android.hardware.bluetooth` (z `BLUETOOTH`/`BLUETOOTH_ADMIN` ≤ API 30, LoRa D100) a `android.hardware.location`
    (z oprávnení na polohu, D97). `bluetooth_le`, kamera a mikrofón už boli `required="false"`. Play by psst neponúkol
    zariadeniam bez Bluetooth alebo bez polohy.
  - Oprava (psst-android `r2612/fixes`): `uses-feature` `bluetooth`, `location`, `location.gps` a `location.network`
    sú `required="false"`.
  - Poistka: `scripts/android/check-manifest.py` odmietne APK, ktoré podľa badging vyžaduje inú funkciu než
    `faketouch` (ako b54). Na b54 prejde, na b59 zlyhá presne na týchto dvoch funkciách.
- **Testovacie buildy:** `Versions.kt` pridá pri `PSST_TEST=1` do versionName značku `-test`
  (`26.12.0-test-b<N>+dátum`); CI `android.yml` má vstup `test`. Číslo buildu (beh CI) len rastie, takže versionCode
  testovacieho buildu je vyšší než každého staršieho ostrého. Smerovanie do kanála zabezpečujú `sign-release.sh` a
  `upload-download.sh` podľa značky (D120).
- **Kľúč v Google Play:**
  - Podľa majiteľa Play podpisuje naším kľúčom `3A:64:28:CF…:38:99`.
  - Overené: `assetlinks.json` na psst.pro obsahuje len tento odtlačok, Google Digital Asset Links API pre
    `eu.macet.psst` s ním vracia `linked: true` a AAB b59 je ním podpísaný.
  - Samotný kľúč Play App Signing som nevidel (Play Console).
  - Preto sa testovacie APK nainštaluje ako aktualizácia cez psst z Play. Upozornenie pri testovacej verzii je teraz:
    „Nainštaluje sa ako aktualizácia cez psst. Späť na staršiu ostrú verziu sa dá len odinštalovaním (zmaže
    rozhovory v telefóne).“ (EN obdobne). Nasadené 29. 11. 2026, záloha `downloads-pre-r2612-20261129T1516Z.tgz`.
- **Copyright „© 2026 GEOTON“ od 26.12:**
  - Android `psst_about_copyright`; desktop `electron-builder.ts` (psst-web `88fed97`); iOS
    `LegalInformationScreen` vo vetve 26.12.
  - Texty `appstore-listing/` a `play-listing/` už pripravené (D115), uvedené „od 26.12“.
- **Verzia:** Android 26.12.0 (`versionMonth` 12, `versionReleaseNumber` 0).

**D122 — Jedna verzia pre všetky platformy, mení sa naraz.** Od 26.12 má každá platforma tú istú verziu
**26.12.0** (zobrazuje sa „26.12“).
- **Kde platí:**
  - iOS `CFBundleShortVersionString`;
  - Android versionName `26.12.0-b<N>+dátum` (testovací `26.12.0-test-b<N>+…`; versionCode len rastie);
  - web `26.12.0-b<N> (dátum)` (predtým číslo upstreamu 1.12.35);
  - macOS a Windows desktop (`-c.extraMetadata.version`, predtým 1.12.35);
  - stránka na stiahnutie a `latest.json` (pole `version`, na stránke „26.12 · build b<N>“).
- Číslo buildu má každá platforma vlastné. Zdroj je súbor `VERSION` v koreni repa.
- **Poistka:** `scripts/release/check_version.py` vyčíta verziu z APK/AAB (versionName), IPA a DMG (Info.plist; na
  Linuxe cez 7z), MSI (ProductVersion, msitools) a z webu (súbor `version`). Odmietne build s inou verziou v
  `publish.py`, `sign-release.sh`, `upload-download.sh` (pred každým nahratím na stránku) a v CI (`ios-release.yml`
  gate, `web-desktop.yml` berie verziu z `VERSION` toho istého commitu a pred nahratím doinštaluje msitools a 7z).
  Overené: na buildoch 26.11.2 (APK, AAB b59, DMG b40, web b41, IPA b10) kontrola správne zlyhá.

**D123 — GIF proxy pre desktop: CORS len pre vector://vector.**
- Desktop (Electron) volá `/gif/search`, `/gif/media/…` a `/gif/thumb/…` z pôvodu `vector://vector`, prehliadač
  preto posiela predbežnú požiadavku OPTIONS bez tokenu. nginx na ňu odpovie 204 s
  `Access-Control-Allow-Origin: vector://vector`, `Allow-Headers: Authorization`, `Allow-Methods: GET, OPTIONS`;
  odpovede GET nesú ten istý ACAO. Iný pôvod (app.psst.pro je same-origin) nedostane nič.
- Token sa ďalej overuje cez whoami pri každom GET (bez tokenu 401), iné metódy 403 (`limit_except GET OPTIONS`).
- Šablóna `server/templates/nginx/psst.conf`; nasadené so zálohou `config-pre-d123-20261129T1625Z.tgz`, overené.

**D124 — psst 26.12: funkcie L2 z psst lab v ostrej psst (iOS).** Vetva psst-ios `r/26.12` z `psst` obsahuje celé L2
z `lab/telegram` (balíky PsstRooms, PsstContent, PsstTools, PsstOrganize, PsstHistory, PsstContacts, napojenie v appke,
oprava LiveLocationManager L2-17) bez variantu lab.
- Ostáva bundle eu.macet.psst, názov psst, ikona, push, NSE, Share extension, App Group, universal links a poloha na
  pozadí. Oprava L2-16 (notifikácia vždy na hlavnom vlákne) je zachovaná.
- Súkromná miestnosť vlastných mien sa v ostrej psst volá „psst: súkromné nastavenia“. Rozpoznáva sa a skrýva podľa ID
  z account data `eu.macet.psst.private_store`, nie podľa názvu, takže psst lab a psst zdieľajú dáta jedného účtu.
- Vlákna (`threadsEnabled`) sú predvolene zapnuté aj v ostrej psst (témy, komentáre kanálov).
- Testy: `swift test` 6 balíkov L2, 305 testov; CI ios.yml (build + simulátor) prešlo.

**D125 — Testovacie vektory L2 (v1).** `vectors/psst-l2-vectors-v1.json` generujú priamo kodeky iOS (typ udalosti,
state key / typ account data, presný obsah, výsledok parsovania chybných vstupov). Android a web sa testujú proti nim.
Udalosti médií tvorí Rust SDK, preto sú len ilustračné. Okrúhle video sa rozpozná podľa `info.circle`,
`org.matrix.msc4546.circle` aj `eu.macet.psst.round_video`.

**D126 — psst 26.12 na Androide.** Moduly `libraries/psstl2a` + `features/psstl2a` (1, 2, 4, 6, 7, 8) a
`libraries/psstl2b` + `features/psstl2b` (3, 5, 9–12). Kodeky sú čisté JVM preklady balíkov iOS, overené ich príkladovými
JSON a vektormi D125. Ostatné obrazovky upstreamu len pridávajú riadok alebo sekciu.
- **Kanály a témy:** stavy `eu.macet.psst.channel` / `channel_discussion` / `topics`, komentáre a témy sú vlákna Element.
  Karta „Všetky“ medzi témami chýba (web ju má).
- **Zoznamy úloh:** odškrtnutie = reakcia „✅ text“, pridanie „➕ text“. Pri odškrtnutí sa ukáže localpart, nie meno.
- **Uložené, priečinky, zákaz preposielania:** account data a stav v rovnakom formáte ako iOS. Ponuka správy si stav
  zákazu preposielania overí na serveri (D128).
- **Okrúhle video:** CameraX predná kamera (SD, inak najbližšia kvalita), Media3 Transformer 384×384 H.264 1 Mb/s +
  AAC. Prijaté sa kreslia v kruhu a prehrajú sa v prehliadači médií, nie priamo v bubline.
- **Hlasová správa:** strih Ogg/Opus po paketoch (20 ms) bez prekódovania.
- **Naplánované správy:** šifrované rozhovory = šifrovaný súbor v telefóne, odoslanie časovačom v popredí a cez
  WorkManager v termíne; ak sa neodošle, príde upozornenie bez textu. Nešifrované = MSC4140, 10 výskytov dopredu.
- **Lokálne vyhľadávanie:** index SQLCipher (náhodný kľúč v Keystore, mimo záloh), predpony slov bez diakritiky.
  Rozhovory s miznúcimi správami sa neindexujú. Správa prijatá mimo otvoreného rozhovoru sa zaindexuje až po jeho
  otvorení.
- **Vymazanie histórie:** rovnaká značka ako iOS. Značka z iného zariadenia sa číta pri otvorení rozhovoru a pri štarte.
  Stránkovanie dozadu sa na hranici zastaví.
- **Vlastné mená:** tá istá súkromná miestnosť ako iOS (D124). Mená sa neuplatnia v zmienkach, citátoch ani upozorneniach.
- Priame volania klient–server (room account data, `/messages`, redakcie, MSC4140, GIF proxy) idú s tokenom relácie len
  na domovský server a na `app.psst.pro/gif`.

**D127 — psst 26.12 na webe a desktope.** Formát udalostí, stavov a account data je bajtovo zhodný s iOS (testy
s príkladmi zo Swift testov a vektormi D125).
- **Kanály:** špecifikácie ako `PsstChannelSpecs` (E2EE, `events_default` 50, diskusia s `restricted` vstupom). Pri
  otvorení kanála sa web pripojí do diskusie. „Komentovať“ vytvorí kotvu (najskoršia vyhráva) a otvorí jej vlákno.
- **Témy:** karty nad časovou osou, téma = vlákno s koreňom „📌 Názov“. Témy sa berú z načítaných vlákien.
- **Zoznamy úloh, Uložené, priečinky, zákaz preposielania:** ako iOS. Zákaz skryje Preposlať, Zdieľať, Kopírovať,
  Uložiť a sťahovanie médií. Text pravdivo hovorí, že iné Matrix aplikácie ho ignorujú a snímke obrazovky nezabráni.
- **Okrúhle video:** nahráva sa z webkamery len tam, kde prehliadač vie MP4/H.264. Inde sa len zobrazuje a dialóg to
  povie. Hlasová správa sa dá orezať (Ogg/Opus po 20 ms).
- **Naplánované správy:** nešifrované cez MSC4140. Šifrované čakajú v úložisku prehliadača a odídu, len kým je psst
  otvorená; web ani desktop neposielajú na pozadí a UI to hovorí.
- **GIF-y:** cez `/gif/*` s Matrix tokenom, zobrazené cez `blob:`; desktop potrebuje CORS (D123).
- **Vyhľadávanie:** len v pamäti (nič dešifrované sa neukladá), pokrýva to, čo okno od otvorenia načítalo.
- **Vymazanie histórie:** hranica sa číta z room account data, platí aj z iného zariadenia; desktop maže aj zo Seshatu.
- **Vlastné mená:** len v pamäti, pri štarte sa načítajú zo súkromnej miestnosti (D124).

**D128 — Test medzi platformami 26.12 a opravy.** Živý test web ↔ Android na ostrom serveri s dočasnými účtami
qa-2612-a/b/c (funkcie 1–12 a hovor, oboma smermi). Nájdené a opravené:
- **web:** „Nový kanál“ padal a zoznam úloh sa neodoslal, lebo dialóg z `Modal.createDialog` nemá MatrixClientContext.
  Klient sa teraz berie z `MatrixClientPeg`.
- **web:** „Zrušiť naplánovanú správu“ a „Upraviť meno → Uložiť“ nerobili nič, lebo `Modal.createDialog` nahradí
  `onFinished` volajúceho. Výsledok sa teraz číta z `finished`.
- **Android:** po orezaní hlasovej správy sa odoslal pôvodný súbor. `TextComposer` si pamätá obsluhu tlačidla Odoslať
  z prvého náhľadu, preto prezentér teraz číta nahrávku z vždy aktuálneho stavu.
- **Android:** okrúhle video nenahralo nič: predná kamera bez režimu SD alebo zariadenie bez prednej kamery
  (emulátor). Pridaná náhradná kvalita a zadná kamera, chyba kamery sa ukáže. Overené na emulátore (nahraté, odoslané).
- **Android:** zákaz preposielania zmenený na inom zariadení sa prejavil až po otvorení nastavení miestnosti.
  Ponuka správy sa teraz otvorí s uloženou hodnotou a po odpovedi servera (do 2 s) sa prestaví.
- Ku každej oprave webu a hlasovej správy a zákazu preposielania je regresný test, ktorý bez opravy zlyhá. Opakovaný
  živý test: všetky opravy prešli.

**D129 — psst 26.12 stabilná pre Android a zlúčenie vetiev (R-2612-STABLE).**
- **Zlúčenie:** `r/26.12` je v hlavných vetvách `psst` forkov psst-ios (73baea4), psst-android (c16ca764) a psst-web
  (c10a945). Fast-forward bez konfliktov: vetvy `psst` od odbočenia nemali žiadny vlastný commit. Lokálny commit
  88fed97 (copyright desktopu) bol už súčasťou `r/26.12`.
- **Číslo buildu Androidu:** lokálne buildy b59, b60 (test) a b61 (stabilný) zabrali čísla, ktoré by CI dosiahlo.
  CI preto čísluje `run_number + 3` (ďalší beh b62) a skončí chybou, ak číslo nie je vyššie než zverejnený Android
  build v `release/latest*.json`. Pravidlo je v BUILD.md (Verzovanie).
- **Stabilný 26.12.0 b61:** lokálny build, versionName `26.12.0-b61+2026-12-01`, versionCode 21000061x, podpis
  3A:64:28:CF…, povinná funkcia len `faketouch` (Bluetooth a poloha nepovinné, ako b54), kontrola vyhľadávania (D84)
  prešla. APK a AAB sú na stránke v stabilnom kanáli (b59 do archívu), testovací kanál ostáva b60. AAB je v
  `dist/android/` na nahratie do Play Console majiteľom; nič sa do Play Console neposlalo.

**D130 — Komunity (Matrix Spaces) v 27.01 (R-2701 A).** „Komunita“ je štandardný Matrix space; spoločný formát
pre iOS, Android a web je bajtovo zhodný (testy na každej platforme podľa rovnakých JSON príkladov).
- **Vytvorenie:** `createRoom` s `creation_content.type = m.space`, `visibility: private`, prístup `public`
  („kto má odkaz“) alebo `knock` („na schválenie“), úrovne práv: písanie a stav 100, pozývanie 0 (pri `public`)
  alebo 100. Zakladateľ sa do `users` nezapisuje: miestnosti verzie 12 (predvolené na psst.pro) to odmietnu, server
  mu dá práva tvorcu sám. Server pridá space `m.room.encryption` (`encryption_enabled_by_default_for_room_type`)
  a pri `private_chat` aj `guest_access: can_join`. Hostia sú na psst.pro vypnutí (`allow_guest_access: false`) a
  space nenesie správy, takže to nič nemení.
- **Oznámenia:** ku každej komunite sa hneď vytvorí kanál „Oznámenia“ / „Announcements“ s diskusiou na komentáre,
  podľa existujúceho formátu kanála (L2-A). Je šifrovaný a píšu doň len používatelia s úrovňou ≥ 50, teda
  správcovia. Vstup má `restricted` pre členov space. Space ho označuje v stave
  `eu.macet.psst.community` `{"announcements":"!…","version":1}`; v `m.space.child` má `order "0"` a
  `suggested`.
- **Skupiny a kanály:** `m.space.child` v space a `m.space.parent` (`canonical`) v miestnosti. Nová skupina je buď
  „pre členov komunity“ (`restricted` na space – vstup jedným ťuknutím), alebo „súkromná – na schválenie“
  (`knock` – žiadosť schvaľuje správca pozvánkou). Existujúca skupina s `invite` sa dá pri pridaní sprístupniť
  členom.
- **Správa:** správca komunity = úroveň 100 v space. Pridanie a odobranie správcu sa prenesie aj do miestností
  komunity, kde to práva dovolia; inému správcovi s úrovňou 100 Matrix úroveň znížiť nedovolí, a appka to
  zobrazí. „Odstrániť z komunity“ ho vyhodí zo všetkých miestností komunity, kde to práva dovolia, potom zo
  space; miestnosti, kde to nešlo, appka vypíše.
- **Zoznam rozhovorov:** filter/karta „Komunity“ so súčtom neprečítaných; ťuknutie otvorí komunitu (Oznámenia,
  moje, ostatné s tlačidlom Pridať sa / Požiadať o vstup). Zoskupenie hlavného zoznamu pod nadpisy komunít v 27.01
  nie je (na všetkých platformách ◐).
- **Odkaz:** `https://psst.pro/c/<space>?via=psst.pro` (kódovanie ako D111). Aplikácie berú aj `/r/` na space.
  Stránka psst.pro/c/ ukáže názov, popis a počet členov z verejného súhrnu (MSC3266, len pre `public`/`knock`).
  AASA má `/c/*`, Android App Links `/c/`. Náhľad Open Graph je rovnaký ako pri `/r/`.
- **Súkromie – pravdivo:** štruktúra space sú metadáta, ktoré server vidí ako pri každom Matrix space:
  - existenciu komunity, jej názov, popis a ikonu (stav a médiá miestnosti nie sú šifrované – rovnako ako názvy
    skupín doteraz);
  - ktoré skupiny a kanály do nej patria, ich pravidlá vstupu, kto je členom, kto žiada o vstup a kto bol
    odstránený;
  - príznaky a ID udalostí v stavoch `eu.macet.psst.community` a `eu.macet.psst.welcome`.

  Obsah správ, komentárov, uvítacích správ ani zdroj preposlaných príspevkov server nevidí (E2EE). Žiadny nový
  serverový proces.
- **Staršie verzie** (26.12, Element) vidia komunitu ako space alebo jej miestnosti ako bežné skupiny a kanály;
  nové typy udalostí ignorujú.

**D131 — Kanály v 27.01 (R-2701 B).**
- **Uvítacia správa:** šifrovaná udalosť `eu.macet.psst.welcome` `{"body":…,"version":1}` a stav
  `eu.macet.psst.welcome` `{"enabled":true,"event_id":"$…","version":1}` (len príznak a ID). Pri komunite sa
  ukladá do jej Oznámení. Kľúče Megolm z času pred vstupom nový člen nedostane, preto zariadenia správcov
  (úroveň ≥ 50, psst ≥ 27.01) po vstupe nového člena správu znova pošlú: s náhodným čakaním 5–60 s, najviac raz za
  10 min na miestnosť a zariadenie, s `repost_of`. Nový člen ju uvidí ako kartu (nie je neprečítaná, nenotifikuje,
  zavretie sa pamätá lokálne); ostatní ju nevidia. Kartu dostane len člen, ktorý vstúpil až po nastavení správy;
  kto bol v miestnosti už vtedy, ju nedostane ani z opakovaného odoslania (oprava z testu, všetky platformy).
  - **Obmedzenie:** karta sa objaví, až keď bolo po vstupe online zariadenie niektorého správcu s 27.01. Na iOS
    to musí byť pri otvorenej miestnosti.
  - Žiadny bot ani serverový proces.
- **Počet odberateľov, stlmenie a odkaz** sú v detaile kanála. Počet odberateľov sú pripojení členovia, so
  slovenskými tvarmi (1 odberateľ, 2–4 odberatelia, 5+ odberateľov).
- **Preposlanie príspevku z kanála** pridá do šifrovaného obsahu `eu.macet.psst.forwarded_from`
  `{"event_id","room_id","version":1,"via"}` (kľúče zoradené). Text a oznámenie dostanú navyše pätičku
  „— <kanál>: https://psst.pro/r/…/$…“. Príjemca vidí „Preposlané z …“. Kanál so zákazom preposielania (L2) ho
  stále blokuje.
- **Počet komentárov** pod každým príspevkom (0 → „Komentovať“, 1 komentár, 2–4 komentáre, 5+ komentárov) zo
  súhrnu vlákna kotvy, aktualizuje sa naživo.

**D132 — Obmedzenia z 26.12 dotiahnuté (R-2701 C).**
- **Android:**
  - okrúhle video sa prehrá priamo v kruhovej bubline (media3, ťuknutím prehrať/pozastaviť, kruh priebehu, naraz
    len jedno);
  - témy majú prvú kartu „Všetky“ (aj iOS premenovaný z „Všetko“);
  - vlastné mená sa ukazujú v zmienkach (pilulky, návrhy) a ako odosielateľ v notifikáciách, z lokálnej šifrovanej
    kópie, bez siete. Do správ sa vlastné meno nikdy neposiela, zmienka nesie len Matrix ID.
- **Web/desktop:**
  - okrúhle video sa prehrá v kruhu vo všetkých rozloženiach, vláknach, kanáloch aj vo výsledkoch hľadania;
  - nahrávanie funguje v Chrome/Edge, Safari 14.1+ a v desktopovej appke. Firefox nahráva len WebM (iPhone ho
    neprehrá), preto je tam položka vypnutá s vysvetlením;
  - vyhľadávanie prežije obnovenie stránky: index je v IndexedDB `psst-search`, každý záznam je AES-GCM s náhodným
    IV a kľúčom CryptoKey, ktorý sa nedá exportovať (na účet a zariadenie). Pri odhlásení sa databáza zmaže, bez
    IndexedDB/WebCrypto ostáva v pamäti ako v 26.12.

**D133 — Vysielačka (push-to-talk) v 27.01 (R-2701 F).**
- **Zapnutie a miestnosť:** správca (úroveň ≥ 50) zapne vysielačku v skupine alebo kanáli komunity. Stav
  `eu.macet.psst.ptt` `{"enabled":true,"room_id":"!…","version":1}` ukazuje na samostatnú skrytú miestnosť:
  - typ `eu.macet.psst.ptt`, `restricted` pre členov rodičovskej miestnosti, šifrovaná, história `joined`;
  - stav `eu.macet.psst.ptt_room` `{"parent":…,"version":1}`;
  - bez `users` v právach (room v12).

  Vďaka tomu vysielačka nikdy nevyzerá ako prebiehajúci hovor v skupine. 27.01 túto miestnosť skrýva vo všetkých
  zoznamoch, vyhľadávaní aj cieľoch preposlania; staršie verzie do nej nevstúpia, a tak ju nevidia.
- **Pripojenie:** pripojenie jedným ťuknutím nastaví pre miestnosť pravidlo upozornení `{"actions":[]}`, vstúpi do
  miestnosti a pripojí sa do relácie MatrixRTC so stlmeným mikrofónom.
- **Médiá:** cez existujúci Element Call widget s naším LiveKitom (call.psst.pro), rovnaké E2EE ako hovory, len zvuk,
  nič sa nenahráva. Element Call 0.28 sa nedá spustiť stlmený, preto appky stlmia mikrofón hneď
  (`io.element.device_mute`), Android do potvrdenia stlmí mikrofón systémovo.
- **Slovo:** šifrované udalosti `eu.macet.psst.ptt_floor` `{"action":"take"|"release","seq":…,"version":1}`.
  - Podržanie = take + odtlmenie + krátky tón, pustenie = release.
  - Hovorí vždy len jeden. Kto stlačí, keď hovorí iný, počuje obsadzovací tón.
  - Pri súbehu vyhráva skorší `origin_server_ts`.
  - Vysielanie trvá najviac 60 s.
- **iPhone:**
  - framework PushToTalk (systémové tlačidlo, zamknutá obrazovka). Entitlement `com.apple.developer.push-to-talk`
    a `UIBackgroundModes push-to-talk`. Capability Push to Talk sa cez ASC API zapnúť nedá, zapol ju workflow
    *iOS provision* (automatický podpis, ako D53); App Store profil pre `eu.macet.psst` je nový (s push-to-talk) a
    je v secrete `IOS_PROVISIONING_PROFILES_BASE64`.
  - Prebudenie: po take klient zavolá `POST chat.psst.pro/_psst/ptt/wake`. psst-wake (D68) overí token,
    členstvo a typ miestnosti a pošle cez Sygnal APNs push typu `pushtotalk` (topic `eu.macet.psst.voip-ptt`,
    app `eu.macet.psst.ptt`) na PTT tokeny ostatných členov. Tokeny iPhony registrujú cez `/_psst/ptt/register`;
    nie sú to Synapse pushery, ležia v `data/ptt` (600).
  - Sygnal 0.15.1 typ `pushtotalk` nepoznal: vlastný obraz `server/sygnal/Dockerfile` pridáva len túto jednu
    hodnotu. Žiadny nový verejný port, nginx iba nová cesta na chat.psst.pro.
  - Zvuk beží vo WebKite (Element Call). Či ide aj na pozadí a pri zamknutej obrazovke, nie je overené na
    zariadení. Ak nie, platí ◐: príjem a vysielanie len pri otvorenej appke.
- **Android:** foreground služba typu microphone s trvalou notifikáciou „Vysielačka aktívna – <skupina>“ a
  tlačidlami Hovoriť/Odpojiť, funguje na pozadí aj pri zamknutej obrazovke, kým je pripojená. Nové povolenia
  netreba; Play deklarácia je v `play-listing/DECLARATIONS.md` §2a′.
- **Web/desktop:** funguje, kým je okno otvorené; hovorí sa podržaním tlačidla alebo medzerníka (mimo textového
  poľa).
- **Metadáta – pravdivo:** server vidí, že skupina má vysielačku, jej miestnosť a členov, kto je pripojený a kedy
  (MatrixRTC členstvo, zoznam účastníkov LiveKitu), kedy a kto preberá a púšťa slovo (čas a odosielateľ
  šifrovaných udalostí a žiadostí o prebudenie) a PTT tokeny iPhonov na miestnosť. LiveKit vidí, kto a kedy
  vysiela zvuk. Obsah zvuku server nevidí (E2EE) a nenahráva ho.

**D134 — Testy a vydanie 27.01.0 (R-2701 D, E, F).**
- **Test medzi platformami:** živý test na ostrom serveri, Android 27.01 (emulátor) ↔ web 27.01, dočasné účty
  qa-2701-a/b/c, oboma smermi. Komunity (vytvorenie, náhľad /c/, pripojenie jedným ťuknutím, schválenie žiadosti,
  Oznámenia len pre adminov, admini, odstránenie z celej komunity), kanály (odberatelia, stlmenie, odkaz, preposlanie
  so zdrojom a zákazom preposielania, počty komentárov, uvítanie) a časť C: ✔. Nájdené a opravené: v12 odmieta tvorcu
  v `users` (všetky platformy), slovenský plurál na webe, nová skupina vo verejnej komunite bola verejná, Android pri
  pridaní existujúcej skupiny nemal „otvorené pre členov“, „Priestory“ → „Komunity“, uvítanie sa ukazovalo
  existujúcim členom, okrúhle video na webe sa nedalo nahrať klávesnicou. Ostáva ◐: zoznam „Všetky“ nie je
  zoskupený podľa komunít (filter áno), meno-prezývka v notifikácii Androidu overená len testom (emulátor bez FCM).
- **26.12:** web 26.12 aj Android 26.12.0-test-b60 ukážu komunitu ako priestor so skupinami a kanálmi, bez chýb.
  APK b61 sa na emulátor nedalo nainštalovať cez b60 s iným podpisom (test, nie chyba vydania).
- **Vysielačka:** web ↔ Android oboma smermi ✔ (zapnutie adminom, pripojenie, držanie = vysielanie, jeden hovoriaci,
  „Hovorí X“, tóny, vypnutie na diaľku, Android na pozadí a v Doze s notifikáciou „Vysielačka aktívna“). Oneskorenie:
  web → Android stlačenie → udalosť 246–443 ms, stlačenie → zvuk 310–594 ms (prvé stlačenie po pripojení ~1,1 s);
  Android → web stlačenie → „Hovorí“ 557–594 ms. Zvuk Android → web ◐ (mikrofón emulátora ticho). Opravené: tvorca
  na webe opúšťal miestnosť vysielačky (v12 restricted potrebuje pozývajúceho), vypnutie neodpojilo, pomalé
  zavesenie, Android nezachytil vypnutie z iného zariadenia. iPhone nebol testovaný: lokálne nie je Xcode ani
  simulátor a nie je zariadenie; iOS b12 je zostavený v CI.
- **Server:** pred zmenami záloha (www, PTT, celá záloha), po zmenách overené prihlásenie, registrácia s hCaptcha,
  správy, LiveKit, healthcheck a chránené účty. Po teste záloha `backups/qa-pre-cleanup-r2701`, 27 QA miestností
  (len s qa-2701 členmi) zmazaných s purge, účty qa-2701-a/b/c deaktivované.
- **Buildy:** iOS 27.01.0 b12 v TestFlighte (interná skupina psst, nie na kontrolu); Android test b62 v testovacom
  kanáli stránky; Android stabilný b63 (APK + AAB) len v `dist/android-27.01.0-b63`, nezverejnený — pred nahratím
  do Play Console ho treba dať aj do stabilného kanála stránky (D119); web b44 nasadený; macOS b44 (podpísaný,
  notarizovaný) a Windows b42 (CI beh 40, nepodpísaný) na stránke na stiahnutie.
- **GitHub Actions:** použitých 6 zo 6 behov (iOS kontrola ×2, ios-provision pre Push to Talk, iOS vydanie ×2 —
  prvé zastavila brána D122, lebo vzdialený main mal ešte 26.12.0 — a web-desktop pre Windows). CI Androidu čísluje
  `run_number + 6` (BUILD.md).
- **check_version:** MSI ProductVersion je číselná a stratí úvodnú nulu (27.01.0 → 27.1.0.0); MSI sa teraz
  porovnáva číselne.

**D135 — iOS: účelové texty (ITMS-90683) a zápis verzie 27.01.0 (R-2701-FIX).**
- **Príčina ITMS-90683:** binárka volá `CLLocationManager.requestAlwaysAuthorization` (správca živej polohy z
  upstreamu, `LiveLocationManager`), preto Apple chce `NSLocationAlwaysAndWhenInUseUsageDescription`, hoci psst
  sama žiada len povolenie „Pri používaní“ (`requestAlwaysAuthorizationIfPossible` nikto nevolá). Kľúč je doplnený
  v Info.plist a v `en`, `en-US`, `sk` InfoPlist.strings. Texty polohy hovoria pravdivo: len keď ju používateľ sám
  zdieľa (aj živo), len účastníkom rozhovoru, šifrovane end-to-end — okrem verejných kanálov, tie šifrované nie sú
  (D65).
- **Revízia citlivých API (app aj NSE a ShareExtension):**

  | API | Kde sa používa | Kľúč |
  |---|---|---|
  | kamera | výber média, QR prihlásenie, okrúhle video, videohovory | `NSCameraUsageDescription` |
  | mikrofón | hlasové správy, hovory, vysielačka | `NSMicrophoneUsageDescription` |
  | uloženie do Fotiek | — | `NSPhotoLibraryAddUsageDescription` |
  | poloha | — | `NSLocationWhenInUseUsageDescription`, nový `…AlwaysAndWhenInUse…` |
  | Face ID | zámok aplikácie | `NSFaceIDUsageDescription` |
  | Bluetooth | LoRa | `NSBluetoothAlwaysUsageDescription` |

  - Čítanie knižnice fotiek sa nepoužíva (PHPicker nepotrebuje povolenie). Nepoužívaný preklad
    `NSPhotoLibraryUsageDescription` som preto z InfoPlist.strings odstránil.
  - Kontakty, lokálna sieť/Bonjour, rozpoznávanie reči, kalendár a sledovanie sa nepoužívajú a nič sa pre ne nepridáva.
  - Push-to-talk (PushToTalk, `UIBackgroundModes` push-to-talk) a VoIP/CallKit nemajú vlastný účelový text, používajú
    mikrofón.
  - Rozšírenia NSE a ShareExtension nepoužívajú žiadne citlivé API.
- **Kontrola:** `scripts/ios/check-purpose-strings.py <ipa>` overí kľúče v app aj rozšíreniach, ich preklady (en, sk)
  a nerozbalené `$(…)`. Na b12 správne hlási chýbajúci kľúč.
- **Verzia:** ostáva `CFBundleShortVersionString` **27.01.0**, rovnako ako ostatné platformy (D122).
  - **Apple:** TN2420 (developer.apple.com/library/archive/technotes/tn2420) vyžaduje len čísla a bodky, najviac tri
    zložky a najviac 18 znakov. O úvodných nulách nehovorí nič a nehovorí ani o normalizácii.
  - **Skutočnosť:** App Store Connect build 12 s „27.01.0“ prijal (stav VALID). Predbežnú verziu vedie doslovne ako
    „27.01.0“ (ASC API `preReleaseVersions`). Nastavenia → O aplikácii aj úvodná obrazovka čítajú reťazec z
    Info.plist, teda „27.01.0“.
  - **27.1.0:** „27.1.0“ je len v e-mailoch App Store Connect. Príklad: e-mail k ITMS-90683 z 7. 12. 2026 12:51
    „Version 27.1.0, Build 12“. Apple v e-mailoch zobrazuje verziu číselne normalizovanú. V App Store Connect a v
    appke ostáva 27.01.0, preto sa nič nemení.

**D136 — Android 27.01.0 b63 v stabilnom kanáli; testovací kanál nikdy starší ako stabilný (DL-2701).**
- **Stabilný kanál:** 27.01.0 b63 (APK arm64, armv7, x86_64 a AAB) cez `publish-android-page.sh stable`. Každý súbor
  je stiahnutý cez HTTPS a porovnaný podľa SHA-256.
  - Podpis všetkých APK aj AAB = kľúč Play `3A:64:28:CF…:38:99` (apksigner v3, keytool).
  - b61 je v `downloads/archive/` aj v `dist/archive/android/`.
  - Do Play Console sa nič neposlalo. AAB b63 je pripravené na nahratie majiteľom podľa D119 (stránka už má b63).
- **Pravidlo (dopĺňa D119/D120):** testovací kanál nesmie ponúkať starší build ako stabilný.
  - Do testovacieho kanála smie len build so značkou `-test` (D120), stabilný b63 tam teda nepatrí.
  - Ak stabilný kanál testovací predbehne, testovací sa vyprázdni: stránka ukáže „Zatiaľ žiadna testovacia verzia“,
    súbory idú do archívu.
  - Nový príkaz servera `downloads.py clear-test` (aj cez kľúč psst-dl) a `scripts/release/clear-test-channel.sh`
    (server + `dist/` + `release/latest-test.json = {}`).
  - `check-download-page.py` (aj denná kontrola v CI) hlási `STALE`, ak je testovací build starší ako stabilný.
- **Vykonané:** test b62 vyprázdnený a archivovaný. Pred zmenou bola záloha `backups/downloads-pre-dl2701-*`
  (latest*.json, index.html, downloads.py).

**D137 — Vysielačka ako samostatná funkcia (R-2701-UX A).** Dopĺňa D133; PushToTalk na iPhone, foreground služba
na Androide, LiveKit, slovo a prebúdzanie sa nemenia.
- **Značka miestnosti:** miestnosť vytvorená z karty Vysielačka má v `initial_state` stav `eu.macet.psst.walkie`
  (state_key "", `{"kind":"direct|group|community","version":1}`). Hovorí len „vznikla ako vysielačka“; 26.12 ju
  ukazuje ako obyčajný šifrovaný rozhovor.
- **Karta „Vysielačka“** (iPhone, Android: dolná lišta; web/desktop: položka v ľavom paneli, `#/walkie`): každá
  miestnosť, kde som členom a jej `eu.macet.psst.ptt` má `enabled:true` (nové vysielačky aj skupiny/kanály, kde ju
  správca zapol), plus pozvánky do miestností so značkou (Prijať/Odmietnuť). Nikdy nie skryté PTT miestnosti.
  Riadok: kto je pripojený (platné členstvo MatrixRTC v PTT miestnosti), kto hovorí (držiteľ slova), bodka, ak som
  pripojený. Poradie: kde som pripojený, kde je niekto pripojený, posledná aktivita.
- **„+ Nová vysielačka“ = dva kroky jednou akciou:** (1) `createRoom` so značkou, (2) existujúce zapnutie z D133
  (skrytá PTT miestnosť + `eu.macet.psst.ptt`). Ak krok 2 zlyhá, dokončí ho tvorca alebo správca pri otvorení.
  - **S jedným kontaktom:** `trusted_private_chat`, `is_direct`, `m.direct`; existujúca 1:1 vysielačka s tým istým
    človekom sa použije znova.
  - **Izba s viacerými ľuďmi:** `private_chat` s menom (návrh „Vysielačka“).
  - **Pre komunitu:** nová miestnosť `restricted` na komunitu s `m.space.parent` (canonical) a `m.space.child` v
    komunite, alebo zapnutie v existujúcej skupine/kanáli. Ponúkajú sa len komunity a miestnosti, kde mám
    úroveň ≥ 50.
  - Server nemá adresár používateľov (D88), výber kontaktu preto hľadá presné meno účtu.
- **Obrazovka vysielačky:** prepínač vysielačiek, „Rozhovor“ (textový chat tej istej miestnosti), veľké tlačidlo
  „Drž a hovor“ (web/desktop aj medzerník mimo textového poľa), stav „Nepripojené“ / „Voľné“ / „Hovorí X“ /
  „Vysielaš“, zoznam pripojených (hovoriaci zvýraznený), „Odpojiť“, pre správcu odkaz na nastavenia.
- **Ďalšie vstupy:** tlačidlo „Vysielačka“ v profile kontaktu (1:1); ikona antény v hlavičke skupiny/kanála (zapnutá →
  obrazovka; vypnutá a som správca → jedno ťuknutie zapne). Prepínač sa presunul z „Zabezpečenie a súkromie“ do
  „Hlas a video“ (web: „Zvuk a video“).
- **Zmena oproti D133 (A0.4):** „Odpojiť“ opustí len reláciu MatrixRTC, členstvo v skrytej PTT miestnosti ostáva,
  aby karta ukazovala, kto je pripojený a kto hovorí. PTT miestnosť sa opustí s rodičovskou miestnosťou alebo keď
  správca vysielačku vypne. Pravidlo upozornení `{"actions":[]}` udalosti slova stíši.
- **Server:** Synapse `room_prejoin_state.additional_event_types: [eu.macet.psst.walkie]`, aby pozvánka niesla
  značku (záloha `backups/ux-pre-20261207-184739`, overené na pozvánke).
- **Metadáta – pravdivo (dopĺňa D133):** server navyše vidí druh vysielačky (`direct`/`group`/`community`) v
  nešifrovanom stave miestnosti a v pozvánke, a že členovia ostávajú v PTT miestnosti aj po odpojení (teda vidí
  dlhodobo, kto má vysielačku, nielen kto je práve pripojený). Ostatné ako D133: kto je kedy pripojený, kedy kto
  preberá slovo, PTT tokeny iPhonov; obsah zvuku nie.
- **Staré klienty:** 26.12 (web aj Android b60) otvorí vysielačky aj PTT miestnosti bez pádu; PTT miestnosť, do
  ktorej sa člen dostal na 27.01, ukazuje ako rozhovor „Vysielačka“ s nedešifrovateľnými udalosťami slova (len
  kozmetické).
- `appstore-listing/27.01.0/APP-REVIEW-NOTE-PTT.txt` opisuje nový postup cez kartu Vysielačka.

**D138 — UX opravy 27.01.0 (R-2701-UX B).** Prehliadka hlavných obrazoviek (web Playwright, Android emulátor) v
svetlom aj tmavom režime; snímky pred/po v `docs/ux-2701/{web,android}/` (web 48, Android 53). iPhone len simulátor
v CI (kompilácia + smoke), bez snímok.
- **Filtrovacie čipy (WCAG AA):** rámik nevybraného čipu mal 1,76 : 1 voči pozadiu (svetlý aj tmavý).
  - Android: `borderInteractivePrimary` → 3,50 : 1 svetlý, 3,51 : 1 tmavý (filtre zoznamu aj PsstChip).
  - Web: rámik ≈ 3,5 : 1, text 16,86 : 1 svetlý a 16,00 : 1 tmavý (zmerané v QA).
  - iPhone: rámik nad 3 : 1 v oboch režimoch.
- **Navigácia:** web v komunite riadok „← Domov“, bez karty „Komunity“ (zoznam vždy ukazuje skupiny a kanály
  komunity), priame správy s jej členmi predvolene skryté; „Domov“ vedie domov aj z obrazovky Vysielačka.
  Android: riadok akcií komunity sa zalomí (predtým odrezané „Správcovia“).
- **Jazyk:** iPhone 338 reťazcov Elementu, ktoré boli v slovenskom rozhraní po anglicky (Vlákna, Hľadať,
  Konverzácie, …), s množným číslom; iPhone „O aplikácii“ v jazyku rozhrania. Kanál „Oznámenia“ dostane meno v
  jazyku tvorcu (Android opravený, web z prekladu `announcements_name`).
- **Uvítacia správa:** editor na celú šírku, aspoň 4 riadky (web, iPhone).
- **Vlákna:** ikona s popisom (tooltip) a prázdny stav s vysvetlením a „Viac v pomocníkovi“ (všetky platformy).
- **Ostáva (◐, drobné):** Android „Pripojiť“ v zozname je len popis (pripája sa na obrazovke vysielačky), prepínač
  vysielačky je v detaile miestnosti nízko; web „vy“ malým písmenom v zozname pripojených, text v nastaveniach
  ešte spomína starý „pás“.

**D139 — Pomocník, dokumentácia psst.pro/docs a návrh API 27.02 (R-2701-UX C, H, I).**
- **Obsah:** `docs/site/<sk|en>/<slug>.md`, jedna stránka na tému pomocníka v appkách (20 slugov z tabuľky C/H spec
  R-2701-UX + `index.md`), po slovensky aj po anglicky. Stránka funkcie má vždy 7 sekcií: čo robí, kde je, zapnutie
  a vypnutie, kto ju môže používať, platformy, obmedzenia, súkromie (čo je šifrované a čo vidí server). Vzor:
  telegram.org/faq. Texty len pravdivé, podľa DECISIONS: verejné miestnosti v adresári servera nie sú E2EE (D65),
  vysielačka na webe/desktope len pri otvorenom okne, zvuk vysielačky na iPhone na pozadí neoverený (D133), uvítacia
  správa potrebuje online zariadenie správcu (D131), zákaz preposielania platí len v appkách psst (D127).
  Vysielačka je opísaná v novom dizajne R-2701-UX A (karta, tri druhy, obrazovka, tlačidlo v profile, ikona v hlavičke,
  prepínač v „Hlas a video“). Sekcia „API a boty – pripravujeme (27.02)“ je len krátky popis bez návodu; návrh je v
  `docs/design/27.02-api-boty.md` (neimplementované).
- **URL:** `https://psst.pro/docs/<sk|en>/<slug>` (presne tie, ktoré otvárajú appky), `/docs/<lang>/` = obsah,
  `/docs/` vyberie jazyk ako koreň (lang.js), `/pomoc` → `/docs/sk/`, `/help` → `/docs/en/`. `.html` a lomka na
  konci presmerujú na tvar bez prípony (`www.conf`, vždy `https://$host`, vhost je za proxy_protocol na 8443).
  V pätičke psst.pro a právnych stránok odkaz „Dokumentácia“ / “Documentation”.
- **Generátor:** `server/www/build.py` (bez závislostí, malá podmnožina Markdownu, rovnaký vzhľad ako právne stránky,
  prepínač jazyka na každej stránke, `hreflang`, sitemap.xml s dokumentáciou). Bez inline štýlov a skriptov, CSP
  `www.conf` sa nemení. Na serveri zdroj `docs/site` nie je (rsync len `server/`), preto sa HTML generuje lokálne a
  **commituje** (`server/www/docs/`, `server/www/sitemap.xml`); `deploy.sh` ho nasadí rsyncom ako zvyšok `www/`.
  Oprava popri tom: koreň a 404 mali v `hreflang` doslovne `{SITE}`.
- **Snímky:** `docs/ux-2701/<web|android>/<screen>-<light|dark>-after.png` (aj `~/Developer/psst/docs/ux-2701`,
  `DOCS_SHOTS`); generátor skopíruje existujúce do `www/docs/img/` (svetlý aj tmavý režim vedľa seba), chýbajúce
  preskočí s varovaním. Už skopírované ostanú, aj keď zdroj na stroji chýba.
- **História zmien:** stránka `changelog` sa skladá z `appstore-listing/<verzia>/WHATS-NEW-{sk,en-US}.txt` (najnovšia
  prvá); verzie bez textu pre App Store (26.11.1, 26.12.0) majú doplnok v `docs/site/changelog/<verzia>/`.
- **Pravidlo vydania:** `docs/site/features.json` = `pages` (obsah), `guides`, `releases[<verzia>]` (slugy funkcií
  vydania). `scripts/docs/check-docs.py` zlyhá, ak funkcia vydania nemá stránku v oboch jazykoch, stránka je len v
  jednom jazyku, chýba povinná sekcia alebo front matter, interný odkaz vedie nikam, alebo chýba „Čo je nové“ pre
  `VERSION`. Nová funkcia = slug do `releases` + dve stránky. CI a vydanie webu: `python3 scripts/docs/check-docs.py`
  (a `python3 server/www/build.py && git diff --exit-code server/www/docs`, aby commitnuté HTML zodpovedalo zdroju).
- **Obchody 27.01.0:** „Čo je nové“ App Store SK 1 100 / EN 1 132 znakov, Play SK 432 / EN 433 (limit 500), s novou
  kartou Vysielačka a Pomocníkom. `APP-REVIEW-NOTE-PTT.txt` opisuje nový postup (karta → 1:1 s `review-partner` →
  Pripojiť → Drž a hovor → systémové Push to Talk na zamknutej obrazovke → Odpojiť), 1 765 znakov, vkladá sa namiesto
  odseku o LoRa; heslá nie sú v súboroch.
- **Pomocník v appkách:** iPhone a Android Nastavenia → Pomocník (témy) a Dokumentácia; web/desktop menu používateľa
  → Pomocník / Dokumentácia a Nastavenia → Pomoc a O aplikácii. Každá téma otvorí
  `https://psst.pro/docs/<sk|en>/<slug>` v prehliadači (sk pre slovenské rozhranie, inak en). Prázdne stavy
  vysielačky a vlákien majú „Viac v pomocníkovi“. Odkaz „Dokumentácia“ je aj na stránke na stiahnutie.
- **Návrh 27.02 (I):** `docs/design/27.02-api-boty.md` — boti s API kľúčom na používateľa, HTTP/WebSocket API,
  hlas Opus (ako Zello Channel API), Smart Panel a brána rádia na Raspberry Pi, upozornenie „V izbe je bot/brána“,
  čo vidí server. **Neimplementované**; v dokumentácii len krátka sekcia „API a boty – pripravujeme (27.02)“.
- **Nasadené:** psst.pro/docs (21 SK + 21 EN stránok vrátane obsahu, snímky), záloha www
  `backups/ux-pre-20261207-184739/www-src-and-served.tgz`. Oprava nginx: `/docs/<jazyk>/` nesmie presmerovať samo na
  seba (regulárny výraz vylučuje `index`).

**D140 — Windows: jeden per-user inštalátor (NSIS) bez reštartu, automatická aktualizácia (R-2701-UX D).**
- **Problém:** b38–b42 mali per-machine MSI (electron-builder `msi.perMachine: true`, `ALLUSERS=1`,
  `C:\Program Files\psst`, UpgradeCode `{C43E4AE6-6036-5295-8D87-CC089C9A27E3}`) a vedľa neho Squirrel `setup.exe`
  (len v CI artefakte). MSI potrebuje práva správcu, nemá CloseApplication ani spustenie po aktualizácii a pri
  spustenom psst ho Windows Installer s /qn ukončí s 3010 (súbory sa vymenia až po reštarte). Major upgrade medzi
  per-machine a per-user kontextom MSI nevie (FindRelatedProducts hľadá len v tom istom kontexte), takže ani
  per-user MSI by staré inštalácie neodstránil.
- **Rozhodnutie:** jediný Windows artefakt je `psst-windows-<RRRRMMDD>-b<N>-setup.exe` (D54) = electron-builder
  **NSIS oneClick, `perMachine: false`** (`%LOCALAPPDATA%\Programs\psst`, manifest `asInvoker`, odinštalovanie v
  HKCU). Inštalátor zavrie spustený psst (CHECK_APP_RUNNING podľa cesty), súbory vymení atomicky (premenovanie, nič
  „do reštartu“), po inštalácii psst spustí (`runAfterFinish`; ticho `--force-run`). Dáta (`%APPDATA%\psst`) ostávajú
  pri aktualizácii aj odinštalovaní. Squirrel.Windows electron-builder neodporúča a projekt nie je udržiavaný;
  vlastné MSI s CloseApplication/WixUtil by bolo zložitejšie a stále by potrebovalo migráciu.
- **Prechod zo starých inštalácií:** `build/installer.nsh` (customInit) spustí `build/psst-migrate.ps1`: zavrie
  každý psst.exe mimo novej inštalácie, odinštaluje MSI podľa UpgradeCode `msiexec /x … /qn REBOOT=ReallySuppress
  MSIRESTARTMANAGERCONTROL=Disable` (raz UAC — MSI sa inštaloval ako správca) a Squirrel (`Update.exe --uninstall
  -s`). Pri odmietnutom UAC sa nový psst aj tak nainštaluje (log `%TEMP%\psst-install-migrate.log`).
- **Automatická aktualizácia:** `psst-update-check.ts` (D59) na NSIS inštalácii po kliknutí na notifikáciu stiahne
  `setup.exe` z `latest.json`, overí SHA-256 a spustí `/S --updated --force-run` (rovnako ako electron-updater
  NsisUpdater); psst sa ukončí a nový sa spustí. Inak (MSI, macOS, chyba) otvorí stránku. Žiadny electron-updater ani
  nové súbory na serveri.
- **Kontrola verzie (D122):** `check_version.py` číta verziu z prostriedku verzie `setup.exe` (čistý Python, aj na
  Linuxe): reťazec ProductVersion = VERSION, inak číselne prvé tri časti (27.1.0.<build>).
- **Overenie v CI** (`web-desktop.yml`, job *Windows install test (no reboot)*, `scripts/desktop/windows-install-test.ps1`,
  windows-2025), beh 47880178678 (build b44 z psst-web `psst` + R-2701-UX patch), každý krok: exit kód, nové
  PendingFileRenameOperations, RebootRequired/RebootPending, „in use“ v MSI logoch — všetko **0 / žiadne / OK**:
  inštalácia s tokenom bežného používateľa (runas /trustlevel:0x20000, Administrators = deny only; manifest
  `asInvoker`) → `%LOCALAPPDATA%\Programs\psst`, HKCU; aktualizácia počas behu (`/S --updated --force-run`): staré
  procesy zavreté, psst znova spustený; odinštalovanie počas behu (bežný používateľ), dáta ostali; z b42 MSI
  (per-machine, spustený): MSI odinštalované, `msiexec /x` exit 0, žiadne ReplacedInUseFiles, nový psst beží; z b42
  Squirrel (spustený): odinštalovaný, nový beží; záverečné odinštalovanie čisté.
  Beh 47876404260 (prvý) ukázal: s plným admin tokenom (runner bez UAC) si NSIS dočasnú kópiu odinštalátora
  (`%TEMP%\~nsuA.tmp\Un_A.exe`) označí na zmazanie po reštarte (2 položky PFRO, bez výzvy na reštart); bežný
  používateľ (aj admin pod UAC) to urobiť nemôže, preto test odinštalováva s filtrovaným tokenom.
  Publikovanie na stránku čaká na tento job.
- Zdroje: electron-builder NSIS (https://www.electron.build/nsis), Squirrel.Windows
  (https://www.electron.build/squirrel-windows — „not recommended“), Windows Installer REBOOT / ReplacedInUseFiles
  (https://learn.microsoft.com/windows/win32/msi/reboot, https://learn.microsoft.com/windows/win32/msi/replacedinusefiles),
  msiexec návratové kódy 3010/1641 (https://learn.microsoft.com/windows/win32/msi/error-codes), electron-updater
  NsisUpdater (`/S --updated --force-run`).

**D141 — Windows podpis cez Microsoft Artifact Signing, zatiaľ len príprava (R-2701-UX E).**
- CI podpíše `psst.exe`, `.dll`, `.node`, odinštalátor aj `setup.exe` (electron-builder `win.azureSignOptions`,
  časová pečiatka `http://timestamp.acs.microsoft.com`) len ak existujú všetky secrets `AZURE_TENANT_ID`,
  `AZURE_CLIENT_ID`, `AZURE_CLIENT_SECRET`, `ARTIFACT_SIGNING_ENDPOINT`, `ARTIFACT_SIGNING_ACCOUNT`,
  `ARTIFACT_SIGNING_PROFILE`; potom overí podpisy (`Get-AuthenticodeSignature` = Valid). Bez nich build ostáva
  nepodpísaný (warning), ako doteraz.
- Postup v Azure (predplatné, `Microsoft.CodeSigning`, účet West Europe, overenie identity MACET, s.r.o. 1–30
  pracovných dní, profil Public Trust, app registration, rola **Artifact Signing Certificate Profile Signer**):
  `docs/windows-signing-azure.md`.

**D142 — Stránka na stiahnutie: staršie verzie a dokumentácia (R-2701-UX F).**
- Zbalená sekcia „Staršie verzie · Older versions“ pod aktuálnymi buildmi: na platformu (Android, Windows, macOS)
  posledný build z najviac 3 predošlých stabilných verzií — verzia, build, dátum, veľkosť, SHA-256, pri Androide aj
  armv7/x86_64/AAB toho buildu; len súbory, ktoré existujú. Upozornenie (SK/EN): staršie verzie nemajú novšie
  opravy; Android sa dá vrátiť len odinštalovaním (zmaže rozhovory) — najprv zálohovať kľúč na obnovenie.
- **Zdroj:** `downloads/history.json` (vedľa `latest.json`, verejný): `{<kľúč>: [{version, build, date, file,
  path: "archive/<file>", size, sha256}, …]}`. `put` pri nahradení stabilného buildu presunie nahradený do histórie:
  iná verzia než najnovší záznam → nový záznam, rovnaká → nahradí ho; 3 staršie verzie na kľúč (+ najviac 1 záznam
  aktuálnej verzie, nezobrazuje sa). Súbory z histórie `archive_old` nikdy nezmaže.
- **Súbory:** ostávajú v `downloads/archive/`; nginx `/download/archive/` len GET, bez výpisu, `attachment`,
  immutable (doteraz ich nginx servoval cez všeobecné `/download/` bez týchto hlavičiek).
- **Naplnenie raz:** `downloads.py seed-history android:59=26.11.2 android:61=26.12.0 macos:40=26.11.2
  macos:43=26.12.0 windows:38=26.11.1 windows:41=26.12.0` (verzie: Windows b38 = 26.11.1 podľa `release/latest.json`
  3c23234). Lokálny test na kópii zoznamu servera: 12 súborov (Android 26.12.0 b61 a 26.11.2 b59 ×4 súbory, macOS
  b43/b40, Windows b41/b38).
- **Kontrola:** `check-download-page.py` (aj denná CI) overí každý súbor histórie: HEAD 200 + Content-Length = size a
  SHA-256 celým stiahnutím (streamom, ~2 GB; `--history-head` len HEAD), max. 3 staršie verzie, každá staršia než
  aktuálny build.
- Odkaz „Dokumentácia“ → https://psst.pro/docs/sk/, “Documentation” → https://psst.pro/docs/en/.

**Otvorené:** staršie verzie Windows v histórii sú per-machine MSI (b41, b38); kto ich nainštaluje popri novom
psst, bude mať dve inštalácie (ďalší setup.exe MSI zase odstráni). Podpis Windows čaká na Azure (D141).
- **Nasadené:** `downloads.py`, nginx `/download/archive/` a typ `exe`, `seed-history` (12 súborov); záloha
  `backups/ux-pre-20261207-184739`; overené celým stiahnutím SHA-256 všetkých 12 súborov histórie.

**D143 — Testy a vydanie 27.01.0 R-2701-UX (G).**
- **Test medzi platformami** (web ↔ Android, ostrý server, dočasné účty `qa-2701ux-a…d`): nová 1:1 vysielačka (z
  karty aj z profilu, opätovné použitie), izba so štyrmi ľuďmi (hovorí vždy len jeden, zvuk prišiel), komunitná
  vysielačka (nová izba aj zapnutie v existujúcej), zapnutie v existujúcej skupine (ikona v hlavičke, len správca),
  vypnutie z iného zariadenia (Android sa odpojí za 6 s, web za 0,7 s) — všetko ✔. 26.12 (web aj Android b60)
  otvorí všetky miestnosti bez pádu. Oneskorenie stlačenie → „Hovorí“ 300–700 ms (prvé stlačenie do 1,5 s),
  pustenie → „Voľné“ 320–410 ms.
- **Opravené v teste:** výber kontaktu bez adresára (presné meno účtu), pozvánky do vysielačky v karte (Android),
  pád Androidu, keď niekto hovorí, „Pre komunitu“ bez komunít (Android), 401 po vypršaní tokenu (Android, opakuje raz
  po obnovení), karta Androidu si všimne zapnutie/vypnutie inde (obnova každých 20 s), web nezapína vypnutú
  vysielačku znova, text „Vysielačka je vypnutá.“ (web).
- **Q4:** ak má vlastný overený účet neoverené zariadenie, Rust SDK odmietne udalosť slova
  (`VerifiedUserHasUnsignedDevice`). Doteraz ticho (iPhone dokonca ukazoval „Vysielaš“ s otvoreným mikrofónom).
  Teraz Android aj iPhone slovo hneď uvoľnia a ukážu vysvetlenie s postupom. „Vysielať aj tak“ SDK pre
  `sendRaw` neumožňuje (ignoreDeviceTrustAndResend potrebuje SendHandle z frontu správ); obchádzka = v rozhovore
  „Odoslať správu aj tak“. Text chyby z reálneho zariadenia neoverený (inak sa ukáže všeobecné „Vysielanie zlyhalo“).
- **Buildy:** web b45 (nasadený, záloha `backups/web-pre-b45-20261207-212321`), Windows b45 `setup.exe` (CI beh
  47903528716, test bez reštartu ✔, na stránke), macOS b45 (lokálne, podpísaný a notarizovaný, na stránke; macOS job
  v CI nedostal runner — kapacita GitHubu), iOS b14 (TestFlight, skupina psst, účelové texty OK), Android test b64
  (stránka, testovací kanál), Android stabilný b65 (APK + AAB len v `dist/android-stable-b65`; pred nahratím do
  Google Play ho treba podľa D119 najprv dať na stránku: `publish-android-page.sh stable`). Do Play Console ani App
  Store Connect na kontrolu sa nič neposlalo. GitHub Actions: 5 behov zo 6.
- **Upratanie:** 40 miestností testu zálohovaných (`backups/qa-2701ux-rooms-20261207-212931`) a zmazaných, účty
  `qa-2701ux-a…d` deaktivované. Kontrola po nasadení: prihlásenie, registrácia s hCaptcha, správy, hovory
  (LiveKit), healthcheck OK, chránené účty aktívne.

**D144 — iPhone: zvuk vysielačky a skrytá Diagnostika (R-2701-IOS A).**
- **Hlásenie (b14, dva iPhony):** protistrana nepočula hlas, len pípanie.
- **Isté:** cesta servera funguje — test web ↔ web (Element Call + LiveKit + E2EE po účastníkoch, falošný mikrofón
  Chromium) nameral prijatú úroveň zvuku max 1,0 (priemer 0,34–0,44) počas vysielania a 0 po pustení, oboma smermi.
  Pípanie počas vysielania z iPhonu sú zvuky systému PushToTalk (appka vtedy vlastné tóny nehrá), teda kanál
  PushToTalk ide, chýba zvuk WebRTC. Appka v `didActivate` doteraz nerobila nič. Element Call stlmuje vypnutím stopy
  (`stopMicTrackOnMute: false`), mikrofón zachytí až pri prvom odtlmení; prijatý zvuk hrá len cez `<audio>`.
- **Hypotézy (bez záznamov zo zariadenia neoverené), od najpravdepodobnejšej:** (1) WebKit zachytávanie mikrofónu sa
  stlmí/preruší, keď PushToTalk aktivuje audio session; (2) u príjemcu sa `<audio>`/AudioContext pozastaví;
  menej pravdepodobné: slúchadlo namiesto reproduktora, kľúč E2EE, členstvo, pozadie.
- **Oprava (každý krok je neškodný, ak hypotéza neplatí):** počas vysielania appka každú sekundu a hneď po
  `didActivate` kontroluje `WKWebView.microphoneCaptureState` a stlmené zachytávanie vráti na `.active`; po
  `didActivate` obnoví AudioContexty a pozastavené `<audio>` stránky; ak je jediný výstup slúchadlo, prepne na
  reproduktor. Audio session appka sama neaktivuje (pravidlo PushToTalk).
- **Diagnostika:** dlhé podržanie riadku so stavom alebo ⓘ vedľa Odpojiť v obrazovke vysielačky. Každú sekundu:
  povolenie mikrofónu a stav zachytávania WebKitu, posledné aktivácie/deaktivácie audio session PushToTalk a trasa
  zvuku, odosielaná/prijímaná úroveň, bajty a pakety, RTT, stav pripojenia a ICE, stav mikrofónovej stopy, `<audio>`
  a AudioContextov, počítadlá slova a záznamov; dá sa skopírovať. Hodnoty zbiera skript v skrytej stránke Element Call
  (obal `RTCPeerConnection`, `getStats`). E2EE: ukáže počet šifrovacích/dešifrovacích transformácií a chybové hlásenia
  Element Callu; zhodu kľúča dokázať nevie (bajty prichádzajú, úroveň 0 a rastúce „concealed“ = zlyháva
  dešifrovanie). Do logu ide riadok za každé vysielanie (bajty, špičková úroveň).
- **Test:** v simulátore PushToTalk nie je, preto skutočný test zvuku na iPhone ostáva na zariadení. Testovací tón
  440 Hz namiesto mikrofónu existuje len v `DEBUG` + simulátor s argumentom `-PsstPTTFakeMicrophone`; vydanie ho
  neobsahuje.

**D145 — iPhone: neoverené zariadenie neblokuje vysielačku; zoznam vlastných zariadení (R-2701-IOS B).**
- **Prenos slova:** iPhone posiela každé take/release ako **nešifrovanú** udalosť `eu.macet.psst.ptt_floor` (ten istý
  typ a obsah `{"action","seq","version":1}`) cez `PUT /rooms/{ptt}/send`, s opakovaním pri 429. Šifrovaná kópia cez
  SDK ide ďalej, len ak sa dá (zlyhanie sa zaloguje a zapne upozornenie). Prebudenie ide po prvej úspešnej kópii,
  take zlyhá len ak zlyhajú obe; mikrofón od šifrovanej kópie nezávisí. iPhone číta obe; dedupe drží pustené seq
  120 s (web začína seq od 1 v každej relácii).
- **Prečo nie dátový kanál LiveKit ani MatrixRTC:** Element Call v WKWebView dátový kanál nesprístupňuje, dátové
  pakety LiveKit nie sú E2EE a prebudený iPhone ešte nie je pripojený; vlastný kľúč stavu `call.member` by mohol
  zmiasť parsery členstva (aj lk-jwt); vlastná stavová udalosť potrebuje úroveň 50 (PTT miestnosť má `state_default`
  50).
- **Čo navyše vidí server:** typ udalosti, „take/release“ a poradové číslo slova z iPhonu (doteraz len
  `m.room.encrypted`). Miestnosť, odosielateľa a čas videl už podľa D133. SFU nevidí nič nové. Dvojnásobný počet
  udalostí voči `rc_message` (0,5/s, burst 30) — pri vysielačke bez problému.
- **Kompatibilita (overené):** web b45 na nešifrovaný take ukáže „Hovorí …“ do 64 ms a na release „Voľné“; počas
  take nedovolí hovoriť inému. Vlastný web toho istého účtu svoje vysielanie z iPhonu nezobrazí. Android 27.01 číta
  rovnako (ten istý typ, šifrovanie nekontroluje).
- **Upozornenie:** pod tlačidlom nenápadné „Tvoj účet má neoverené zariadenie. Vysielačka funguje, ale over ho alebo
  odhlás.“ → zoznam vlastných zariadení (názov, ID, posledné prihlásenie, neoverené prvé) z `GET /devices`,
  `POST /keys/query` a ID z chyby SDK. **Odhlásiť** otvorí MAS `action=org.matrix.session_end&device_id=…`.
  **Overiť:** SDK nevie overiť konkrétne iné zariadenie, preto 2-krokový návod (na tom zariadení zvoliť Overiť).
- **Web:** neoverené druhé zariadenie vysielanie na webe neblokuje (overené); problém Q4 je len v Rust SDK (iPhone,
  Android).

**D146 — iPhone: spodná lišta Rozhovory · Kanály · Vysielačka · LoRa (R-2701-IOS C).**
- Štyri položky s ikonou aj popisom. LoRa nemá v kóde príznak, preto je vždy (doteraz celá obrazovka z antény v
  hlavičke; tá zmizla, odkaz „LoRa“ v detaile miestnosti prepne na kartu).
- **Kanály** = bývalá karta Elementu „Priestory“: časť Komunity (ťuknutím obrazovka komunity v karte) a časť Kanály
  mimo mojich komunít (otvoria sa v Rozhovoroch), prázdny stav s „Nový kanál“ / „Nová komunita“. Čip „Komunity“ a
  tlačidlo nového kanála v hlavičke zoznamu rozhovorov sú preč. Kanály sa nájdu aj bez priečinka „Kanály“ (jeden dopyt
  na server za skupinu pri štarte, zoznam sa dopĺňa postupne).
- **„+“** v zozname rozhovorov je menu: Nový rozhovor, Nová skupina, Nový kanál, Nová komunita, Nová vysielačka.
- **Karta Vysielačka:** prvý riadok „+ Nová vysielačka“ (S jedným kontaktom · Izba s viacerými ľuďmi · Pre komunitu),
  pod ním moje vysielačky; tlačidlo „Vysielačka“ v profile kontaktu ostáva.
- Vyhľadávanie Elementu ako karta len na iOS 26 (systém ho zobrazí oddelene); inde ostáva pole hľadania v zozname.

**D147 — iPhone: každé vysielanie sa uloží ako šifrovaná hlasová správa (R-2701-IOS D).** Mení D133 („nič sa
nenahráva“).
- Odosielateľ nahráva lokálne v stránke Element Call (MediaRecorder na tej istej stope, ktorú posiela — žiadne druhé
  zachytávanie, audio session PushToTalk sa nedotkne). Po pustení: dekódovanie, Ogg Opus + priebeh (waveform) cez
  existujúci prevodník appky, odoslanie cez cestu hlasových správ časovej osi do **textovej** miestnosti vysielačky
  (rodič), len ak je šifrovaná. Pod 0,5 s sa zahodí.
- Značka: súbor `psst-walkie-…`, v obsahu `"eu.macet.psst.walkie_recording":{"version":1}`; iPhone ukáže ikonu
  vysielačky, ostatné platformy bežnú hlasovú správu (odosielateľ, čas, dĺžka). Kto nebol pripojený, vidí neprehrané
  správy a dostane bežnú notifikáciu (aj pripojení — zatiaľ sa nepotláča).
- Ak správu zablokuje neoverené zariadenie, správa sa v rozhovore zobrazí ako neodoslaná so štandardným „Odoslať
  aj tak“. Pri odpojení počas vysielania sa záznam stratí.
- **Texty:** appka (nastavenia, prázdny stav), psst.pro/docs (vysielačka SK/EN) a poznámka pre Apple:
  „Každé vysielanie sa uloží do rozhovoru ako šifrovaná hlasová správa; server vidí len metadáta.“ Dokumentácia
  uvádza, že Android, web a desktop zatiaľ neukladajú.
- **Preniesť neskôr na Android a web:** nešifrovaná kópia slova (web cez priame HTTP, matrix-js-sdk by šifroval) s
  dedupe; ukladanie vysielaní so značkou; upozornenie a zoznam neoverených zariadení (Android); nové texty;
  voliteľne Diagnostika.

**D148 — iPhone: prichádzajúci hovor nezvoní, len oznámenie (R-2701-IOS F).**
- **Hlásenie (Geo, TestFlight 27.01):** pri prichádzajúcom hovore len obyčajné oznámenie, bez obrazovky CallKit.
- **Isté:** server je v poriadku — Sygnal doručil push hovoru (napr. 8. 12. 2026 08:26 UTC, 1:1 hlasový hovor) do
  APNs bez chyby a oznámenie prišlo. Zvoní/nezvoní rozhoduje na iPhone NSE (typ `ring`, aktívny hovor do 5 s,
  `CXProvider.reportNewIncomingVoIPPushPayload`); pri akejkoľvek chybe ukáže obyčajné oznámenie. NSE je v b11 (26.12)
  a b12–b14 rovnaké (binárka aj oprávnenia). Od 26.12 pribudlo v appke len: oprávnenie a režim na pozadí
  `push-to-talk`, nový profil App Store a vytvorenie `PTChannelManager` pri štarte (D133); `voip` ostal, PushKit
  register a delegát sa nastavujú pred `didFinishLaunching` ako predtým.
- **Od ktorého buildu:** podľa zmien pravdepodobne od b12 (prvý s PushToTalk); na zariadení neoverené (b11 vs b12
  nikto neporovnal).
- **Príčina – hypotézy (bez záznamu zo zariadenia neoverené):** (1) iOS appke prestal doručovať VoIP prebudenie
  (`reportNewIncomingVoIPPushPayload` zlyhá), lebo predtým pri spustení na pozadí nenahlásila hovor CallKitu (pád
  alebo zaseknutie; Apple: opakované zlyhanie zastaví doručovanie VoIP; v kóde sme pád nenašli) — pomôže
  preinštalovanie; (2) prostredie: neoverená relácia nedešifruje `m.rtc.notification`, volajúci poslal `notification`
  namiesto `ring`, Nerušiť/Sústredenie; (3) NSE do 5 s nevidí aktívny hovor; (4) obnovený systémový kanál
  PushToTalk bez vysielačky — Apple uvádza, že hovory majú prednosť, ale taký kanál sa doteraz nikdy neopustil.
- **Pripravená oprava a diagnostika** (vetva psst-ios `r/27.01-ios-f`, **nie je v b15**, limit 2 behov GitHub
  Actions bol vyčerpaný): balík `PsstCallDiagnostics` — NSE zapíše každé rozhodnutie (typ, zámer, aktívny hovor,
  čas, výsledok alebo kód chyby CallKitu s vysvetlením), appka zapíše štart, každý PushKit push, výsledok
  `reportNewIncomingCall` (ms od pushu) a stav PushToTalk; obrazovka Nastavenia → Upozornenia a hovory →
  **Diagnostika hovorov** (kopírovať text). PushToTalk ustúpi hovoru: po prijatí hovoru CallKitom sa vlastné
  vysielanie zastaví a systémový kanál bez vysielačky sa opustí (aj pri štarte, Odpojiť a neobnoviteľnom kanáli).
  Vytvorenie `PTChannelManager` ostáva pri štarte (Apple to vyžaduje), je asynchrónne.
- **Server:** bez zmeny (len bežný alert push; VoIP časť prebieha lokálne na iPhone). 26.12 v App Store sa nedotklo.
- Zdroje: Apple Developer Forums 787466, 763289, 774958; dokumentácia PKPushRegistryDelegate,
  `reportNewIncomingVoIPPushPayload`, „Creating a Push to Talk app“.

**D149 — Testy a vydanie iOS 27.01.0 b15 (R-2701-IOS E).**
- **Build:** iOS 27.01.0 **b15** (psst-ios `psst` = 6d0185e: A–D) v TestFlight, interná skupina psst; účelové texty OK.
  Do App Store Connect na kontrolu nič. GitHub Actions 2/2: kompilácia 48016143010 (zlyhala na 2 chybách
  exkluzivity v `PsstPTTGlue.swift`, opravené 6d0185e — zvyšok modulu sa preložil) a vydanie 48019938035 (OK).
- **Testy:** `swift test` PsstPTT 87, PsstOrganize 50, PsstLab 38, PsstCallDiagnostics 17 — všetko OK. Web ↔ web
  na ostrom serveri (dočasné účty `qa-2701ios-a…c`, potom deaktivované, miestnosti zálohované
  `backups/qa-2701ios-rooms-20261208-091522` a zmazané): prijatá úroveň zvuku max 1,0 (priemer 0,34–0,44) oboma
  smermi, po pustení 0; nešifrovaná udalosť slova (D145) funguje na webe b45; neoverené zariadenie web neblokuje.
- **Neoverené:** test simulátor ↔ web (v simulátore nie je PushToTalk ani mikrofón, behy CI vyčerpané) — zvuk,
  záznamy a spodná lišta iPhonu len na zariadení; Diagnostika (D144) ukáže, kde to padá. Oprava zvonenia (D148) nie
  je v b15.
- **Android, web, desktop:** bez zmeny; čo preniesť je v D147.

## iPhone: zvonenie hovorov a vysielačka natívne (dávka R-2701-IOS2, 2026-12-11)

**D150 — Vysielačka sa „odpájala“: každý budíček PushToTalk zlyhal na serveri (R-2701-IOS2, príčina 3).**
- **Zistené zo záznamov servera (nie odhad):** každý budíček vysielačky na iPhone (8. a 9. 12., `psst-wake` → Sygnal →
  APNs) skončil `400 BadDeviceToken` a token sa zahodil. Sygnal (`apnspushkin`) každý pushkey dekóduje z base64
  (`b64decode(pushkey).hex()`); appka posiela token PushToTalk v hex a `psst-wake` ho Sygnalu odovzdal bez prevodu →
  APNs dostal nezmysel. Zatvorený alebo zamknutý iPhone sa preto nikdy nezobudil — vyzeralo to, že sa odpojil.
- **Oprava (server, bez nového buildu):** `psst-wake` drží token v hex a Sygnalu ho dáva v base64 (`_b64`); odmietnuté
  tokeny sa párujú v oboch tvaroch. Test `server/wake/test_ptt.py` overí, že Sygnal z pushkey dostane späť ten istý token.
- **Nové:** `POST /_psst/ptt/members` → kto má vysielačku pripojenú na iPhone (registrovaný token), len pre členov;
  budíček zároveň pozve členov bez tokenu: jeden alert push cez ich iPhone pusher s `psst_ptt_invite` (NSE ukáže
  „X ťa volá na vysielačku“ s „Pripojiť“), najviac raz za 10 min na člena a miestnosť. Android/web pozvánku zatiaľ
  nedostávajú (prenesie sa neskôr).
- Záloha pred zmenou: `server/backups/ios2-pre-20261211-075750/wake-nginx-sygnal.tgz` (wake, nginx šablóna + vyrenderovaný
  psst.conf, sygnal.yaml, compose.yml, deploy.sh, data/ptt). Reštartovaný len `psst-wake` a `sygnal`, nginx len
  `nginx -t` + reload.

**D151 — Hovory na iPhone nezvonili: NSE nemá oprávnenie na odovzdanie hovoru, zvoní server cez PushKit
(R-2701-IOS2 A, príčina 1).**
- **Zistené z podpísaného buildu a záznamov CI (nie zo zariadenia — iPhone nebol pripojený):** hovor na zatvorenom
  iPhone ide cez NSE → `CXProvider.reportNewIncomingVoIPPushPayload`; to Apple dovolí len NSE s oprávnením
  `com.apple.developer.usernotifications.filtering`. Profil NSE ho nemá (Apple ho udeľuje na žiadosť), krok
  „Archive + export IPA“ ho preto v **každom** builde odstráni (varovanie v behoch 44690788713 … 48019938035, teda aj
  26.12) a podpísané NSE v b15 ho nemá. Volanie zlyhá a NSE ukáže obyčajné oznámenie — presne to, čo vidí Geo.
  Zvonenie fungovalo len vtedy, keď appka ešte bežala a hovor zachytila sama; D148 (hypotézy) tým nahrádza zistenie.
- **Oprava bez čakania na Apple:** server pošle skutočný PushKit VoIP push. nginx zrkadlí každé
  `PUT …/state/org.matrix.msc3401.call.member/…` do `psst-wake` (Synapse odpovedá nezmenene); keď niekto **začne**
  hovor v miestnosti s presne dvoma členmi (nie vysielačka, nikto iný ešte nie je v hovore, nie opakované PUT do 60 s),
  druhý člen dostane na všetky registrované VoIP tokeny jeden push (Sygnal app `eu.macet.psst.voip`, topic
  `eu.macet.psst.voip`, push type voip, production) s `psst_voip` {miestnosť, volajúci, jeho zobrazované meno, audio/video,
  platnosť 45 s}. Obsah správ nikdy; zobrazované meno volajúceho ide cez Apple (CallKit ho musí ukázať hneď, appka
  ho na pozadí nestihne zistiť) — vedomý kompromis. Appka od b16 registruje VoIP token (`/_psst/voip/register`) a
  každý VoIP push okamžite hlási CallKitu. VoIP a PushToTalk sú nezávislé (iné topicy, tokeny aj Sygnal app).
- **26.12 v App Store:** VoIP token neregistruje, nedostane nič nové; jeho cesta (NSE) je nezmenená. Žiadosť o
  oprávnenie filtering u Apple ostáva vhodná (potom by zvonilo aj cez NSE), ale už nie je podmienkou.
- Overené naživo dočasnými účtami `qa-2701ios2-a/b`: začiatok hovoru 1:1 → VoIP push do APNs (falošný token →
  `BadDeviceToken`, token zahodený), odchod z hovoru, vysielačka a skupina nezvonia, Synapse odpovedá 200.

**D152 — Vysielačka na iPhone natívne (R-2701-IOS2 B, príčina 2).**
- **Príčina nepočuteľného hlasu – odhad, nie zo zariadenia** (iPhone nebol pripojený k Macu): zvuk šiel cez skrytý
  WKWebView s Element Call; pri PushToTalk systém aktivuje zvukovú reláciu sám a WebKit pri tom mikrofón aj prehrávanie
  stráca (D144). Server LiveKit zvuk prenáša (web ↔ web úroveň 1,0, D149), takže chyba bola v iPhone vrstve.
- **Riešenie:** webová vrstva preč. Zvuk ide cez Elementov natívny MatrixRTC/LiveKit stack, ktorý Element X už obsahuje
  (balík `element-call-ios` 0.1.0-rc.15, jadro `matrix-rust-rtc` nad natívnym LiveKit SDK, členstvo
  `org.matrix.msc3401.call.member` ako Element Web, kľúče E2EE ako Element Call web/Android). Namiesto LiveKit Swift SDK,
  lebo samostatná výmena kľúčov MatrixRTC by bola nová, neoverená implementácia; Elementov stack je udržiavaný práve
  kvôli kompatibilite s webom.
- PushToTalk: zvukovú reláciu aktivuje len systém (`didActivate` → `startAudio`, `didDeactivate` → `stopAudio`);
  pripojená vysielačka sa uloží a obnoví pri štarte (aj na pozadí po pushi PushToTalk alebo reštarte telefónu); kanál sa
  opúšťa len po **Odpojiť**, odchode z izby alebo pri prichádzajúcom hovore. Stratené médium sa znovu pripája (1–30 s)
  namiesto odpojenia. Push PushToTalk → `activeRemoteParticipant` → appka sa pripojí a prehrá hlas.
- Záloha: v Diagnostike prepínač **Záložný režim (webová vrstva)** (starý spôsob), predvolene vypnutý.
- Kto je pripojený: zoznam vysielačiek spája živý hovor a `/_psst/ptt/members` (D150), obnova každých 20 s.
- **Riziká:** na zariadení neoverené; členstvo v hovore počas uspatia môže vypršať (SDK nemá oneskorené udalosti), preto
  „pripojený“ berieme z registrácie PushToTalk; prvé chvíle vysielania pri prebúdzaní sa môžu stratiť.

**D153 — Záznamy vysielania (R-2701-IOS2 C).**
- Ukladá sa **každé** vlastné vysielanie (bez minimálnej dĺžky; limity neskôr): natívne AVAudioRecorder (AAC 48 kHz mono)
  počas vysielania → existujúci prevod na Ogg Opus + priebeh vlny → šifrovaná hlasová správa v rozhovore.
- **0:00:** časovač zobrazoval „m:ss“ orezaním, takže záznamy kratšie ako 1 s mali 0:00; a časová os brala dĺžku len z
  bloku MSC1767, ktorý SDK posiela iba s priebehom vlny. Teraz dĺžka z počtu dekódovaných vzoriek (nikdy 0), časová os
  padá späť na `info.duration`, a ak chýba aj tá, ukáže „–:––“ kým sa súbor nenačíta.
- **Ikona vysielačky aj pri prijatých:** rozhoduje sa raz pri tvorbe položky časovej osi – podľa názvu súboru/tela
  `psst-walkie-` (bez ohľadu na veľkosť písmen), inak podľa kľúča `eu.macet.psst.walkie_recording` v pôvodnom JSON
  udalosti; záznam sa vždy zobrazí ako hlasová správa.

**D154 — Čo sa prenesie na Android, web a desktop (R-2701-IOS2; v tejto dávke nezmenené).**
- Pozvánka „X ťa volá na vysielačku“ (server ju zatiaľ posiela len na iPhone pushery) a Pripojiť z upozornenia.
- Ukladanie vysielaní ako hlasových správ (D147) a ikona vysielačky podľa `psst-walkie-`/kľúča aj pri prijatých.
- Zoznam pripojených z `/_psst/ptt/members` (Android/web tokeny PushToTalk nemajú, ukazujú živý hovor).
- Nešifrovaná udalosť slova (D145) a odolnosť voči neovereným zariadeniam.
- Zvonenie: Android má vlastnú cestu (FCM + celá obrazovka); VoIP push zo servera je len pre iPhone.

**D155 — Vydanie iOS 27.01.0 b16 a testy (R-2701-IOS2 D).**
- **Prečo nevznikol b16 v R-2701-IOS:** limit 2 behov GitHub Actions bol vyčerpaný (kompilácia + vydanie b15); oprava
  F ostala na vetve `r/27.01-ios-f` a čakala na súhlas s 3. behom. Teraz zlúčená do `r/27.01-ios2`.
- **Build:** iOS 27.01.0 **b16** (psst-ios `psst` = `r/27.01-ios2` = 9027e31), GitHub Actions 1/3 (beh 48743602925,
  preložil sa na prvý raz). ASC API: VALID, interná skupina psst (prístup ku všetkým buildom, `IN_BETA_TESTING`),
  na kontrolu nič neodoslané. Účelové texty OK; `voip` aj `push-to-talk` v UIBackgroundModes.
- **Testy:** `swift test` PsstPTT 112, PsstCallDiagnostics 17; server `test_ptt.py`, `test_voip.py`; naživo dočasné
  účty `qa-2701ios2-a/b` (VoIP reťaz do APNs, members, pozvánka, vysielačka/skupina nezvonia), potom odhlásené,
  izby zálohované `backups/qa-2701ios2-rooms-20261211-100218` a zmazané, účty deaktivované, ich tokeny odstránené.
- **Neoverené (iPhone nebol pripojený):** hlas natívnej vysielačky (úroveň zvuku na prijímacej strane), ostanie
  pripojenie po zamknutí/zatvorení, CallKit pri zamknutom telefóne — návod pre Geo v reporte.

**D156 — Vlastný push server pre Android bez Google služieb (A-PUSH A).**
- **ntfy v2.38.4** ako samostatný psst kontajner `ntfy` (profil sygnal, sieť psst, bez verejného portu, bez webu,
  prihlasovania a rezervácií; vyrovnávacia pamäť 24 h v `data/ntfy`). Zvonka len cez existujúci nginx na 443.
- **Adresa: `https://chat.psst.pro/_psst/up`, nie `push.psst.pro`.** Doména psst.pro je u GoDaddy a DNS záznam
  `push` nemám ako vytvoriť (prístup k DNS nemám); `push.psst.pro` dnes nemá záznam ani nie je v certifikáte.
  Presun neskôr: A záznam `push` → server, doplniť SAN do certifikátu, nový server blok s rovnakými location.
  Prihlásené telefóny by si po zmene adresy museli znova zaregistrovať pusher (aplikácia to robí pri štarte).
- **Matrix push brána:** `https://psst.pro/_matrix/push/v1/notify` → psst-wake (Synapse prijme pusher len s cestou
  presne `/_matrix/push/v1/notify` – overené na Pixeli: „Config Error: 'url' must have a path of …“; na chat.psst.pro
  túto cestu má Sygnal, preto psst.pro, ktoré Synapse tiež rieši cez interný alias nginx). Kópia aj na
  `…/_psst/up/_matrix/push/v1/notify`. Jeden stream môže odoberať až 10 tém naraz (`téma1,téma2/json`, viac účtov). GET = UnifiedPush discovery
  (`{"unifiedpush":{"gateway":"matrix"}}`); POST prijíma len zo servera (127.0.0.1, 172.16.0.0/12, verejná IP servera
  – Synapse ide cez interný alias chat.psst.pro), inak 403. Pushkey musí byť `…/_psst/up/<téma>`, téma
  `up` + 10–64 znakov [A-Za-z0-9]; inak `rejected` (Synapse pusher zruší). Publikuje do `http://ntfy:80/<téma>`.
  Výnimka zvonka: testovací push z diagnostiky upozornení v aplikácii (`event_id` = `$THIS_IS_A_FAKE_EVENT_ID`,
  jedno zariadenie, max. 1× za 5 s na tému, inak 429) – nginx posiela psst-wake hlavičku `X-Psst-Internal`.
- **Telefón** smie len odoberať svoju tému: `GET …/_psst/up/<téma>/(json|sse|ws)`; publikovanie zvonka, koreň ntfy
  a ostatné cesty sú zakázané (403/404). Téma je náhodná (≥ 128 bitov) – funguje ako tajný kľúč odberu.
- **Pushe, ktoré skladá psst-wake** (budíček pri overení zariadenia, pozvánka na vysielačku): zariadenia s
  pushkey `…/_psst/up/<téma>` idú rovno do ntfy, ostatné cez Sygnal (bez `url`). (Pôvodne podľa `data.url`; od
  presunu brány na psst.pro je `url` brána, nie ntfy, preto rozhoduje pushkey – D157.) Pozvánka
  `psst_ptt_invite` teraz ide aj na Android pushery (`eu.macet.psst`, FCM aj UnifiedPush) – aplikácia ju použije na
  zobudenie vysielačky.
- **Čo push server vidí:** to isté čo Sygnal pri FCM – Synapse posiela `event_id_only`: ID udalosti a miestnosti,
  počet neprečítaných, app_id, pushkey (tému), čas a veľkosť. **Obsah správ, mená ani odosielateľa nevidí** (pre
  hovory a pozvánky na vysielačku vidí ID miestnosti a Matrix ID volajúceho, ako dnes pri FCM). ntfy ukladá správy
  max. 24 h, aby ich telefón po výpadku spojenia dostal; IP adresy telefónov vidí nginx/ntfy v logoch (rotácia ako
  ostatné kontajnery). Google ani iná tretia strana sa do cesty nedostane.
- Testy `server/wake/test_up.py` (brána, odmietnutie cudzích kľúčov, rozdelenie ntfy/Sygnal), `test_voip.py`
  (pozvánka aj na Android). Záloha pred zmenou: `backups/apush-pre-20261211T094852Z`. Po nasadení: healthcheck OK,
  prihlásenie/API 200, chránené účty aktívne (účet `mac` na serveri neexistuje).

**D157 — Push bez Google služieb overený na Pixeli 8 (GrapheneOS); opravy nájdené pri teste (A-PUSH B, C).**
- **Test na skutočnom Pixeli 8** (GrapheneOS, Android 17, bez Google Play služieb, batéria „Optimalizovaná“, úloha psst
  zatvorená, obrazovka vypnutá), účty `qa-pixel-a/b/c` (dočasné), web cez Playwright. Časy: hodiny Macu vs. telefónu
  merané cez adb, presnosť asi ±0,3 s.
  - Diagnostika upozornení: všetko zelené (poskytovateľ psst push, stream, brána, registrácia, loopback 133 ms).
  - Správa z webu: push na telefóne asi 1 s, upozornenie asi 2 s.
  - Hovor z webu: push asi 0,5 s, celoobrazovkové prijatie hovoru na zamknutej obrazovke asi 1,4 s; prijatie a
    zloženie fungujú (členstvo v hovore zmizne na oboch stranách).
  - Budenie vysielačky: push asi 0,2–0,5 s, upozornenie „{meno} ťa volá na vysielačku“ do 1 s.
- **Zamrznutie po prihlásení (ANR) – kód je v aplikácii od novembra, teda aj v stabilnom b63 na stránke na stiahnutie a v b65 (dist).** Hlavné vlákno čakalo v
  `DefaultNotificationChannels` (`runBlocking`) na DataStore so zvukmi upozornení; závisí od načasovania (b64 raz
  prešiel). Oprava: čaká sa najviac 2 s, inak sa kanály vytvoria s poslednými známymi verziami a zvuky sa doplnia
  na pozadí. Opravené v b66/b67.
- **Pushe od psst-wake pre psst push zariadenia išli do Sygnalu (502)** po presune brány na psst.pro (`url` pushera
  je teraz brána, nie ntfy). Rozhoduje pushkey (`…/_psst/up/<téma>`) – týka sa aj budíčka pri overení zariadenia.
- **Pozvánka na vysielačku po čerstvom prihlásení sa zahodila** („walkie-talkie room not known on this device“):
  telefón ešte nepozná, ku ktorej miestnosti PTT miestnosť patrí. Server teraz posiela `parent_room_id` (z
  obmedzeného pravidla vstupu PTT miestnosti); aplikácia ho uprednostní. iOS kľúč ignoruje (slovník).
- **Hovor z webu na test:** web v DM miestnosti testovacích účtov poslal `rtc.notification` s `notification_type
  "notification"` (zvonenie len ako upozornenie) – web DM miestnosť nepozná ako DM (`m.direct` účtov vytvorených
  cez API). Na test sa z webového klienta poslala tá istá udalosť s `"ring"`. Skutočný DM z aplikácie zvoní; rozdiel
  je v testovacích dátach, nie v ceste pushu.
- Slovenský názov „Oznámenia riešení problémov“ (upstream) nahradený „Riešenie problémov s upozorneniami“.
- `push:impl` unit testy: 9 zlyhaní (NotificationChannelsTest recreate*, AndroidBatteryOptimizationTest) existovali
  už pred zmenou (D87, zvuky psst) – nie sú regresia.
- Záloha servera pred opravami: `backups/apush-pre2-20261211T101620Z`, `backups/apush-pre3-20261211T122618Z`,
  dokumentácia `backups/apush-docs-20261211T123136Z`.

**D158 — Android 27.01.0 b66 (test) a b67 (stabilný, nevydaný) s pushom bez Google služieb (A-PUSH D).**
- **b66 test** (`27.01.0-test-b66`): lokálny build, `PSST_RELEASE_CHANNEL=test` → `dist/test-android/` a testovací
  kanál stránky na stiahnutie (APK arm64/armv7/x86_64, SHA-256 overené cez HTTPS, `latest-test.json`). Overený na
  Pixeli 8 (D157).
- **b67 stabilný**: APK + AAB podpísané len do `dist/android-b67-nevydane/` (`PSST_RELEASE_CHANNEL=none`) –
  podľa dávky **nie** do Google Play ani na stránku na stiahnutie. Na stránke zostáva stabilný b63, ktorý má rovnaké riziko
  zamrznutia po prihlásení (D157); vydanie b67 na stránku (a neskôr do Play) je rozhodnutie vlastníka. Pred Play
  treba v Play Console deklarovať foreground service typu `remoteMessaging` (stream psst push).
- Čísla: lokálne b66 a b67 → CI `OFFSET=9` (ďalší beh 59 → b68), BUILD.md upravený.
- Vetva `r/27.01-push` v georgonr/psst-android, `psst` posunutá (fast-forward) na ňu.

**D159 — Android 27.01.0 b67 stabilný na stránke na stiahnutie (LORA-CORE 0).**
- b67 (D158) podpísaný `PSST_RELEASE_CHANNEL=stable` → `dist/android/`, `release/latest.json`, stránka
  https://app.psst.pro/download: APK arm64/armv7/x86_64 + AAB, SHA-256 overené cez HTTPS. Opravuje zamŕzanie po
  prihlásení, ktoré má b63 (D157). Do Google Play nič.
- Kontrola stránky najprv zlyhala podľa D136: testovací kanál b66 bol starší ako stabilný b67 → vyčistený
  (`clear-test-channel.sh`, stránka ukazuje „Zatiaľ žiadna testovacia verzia“), potom `publish-android-page.sh`
  znova OK. `dist/android-b67-nevydane/` už netreba (rovnaké súbory sú v `dist/android/`).

**D160 — LoRa: Meshtastic preč, psstCore (MeshCore companion cez Bluetooth) na Androide aj iPhone (LORA-CORE 1–3).**
- **Prečo:** sieť Meshtastic je na Slovensku mŕtva; naše zariadenia majú firmvér psstCore (fork MeshCore v1.19.0,
  georgonr/psstcore, BLE meno `psstCore-…`, slovenský preset 869,618 MHz / BW 62,5 / SF 7 / CR 5).
- **Spoločná špecifikácia** pre obe platformy (formáty bajt po bajte rovnaké): rámce podľa `MyMesh.cpp` firmvéru
  (pravda pred dokumentáciou), Nordic UART cez BLE, jeden príkaz naraz s timeoutom 5 s; po pripojení APP_START →
  SELF_INFO, DEVICE_QUERY, čas, batéria, kontakty, kanály, vyzdvihnutie správ (aj na PUSH 0x83).
- **Preset:** ak SELF_INFO nesedí (±1 kHz — firmvér drží frekvenciu ako float), raz SET_RADIO_PARAMS. Bajt
  „repeat“ sa neposiela (firmvér povolí repeat len na 433 / 869,495 / 918 MHz). iOS b17 pri zapnutom repeat
  posielal repeat=1 → na 869,618 by firmvér vrátil chybu; od iOS b18 sa bajt neposiela (ako Android).
- **Automatická výmena kľúčov** v šifrovaných priamych rozhovoroch: `m.notice` s
  `eu.macet.psst.meshcore_card {v, pubkey (64 hex), name, user_id}`; prijme sa len od odosielateľa = user_id,
  nie vlastná, najnovšia vyhráva; potom ADD_UPDATE_CONTACT (flood). Android: karta sa spracuje pri otvorení
  rozhovoru; pri štarte sa naša karta pošle do 30 posledných DM.
- **Kanály:** súkromný = 16 B z CSPRNG (SecureRandom / SecRandomCopyBytes), zdieľaný ako `m.notice` s
  `eu.macet.psst.meshcore_channel {v, name, secret (32 hex)}` len v šifrovanej miestnosti; verejný
  `8b3387e9c5cdea6ac9e5edbaa115cd72`, #hashtag = SHA-256("#meno")[0:16] — oba vždy s varovaním.
- **Zobrazenie:** správy LoRa sú vložené do časovej osi rozhovoru podľa času (Android aj iOS), značka 📡 LoRa + stav
  (Odosiela sa / Odoslané / Doručené = PUSH 0x82 / Nedoručené); v rozhovoroch s prepojením LoRa majú bežné správy
  „🌐 Internet“, inde nie (nič na rozlíšenie). Správy LoRa sú len lokálne v telefóne (nie v Matrixe).
- **Offline / Len LoRa:** bez internetu + pripojené rádio + prepojený rozhovor → ponuka „Poslať cez LoRa“;
  prepínač „Len LoRa“ na rozhovor (prílohy a hlas vypnuté).
- **Úložisko:** Android `noBackupFilesDir/psst-core/<sha256(userId)>.json`, iOS kontajner appky (ochrana súborov
  do prvého odomknutia); zmaže sa pri odhlásení. PIN sa nikdy neukladá ani neloguje (párovanie robí systém).
- **Migrácia:** ak bolo spárované rádio Meshtastic, raz dialóg „LoRa odteraz cez psstCore“; staré dáta (kľúče,
  karty) zmazané. Staré karty `eu.macet.psst.lab.lora_card` sa ignorujú.
- **Šifrovanie (overené v zdrojáku firmvéru, nie z dokumentácie):** identity Ed25519, spoločný kľúč
  `ed25519_key_exchange` (X25519); AES-128 **ECB** s nulovým zarovnaním + HMAC-SHA256 skrátený na **2 B**
  (encrypt-then-MAC), statický kľúč pre dvojicu (bez doprednej utajenosti). Kanál: AES-128 s 16 B kľúčom, 1 B
  hash kanála v hlavičke, meno odosielateľa v šifrovanom texte. Bez kľúčov uzly vidia: typ trasy a paketu,
  1 B hash cieľa a zdroja (DM), trasu (hash každého opakovača `path_hash_mode+1` B, u nás 2 B), veľkosť, ACK
  (nešifrovaný CRC). Advert je nešifrovaný a podpísaný (kľúč, meno, poloha ak je nastavená — psst ju nenastavuje).
  Pravdivo na psst.pro/docs/<sk|en>/lora.
- **Android logy:** tag `PsstCore` cez `android.util.Log` (Timber v release nič nepíše) — len prefixy kľúčov a dĺžky.
- **Oprava z Pixelu:** po zrušení dialógu PIN sa appka znova pripájala každých 8/16/30 s a pýtala PIN dookola →
  párovať smie len pripojenie spustené používateľom; chýbajúce spárovanie zastaví automatické pripájanie.
  iOS to otestované nemá (iPhone nebol k dispozícii).

**D161 — LORA-CORE: test na reálnych doskách, opravy z testu, buildy.**
- **Zostava:** Pixel 8 (GrapheneOS, psst test b68, účet qa-lora-a) ↔ Bluetooth ↔ Heltec WiFi LoRa 32 V2.1 „SK Geo Blue“
  ~ LoRa 869,618 MHz ~ LilyGO T-LoRa V2.1-1.6 „sk-geo-ornblu“ ↔ Bluetooth ↔ Mac (knižnica meshcore 2.3.24, skript
  `mac_peer.py`, za psst strana qa-lora-b na webe). Obe dosky firmvér v1.19.0-psstcore.1, preset sedel (appka nič
  nemenila: „preset ok“), dosky ležali vedľa seba. PIN-y zadal Geo priamo na zariadení (Mac: PIN z displeja LilyGO;
  Pixel: PIN Heltecu) — nikde neuložené ani nevypísané.
- **Výsledky** (čas = od odoslania po potvrdenie):
  | test | doručené | čas | signál |
  |---|---|---|---|
  | DM Pixel → doska B | áno | ACK 2,13 s (flood, prvá správa) | B prijala ~0,75 s po odoslaní |
  | DM doska B → Pixel | áno | ACK 0,7 s | RSSI −13 dBm, SNR 9,0 dB |
  | DM v režime lietadlo (bez Wi-Fi, BT zapnutý), oba smery | áno | ACK 0,55 s (priama trasa) | −12 dBm / 9,75 dB |
  | ponuka „Poslať cez LoRa“ offline, oba smery | áno | ACK 0,55 s | −12 dBm / 10,5 dB |
  | súkromný kanál v skupine, Pixel → B a späť | áno | odpoveď o 3 s | −13 dBm / 9,25 dB |
  Výmena kľúčov: karty v šifrovanom DM, obe strany prijali, kontakt na Helteci pridaný automaticky. Tajomstvo
  kanála prešlo len cez šifrovaný psst (na Macu len do súboru 600, potom zmazané z dosky). 🌐 Internet aj 📡 LoRa
  značky sedia; kartu ani zdieľanie kanála časová os neukazuje ako bublinu. Snímky: `docs/lora-core/01–08` (08 = kanály na obrazovke LoRa s varovaním pri verejnom kanáli).
- **Nájdené a opravené:** (1) v DM boli správy LoRa nad oddeľovačom „Dnes“ — zbalená skupina zmien miestnosti sa
  radila podľa najnovšej udalosti; teraz podľa prvej a správa LoRa ostane pod oddeľovačom svojho dňa (3 unit testy;
  iOS to nemá, oddeľovače tam majú čas). (2) Doska čaká na PIN len ~28 s (SMP timeout, `BOND_NONE` hciReason 0x69) —
  text pri párovaní a docs teraz hovoria „do 30 sekúnd, inak vyhľadajte a ťuknite znova“ (Android, iOS, SK/EN).
  (3) iOS bajt repeat (D160).
- **Nepodstatné, nechané:** odstránenie kanála na obrazovke LoRa je bez potvrdenia; čas „naposledy počutý“ pri
  cudzích uzloch ukazuje ich vlastné (niekedy zlé) hodiny.
- **Upratané:** kanály testu zmazané z oboch dosiek (na LilyGO ostali pôvodné Public a #nitra, na Helteci Public),
  testovací kontakt z LilyGO zmazaný; Pixel odhlásený (dáta LoRa zmazané), qa-lora-a/b deaktivované, ich 2 miestnosti
  zálohované (`backups/qa-lora-rooms-20261211-1832.json`) a zmazané. Spárovanie Pixelu s Heltecom a Macu s LilyGO v
  nastaveniach Bluetooth ostáva (Geo môže zabudnúť).

**D162 — LORA-CORE buildy 27.01.0 (Android test b69, stabilný b70 len v dist, iOS b18), CI OFFSET 12.**
- **Android test b69** (`psst` = `r/27.01-lora` @ 2c8a21ca v georgonr/psst-android): testovací kanál stránky
  sťahovania, SHA-256 overené (`release/latest-test.json`). b68 bol len lokálny test na Pixeli (nevydaný).
- **Android stabilný b70** (APK arm64/armv7/x86_64 + AAB): `PSST_RELEASE_CHANNEL=none` →
  `dist/android-b70-stable-nevydane/`, nikam nenahraný; stránka ďalej ukazuje stabilný b67. Pred odoslaním do Play
  ho treba najprv dať na stránku (D119: `publish-android-page.sh stable …`).
- **iOS b18** (`psst` = `r/27.01-lora` @ 3dd9f3c v georgonr/psst-ios): TestFlight, interná skupina psst, nič do
  review; IPA v `dist/ios/`. b17 (prvý LoRa build) je nahradený (oprava bajtu repeat, text PIN 30 s).
- **CI:** 2 behy z povolených 4 (oba iOS). `OFFSET=12` v `android.yml` (ďalší beh 59 → b71 > b70).
- Kontrola vyhľadávania (D84) pri b69 dvakrát zlyhala na emulátore (raz emulátor ostal „offline“ pri 3 GB voľného
  miesta, raz klepnutia podľa pozície pri prihlásení MAS trafili Chrome); tretí pokus aj b70 prešli — nie je to chyba psst.
