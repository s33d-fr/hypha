---
id: self-hosting
path: /hr/docs/self-hosting/
title: Vlastiti hosting
nav: Vlastiti hosting
section: Administracija
order: 53
updated: 2026-11-21
description: "Instalirajte HYPHA na vlastiti poslužitelj s Docker Composeom (paket Libre): zahtjevi, instalacija, računi, lokalna umjetna inteligencija, ažuriranje, sigurnosna kopija. Vaši podaci ostaju kod vas."
lead: Isti softver kao hypha.s33d.fr, na vašem računalu, besplatno i bez ograničenja. Vaše metrike, dnevnici i tragovi ostaju u vašoj bazi PostgreSQL.
---
## Zahtjevi

- 64-bitni Linux poslužitelj (amd64 ili arm64) s Dockerom i Docker Composeom.
- Memorija i disk prema broju nadziranih hostova i zadržavanju dnevnika.
- DNS ime i njegov TLS certifikat (`fullchain.pem`, `privkey.pem`) ili, za isprobavanje, samopotpisani certifikat (vidi [Isprobavanje na lokalnoj mreži](#trial-on-a-local-network)). Objavljen je samo HTTPS port.

## Instalacija

```bash
mkdir hypha && cd hypha
curl -fsSLO https://hypha.s33d.fr/auto-hebergement/docker-compose.yml
curl -fsSL https://hypha.s33d.fr/auto-hebergement/env.example -o .env
```

Ispunite `.env`. Četiri obvezne vrijednosti:

```bash
HYPHA_DB_PASSWORD=     # openssl rand -hex 24
HYPHA_PUBLIC_URL=      # https://hypha.your-domain.com
HYPHA_ADMIN_PASSWORD=  # password of the "admin" account
HYPHA_SECRET=          # openssl rand -hex 32
```

Instalirajte certifikat, a zatim pokrenite:

```bash
mkdir certs
cp /path/fullchain.pem /path/privkey.pem certs/
docker compose up -d
```

Pri prvom pokretanju HYPHA stvara bazu, organizaciju (`HYPHA_ORG_NAME`), administratorski račun (`HYPHA_ADMIN_LOGIN`, prema zadanim postavkama `admin`) i šest osnovnih monitora. Otvorite `HYPHA_PUBLIC_URL` i prijavite se. Ta je adresa ujedno očekivano podrijetlo zapisivanja iz sučelja (zaštita od krivotvorenja zahtjeva): HYPHA otvarajte preko nje.

Zatim instalirajte agente iz **Postavke › Instalirajte agenta**: naredba preuzima agenta s vašeg poslužitelja i povezuje ga s njim (`HYPHA_URL`).

## Isprobavanje na lokalnoj mreži

Bez DNS imena ili tijela za izdavanje certifikata dovoljan je samopotpisani certifikat za adresu poslužitelja (ovdje `192.0.2.20`, zamijenite je svojom):

```bash
mkdir -p certs
openssl req -x509 -newkey rsa:2048 -nodes -days 825 -subj "/CN=192.0.2.20" \
  -addext "subjectAltName=IP:192.0.2.20" \
  -keyout certs/privkey.pem -out certs/fullchain.pem
```

`HYPHA_PUBLIC_URL` tada je `https://192.0.2.20`. Vaš preglednik pri prvom posjetu označava taj certifikat kao sumnjiv. Stranica **Postavke › Instalirajte agenta** prepoznaje ga: njezine naredbe prikvačuju javni ključ vašeg poslužitelja (`HYPHA_TLS_PIN`), koji instalacijski program, a zatim agent provjeravaju pri svakoj vezi. Na Windowsu naredba preuzima pomoću `curl.exe`, uključenog od Windows Servera 2019 i Windowsa 10 1803.

Da biste obnovili taj certifikat bez diranja agenata, zadržite isti ključ: `-key certs/privkey.pem` umjesto `-newkey rsa:2048 -nodes -keyout certs/privkey.pem`, a zatim `docker compose restart nginx`.

## Što sadrži komplet

| Servis | Uloga |
|---|---|
| `db` | PostgreSQL 18; podaci u volumenu `hypha-db` |
| `migrate` | ažurira shemu, a zatim staje |
| `api` | API HYPHA i unos agenata |
| `worker` | monitori, sintetički testovi, obavijesti, particije baze |
| `nginx` | sučelje, potpisane izvršne datoteke agenta, jedini objavljeni port (HTTPS) |

Javne slike: `registre-vm.s33d.fr/hypha/server` i `registre-vm.s33d.fr/hypha/web`, za amd64 i arm64.

## Korisne postavke

| Varijabla | Namjena |
|---|---|
| `HYPHA_SMTP_HOST`, `_PORT`, `_USER`, `_PASSWORD`, `_FROM`, `_SECURITY` | slanje alarma e-poštom |
| `HYPHA_OIDC_ISSUER`, `_CLIENT_ID`, `_CLIENT_SECRET` | prijava OpenID Connect uz lokalne račune; ulaze samo pozvani računi |
| `HYPHA_VAPID_PRIVATE_KEY`, `HYPHA_VAPID_SUBJECT` | push obavijesti na telefone i računala: ključ generira `docker compose exec api python -m hypha vapid-key` (vidi [Mobilna aplikacija](/hr/docs/mobile-app/)); ako je prazno, kanal je isključen |
| `HYPHA_PUSH_RELAY` | obavijesti aplikacija HYPHA za iPhone i Android: `https://hypha.s33d.fr` ih šalje preko releja tvrtke S33D, koji prima ulaznicu uređaja i obavijest šifriranu s kraja na kraj koju ne može pročitati; prazno (zadano) isključuje te obavijesti, a prijava i pregled u aplikacijama i dalje rade |
| `HYPHA_LLM_URL`, `HYPHA_LLM_MODEL` | vaš poslužitelj modela u stilu Ollame, dostupan iz spremnika `api`, i ime modela na njemu, za objašnjenja ispada i analize nakon incidenta; ako je prazno, funkcija je isključena |
| `HYPHA_LLM_TIMEOUT_S` | najduže čekanje na odgovor modela u sekundama (prema zadanim postavkama 90); bez GPU-a mali model treba nekoliko minuta za čitanje konteksta ispada: 600 (najviše 900 iza nginxa kompleta) |
| `HYPHA_INGEST_RATE_PER_MIN` | zahtjeva u minuti po ključu za unos, po API procesu; 0 (zadano kod vlastitog hostinga): bez ograničenja. Iznad toga odgovor 429 i agent kasnije ponovno šalje |
| `HYPHA_ALLOW_PRIVATE_TARGETS` | dopušta sintetičke testove i webhookove prema internim adresama |
| `HYPHA_LOG_LEVEL` | razina dnevnika poslužitelja |
| `HYPHA_OTEL_ENDPOINT`, `HYPHA_OTEL_SAMPLE` | tragovi samog poslužitelja preko OTLP releja agenta |

## Računi

Kod vlastitog hostinga računi su lokalni. Dodajte ih iz **Postavke › Članovi** ili iz naredbenog retka:

```bash
docker compose exec api python -m hypha create-user --org <slug> --login maria --role member
```

## Ažuriranje

```bash
# in .env: HYPHA_VERSION=<new version>
docker compose pull
docker compose up -d
```

Servis `migrate` izvršava migracije prije ponovnog pokretanja API-ja. Komplet poslužuje potpisane izvršne datoteke agenta i njihov potpis: vaši se agenti ažuriraju s vašeg poslužitelja (vidi [Flota i ažuriranja](/hr/docs/fleet/)).

## Sigurnosna kopija

```bash
docker compose exec -T db pg_dump -U hypha -Fc hypha > hypha-$(date +%F).dump
```

## Licence

Poslužitelj i sučelje distribuiraju se pod licencom **AGPL v3**, agent pod licencom **Apache 2.0**. Paket Libre nema ograničenja ni naplate. Podrška s jamčenim vremenima odgovora dio je paketa Entreprise hostirane usluge.
