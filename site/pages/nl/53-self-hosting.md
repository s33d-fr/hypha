---
id: self-hosting
path: /nl/docs/self-hosting/
title: Zelf hosten
nav: Zelf hosten
section: Beheren
order: 53
updated: 2026-11-21
description: "Installeer HYPHA op je eigen server met Docker Compose (abonnement Libre): vereisten, installatie, accounts, lokale AI, update, back-up. Je gegevens blijven bij jou."
lead: Dezelfde software als hypha.s33d.fr, op je eigen machine, gratis en zonder limieten. Je metrieken, logboeken en traces blijven in je PostgreSQL-database.
---
## Vereisten

- Een 64-bits Linux-server (amd64 of arm64) met Docker en Docker Compose.
- Geheugen en schijfruimte naar het aantal bewaakte hosts en de bewaartermijn van logboeken.
- Een DNS-naam en het bijbehorende TLS-certificaat (`fullchain.pem`, `privkey.pem`) of, voor een proef, een zelfondertekend certificaat (zie [Proef op een lokaal netwerk](#trial-on-a-local-network)). Alleen de HTTPS-poort wordt gepubliceerd.

## Installeren

```bash
mkdir hypha && cd hypha
curl -fsSLO https://hypha.s33d.fr/auto-hebergement/docker-compose.yml
curl -fsSL https://hypha.s33d.fr/auto-hebergement/env.example -o .env
```

Vul `.env` in. De vier verplichte waarden:

```bash
HYPHA_DB_PASSWORD=     # openssl rand -hex 24
HYPHA_PUBLIC_URL=      # https://hypha.your-domain.com
HYPHA_ADMIN_PASSWORD=  # password of the "admin" account
HYPHA_SECRET=          # openssl rand -hex 32
```

Installeer het certificaat en start daarna:

```bash
mkdir certs
cp /path/fullchain.pem /path/privkey.pem certs/
docker compose up -d
```

Bij de eerste start maakt HYPHA de database aan, de organisatie (`HYPHA_ORG_NAME`), het beheeraccount (`HYPHA_ADMIN_LOGIN`, standaard `admin`) en zes basismonitoren. Open `HYPHA_PUBLIC_URL` en meld je aan. Dit adres is ook de verwachte oorsprong van de schrijfacties van de interface (bescherming tegen request forgery): open HYPHA er dus via.

Installeer daarna de agents via **Instellingen › Agent installeren**: de opdracht downloadt de agent van je server en koppelt hem eraan (`HYPHA_URL`).

## Proef op een lokaal netwerk

Zonder DNS-naam of certificeringsinstantie volstaat een zelfondertekend certificaat voor het serveradres (hier `192.0.2.20`, vervang dit door het jouwe):

```bash
mkdir -p certs
openssl req -x509 -newkey rsa:2048 -nodes -days 825 -subj "/CN=192.0.2.20" \
  -addext "subjectAltName=IP:192.0.2.20" \
  -keyout certs/privkey.pem -out certs/fullchain.pem
```

`HYPHA_PUBLIC_URL` is dan `https://192.0.2.20`. Je browser markeert dit certificaat bij het eerste bezoek. De pagina **Instellingen › Agent installeren** herkent het: haar opdrachten zetten de publieke sleutel van je server vast (`HYPHA_TLS_PIN`), die het installatieprogramma en daarna de agent bij elke verbinding controleren. Op Windows downloadt de opdracht met `curl.exe`, dat sinds Windows Server 2019 en Windows 10 1803 is meegeleverd.

Om dit certificaat te vernieuwen zonder de agents aan te raken, houd je dezelfde sleutel: `-key certs/privkey.pem` in plaats van `-newkey rsa:2048 -nodes -keyout certs/privkey.pem`, en daarna `docker compose restart nginx`.

## Wat de kit bevat

| Service | Rol |
|---|---|
| `db` | PostgreSQL 18; gegevens in het volume `hypha-db` |
| `migrate` | werkt het schema bij en stopt daarna |
| `api` | HYPHA-API en inname van de agents |
| `worker` | monitoren, synthetische tests, meldingen, databasepartities |
| `nginx` | interface, ondertekende agentbinaries, de enige gepubliceerde poort (HTTPS) |

Openbare images: `registre-vm.s33d.fr/hypha/server` en `registre-vm.s33d.fr/hypha/web`, voor amd64 en arm64.

## Nuttige instellingen

| Variabele | Doel |
|---|---|
| `HYPHA_SMTP_HOST`, `_PORT`, `_USER`, `_PASSWORD`, `_FROM`, `_SECURITY` | alarmen per e-mail versturen |
| `HYPHA_OIDC_ISSUER`, `_CLIENT_ID`, `_CLIENT_SECRET` | aanmelden via OpenID Connect, naast lokale accounts; alleen uitgenodigde accounts komen binnen |
| `HYPHA_VAPID_PRIVATE_KEY`, `HYPHA_VAPID_SUBJECT` | pushmeldingen naar telefoons en computers: sleutel gegenereerd met `docker compose exec api python -m hypha vapid-key` (zie [Mobiele app](/nl/docs/mobile-app/)); leeg staat het kanaal uit |
| `HYPHA_PUSH_RELAY` | meldingen van de HYPHA-apps voor iPhone en Android: `https://hypha.s33d.fr` stuurt ze via de relay van S33D, die een apparaatticket en een end-to-end versleutelde melding ontvangt die hij niet kan lezen; leeg (standaard) staan deze meldingen uit, aanmelden en raadplegen in de apps werken gewoon |
| `HYPHA_LLM_URL`, `HYPHA_LLM_MODEL` | je modelserver in Ollama-stijl, bereikbaar vanuit de container `api`, en de modelnaam erop, voor uitleg bij storingen en post-mortems; leeg staat de functie uit |
| `HYPHA_LLM_TIMEOUT_S` | maximale wachttijd op een antwoord van het model, in seconden (standaard 90); zonder GPU heeft een klein model enkele minuten nodig om de context van een storing te lezen: 600 (hoogstens 900 achter de nginx van de kit) |
| `HYPHA_INGEST_RATE_PER_MIN` | verzoeken per minuut en per ingestiesleutel, per API-proces; 0 (standaard bij zelf hosten): geen limiet. Daarboven een antwoord 429 en de agent verstuurt later opnieuw |
| `HYPHA_ALLOW_PRIVATE_TARGETS` | synthetische tests en webhooks naar interne adressen toestaan |
| `HYPHA_LOG_LEVEL` | logniveau van de server |
| `HYPHA_OTEL_ENDPOINT`, `HYPHA_OTEL_SAMPLE` | traces van de server zelf, via de OTLP-relay van een agent |

## Accounts

Bij zelf hosten zijn accounts lokaal. Voeg ze toe via **Instellingen › Leden** of op de opdrachtregel:

```bash
docker compose exec api python -m hypha create-user --org <slug> --login maria --role member
```

## Updaten

```bash
# in .env: HYPHA_VERSION=<new version>
docker compose pull
docker compose up -d
```

De service `migrate` voert de migraties uit voordat de API herstart. De kit serveert de ondertekende agentbinaries en hun handtekening: je agents updaten vanaf je eigen server (zie [Serverpark en updates](/nl/docs/fleet/)).

## Back-up maken

```bash
docker compose exec -T db pg_dump -U hypha -Fc hypha > hypha-$(date +%F).dump
```

## Licenties

De server en de interface worden verspreid onder de licentie **AGPL v3**, de agent onder de licentie **Apache 2.0**. Het abonnement Libre kent geen limiet en geen facturering. Ondersteuning met gegarandeerde reactietijden maakt deel uit van het abonnement Entreprise van de gehoste dienst.
