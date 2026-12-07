# Draft for DECISIONS.md (R-2701-UX, desktop / download page) — the coordinator numbers and merges it

**D137 — Windows: jeden per-user inštalátor (NSIS) bez reštartu, automatická aktualizácia (R-2701-UX D).**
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

**D138 — Windows podpis cez Microsoft Artifact Signing, zatiaľ len príprava (R-2701-UX E).**
- CI podpíše `psst.exe`, `.dll`, `.node`, odinštalátor aj `setup.exe` (electron-builder `win.azureSignOptions`,
  časová pečiatka `http://timestamp.acs.microsoft.com`) len ak existujú všetky secrets `AZURE_TENANT_ID`,
  `AZURE_CLIENT_ID`, `AZURE_CLIENT_SECRET`, `ARTIFACT_SIGNING_ENDPOINT`, `ARTIFACT_SIGNING_ACCOUNT`,
  `ARTIFACT_SIGNING_PROFILE`; potom overí podpisy (`Get-AuthenticodeSignature` = Valid). Bez nich build ostáva
  nepodpísaný (warning), ako doteraz.
- Postup v Azure (predplatné, `Microsoft.CodeSigning`, účet West Europe, overenie identity MACET, s.r.o. 1–30
  pracovných dní, profil Public Trust, app registration, rola **Artifact Signing Certificate Profile Signer**):
  `docs/windows-signing-azure.md`.

**D139 — Stránka na stiahnutie: staršie verzie a dokumentácia (R-2701-UX F).**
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
psst, bude mať dve inštalácie (ďalší setup.exe MSI zase odstráni). Podpis Windows čaká na Azure (D138).

## Deploy note (coordinator; nothing was done on the server)
1. Back up: `downloads/{latest.json,latest-test.json,index.html}`, `scripts/downloads.py`, nginx `psst.conf`.
2. Copy `server/scripts/downloads.py` → `/opt/psst/server/scripts/downloads.py` (owner/mode as before).
3. nginx: apply the `/download/archive/` location + `exe` type from `server/templates/nginx/psst.conf`
   (as the template is rendered for the server), `nginx -t`, reload.
4. `sudo -u psst-dl /opt/psst/server/scripts/downloads.py seed-history android:59=26.11.2 android:61=26.12.0
   macos:40=26.11.2 macos:43=26.12.0 windows:38=26.11.1 windows:41=26.12.0` (computes SHA-256 of 12 files, ~2 GB
   read; re-renders index.html).
5. Check: `curl -s https://app.psst.pro/download/history.json`, open the page (section collapsed),
   `python3 scripts/release/check-download-page.py release/latest.json release/latest-test.json` → all OK.
6. Merge `r/ux-desktop` to main only after steps 2–5 (the daily check fails while history.json is missing) and after
   psst-web `r/27.01-ux` (desktop packaging commits) is merged into `psst` — the next Web + Desktop run on main then
   publishes the first `-setup.exe` (b42 MSI → history as 27.01.0, hidden until a newer version).
