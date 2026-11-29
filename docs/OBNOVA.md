# Obnova psst na nový server zo zálohy v Backblaze B2

Návod pre prípad, že server ubuntu-tt zanikne alebo sa psst sťahuje inam (DECISIONS D116). Celý psst sa obnoví zo
šifrovanej zálohy restic v Backblaze B2. Trvá to približne hodinu, väčšinu času zaberie DNS a štart služieb.
Neobsahuje heslá, len miesto, kde ležia.

## Čo budete potrebovať

| Čo | Kde leží |
|---|---|
| Heslo repozitára restic | `~/psst-keys/restic-psst.txt` na Macu majiteľa (na serveri `/etc/psst-backup/restic.pass`). **Bez neho sa záloha nedá obnoviť — nikto ju nevie dešifrovať, ani Backblaze.** |
| Kľúč Backblaze B2 (len pre úložisko `psst-zalohy-macet`) | `~/psst-keys/backblaze.env` (`B2_KEY_ID`, `B2_APP_KEY`) |
| Úložisko a repozitár | B2 `psst-zalohy-macet`, región `eu-central-003`; repozitár `s3:s3.eu-central-003.backblazeb2.com/psst-zalohy-macet/ubuntu-tt` |
| SSH kľúč na nový server | váš kľúč pri objednávke VPS |
| Prístup k DNS psst.pro | registrátor domény (Webglobe) |
| Repozitár psst (git) | GitHub `georgonr/psst`, vetva `main` (len na čítanie návodov; súbory servera sú v zálohe) |

Čo záloha obsahuje (každý deň okolo 03:30–03:45, 10 denných a 4 týždenné):

- `/var/tmp/psst-offsite/`: `synapse.dump` a `mas.dump` (pg_dump; správy, miestnosti, účty, relácie, rezervované mená),
  `globals.sql` (roly DB bez hesiel), `admin-notes.sqlite`.
- `/opt/psst/server/`: celý adresár servera.
  - `.env`, `secrets/` (podpisové kľúče MAS, kľúče APNs/FCM, tajomstvá administrácie), `compose.yml`, `scripts/`, `templates/`;
  - `data/synapse` (media store a podpisový kľúč Synapse), `data/config` (nginx, Synapse, MAS, LiveKit, coturn…),
    `data/admin`, `data/certbot/conf` (certifikáty);
  - `app/` (web), `downloads/`, `www/`, `mas/` (patchnutá MAS).
  - Bez `data/postgres`, tú nahradia dumpy, a bez `backups/`.
- `/opt/psst/archive-macet-final`, `/etc/cron.d/psst`, jednotky `psst-offsite-backup.{service,timer}`.

## 1. Nový server a DNS

1. Objednajte VPS podľa `server/DEPLOY-CHECKLIST.md` §1 (Ubuntu LTS, verejná IPv4, root cez SSH kľúč).
2. Firewall poskytovateľa: prichádzajúce povoľte **22/tcp, 80/tcp, 443/tcp, 7881/tcp, 7882/udp** (ICMP voliteľne);
   odchádzajúce neobmedzujte. Podrobnosti sú v `DEPLOY-CHECKLIST.md` §3.
3. DNS: A záznamy `psst.pro`, `www`, `chat`, `app`, `call` na novú IP (`DEPLOY-CHECKLIST.md` §2), bez AAAA. Kým sa DNS
   nerozšíri, pokračujte ďalšími krokmi.

## 2. restic a prístupy na novom serveri

```sh
sudo apt-get update && sudo apt-get install -y --no-install-recommends restic
sudo install -d -m 700 /etc/psst-backup
sudo nano /etc/psst-backup/b2.env          # 3 riadky, hodnoty z ~/psst-keys/backblaze.env:
#   AWS_ACCESS_KEY_ID=<B2_KEY_ID>
#   AWS_SECRET_ACCESS_KEY=<B2_APP_KEY>
#   RESTIC_REPOSITORY=s3:s3.eu-central-003.backblazeb2.com/psst-zalohy-macet/ubuntu-tt
sudo nano /etc/psst-backup/restic.pass     # obsah ~/psst-keys/restic-psst.txt (jeden riadok)
sudo chmod 600 /etc/psst-backup/*
```

Heslá nekopírujte cez chat ani e-mail. Použite `scp` z Macu, alebo ich vložte priamo do editora v SSH relácii.

```sh
sudo -i
set -a; . /etc/psst-backup/b2.env; set +a; export RESTIC_PASSWORD_FILE=/etc/psst-backup/restic.pass
restic snapshots                                  # zoznam záloh; vyberte najnovšiu (alebo ID staršej)
restic restore latest --target /var/tmp/obnova    # ~1–2 GB
ls /var/tmp/obnova/var/tmp/psst-offsite           # synapse.dump mas.dump globals.sql admin-notes.sqlite
```

## 3. Súbory servera na miesto

Všetko ako root, v tej istej relácii.

```sh
mkdir -p /opt/psst
cp -a /var/tmp/obnova/opt/psst/server /opt/psst/
cp -a /var/tmp/obnova/opt/psst/archive-macet-final /opt/psst/ 2>/dev/null || true
cp -a /var/tmp/obnova/etc/cron.d/psst /etc/cron.d/psst
cd /opt/psst/server
ls -la .env secrets/mas data/synapse/*.signing.key   # musia existovať
mkdir -p data/postgres && chmod 700 data
```

Restic obnoví vlastníkov a práva súborov: Synapse 991, administrácia 10001, MAS 65532.

## 4. Docker a databázy

```sh
curl -fsSL https://get.docker.com | sh            # rovnako ako deploy.sh
cd /opt/psst/server
docker compose build -q mas admin                 # psst-mas (mas/mas-cli je v zálohe) a administrácia
docker compose run --rm --no-deps -T --entrypoint sh postgres -c 'chown -R postgres:postgres /var/lib/postgresql && chmod 700 /var/lib/postgresql'
docker compose up -d postgres
until docker compose exec -T postgres pg_isready -U synapse -q; do sleep 2; done
D=/var/tmp/obnova/var/tmp/psst-offsite
docker compose exec -T postgres psql -U synapse -d synapse -qc "CREATE DATABASE mas ENCODING 'UTF8' LC_COLLATE 'C' LC_CTYPE 'C' TEMPLATE template0"
docker compose exec -T postgres pg_restore -U synapse -d synapse --no-owner --clean --if-exists < $D/synapse.dump
docker compose exec -T postgres psql -U synapse -d synapse -qc "DO \$\$ BEGIN IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'psst_admin_ro') THEN CREATE ROLE psst_admin_ro LOGIN; END IF; END \$\$"
docker compose exec -T postgres pg_restore -U synapse -d mas --no-owner < $D/mas.dump
```

Výstup `pg_restore` pri `--clean` môže obsahovať varovania o neexistujúcich objektoch. Tie sú v poriadku, skutočné
chyby nie. Ostrá databáza `synapse` sa vytvorí pri prvom štarte kontajnera z `.env`. Jej heslo `POSTGRES_PASSWORD` je
v obnovenom `.env`.

## 5. Štart a nasadenie

```sh
cd /opt/psst/server
./deploy.sh <NOVÁ_IP> <email>      # IP do .env, LiveKit/coturn, certifikáty, roly DB, cron, štart všetkého
```

`deploy.sh` je idempotentný: existujúce `.env`, `secrets/` a dáta nechá, vygeneruje len to, čo chýba. Ak sa IP
nezmenila, certifikáty z `data/certbot/conf` sa použijú hneď. Pri novej IP ich Let's Encrypt vydá, keď DNS ukazuje na
nový server.

Potom zapnite zálohu na B2 na novom serveri (pokračuje v tom istom repozitári):

```sh
sudo scripts/offsite-setup.sh                      # systemd timer 03:30
sudo systemctl start psst-offsite-backup.service   # prvá záloha z nového servera
```

## 6. Kontrola

- `sudo scripts/healthcheck.sh` musí skončiť bez chyby.
- Prihlásenie na https://app.psst.pro (napríklad účtom gg), staré správy v rozhovoroch, odoslanie novej správy,
  hovor medzi dvoma účtami.
- Registrácia: na https://chat.psst.pro/auth/register sa zobrazí hCaptcha.
- https://app.psst.pro/admin/: počty používateľov, rezervované mená, stav zálohy.
- Appky v telefónoch sa prihlásia samy. Šifrované správy ostanú čitateľné, lebo kľúče sú v zariadeniach a v záložnom
  kľúči používateľov, nie na serveri. Podpisový kľúč Synapse a kľúče MAS sú zo zálohy, takže prihlásenia ostávajú
  platné.
- Push na iPhone a Android funguje, lebo kľúče APNs/FCM sú v `secrets/`.

Nakoniec zmažte `/var/tmp/obnova` (`rm -rf /var/tmp/obnova`).

## Skúška obnovy bez zásahu do ostrého servera

```sh
sudo /opt/psst/server/scripts/offsite-restore-test.sh      # obnoví latest do /var/tmp, dočasný PostgreSQL bez siete,
                                                           # porovná počty s ostrým serverom, všetko zmaže
```
