---
id: self-hosting
path: /nb/docs/self-hosting/
title: Egendrift
nav: Egendrift
section: Administrer
order: 53
updated: 2026-11-21
description: "Installer HYPHA på din egen server med Docker Compose (abonnementet Libre): krav, installasjon, kontoer, lokal KI, oppdatering, sikkerhetskopi. Dataene dine blir hos deg."
lead: Den samme programvaren som hypha.s33d.fr, på maskinen din, gratis og uten grenser. Metrikkene, loggene og sporingene dine blir i din PostgreSQL-database.
---
## Krav

- En 64-bits Linux-server (amd64 eller arm64) med Docker og Docker Compose.
- Minne og disk etter antall overvåkede verter og oppbevaringstiden for logger.
- Et DNS-navn og TLS-sertifikatet til det (`fullchain.pem`, `privkey.pem`), eller, for en prøve, et selvsignert sertifikat (se [Prøve på et lokalt nettverk](#trial-on-a-local-network)). Bare HTTPS-porten publiseres.

## Installer

```bash
mkdir hypha && cd hypha
curl -fsSLO https://hypha.s33d.fr/auto-hebergement/docker-compose.yml
curl -fsSL https://hypha.s33d.fr/auto-hebergement/env.example -o .env
```

Fyll ut `.env`. De fire obligatoriske verdiene:

```bash
HYPHA_DB_PASSWORD=     # openssl rand -hex 24
HYPHA_PUBLIC_URL=      # https://hypha.your-domain.com
HYPHA_ADMIN_PASSWORD=  # password of the "admin" account
HYPHA_SECRET=          # openssl rand -hex 32
```

Installer sertifikatet, og start deretter:

```bash
mkdir certs
cp /path/fullchain.pem /path/privkey.pem certs/
docker compose up -d
```

Ved første oppstart oppretter HYPHA databasen, organisasjonen (`HYPHA_ORG_NAME`), administrasjonskontoen (`HYPHA_ADMIN_LOGIN`, `admin` som standard) og seks grunnleggende overvåkere. Åpne `HYPHA_PUBLIC_URL` og logg inn. Denne adressen er også den forventede opprinnelsen for skrivinger fra grensesnittet (beskyttelse mot forfalskede forespørsler): åpne HYPHA via den.

Installer deretter agentene fra **Innstillinger › Installer agenten**: kommandoen laster ned agenten fra serveren din og knytter den til den (`HYPHA_URL`).

## Prøve på et lokalt nettverk

Uten DNS-navn eller sertifiseringsinstans er et selvsignert sertifikat for serveradressen nok (her `192.0.2.20`, erstatt den med din):

```bash
mkdir -p certs
openssl req -x509 -newkey rsa:2048 -nodes -days 825 -subj "/CN=192.0.2.20" \
  -addext "subjectAltName=IP:192.0.2.20" \
  -keyout certs/privkey.pem -out certs/fullchain.pem
```

`HYPHA_PUBLIC_URL` blir da `https://192.0.2.20`. Nettleseren din markerer dette sertifikatet ved første besøk. Siden **Innstillinger › Installer agenten** gjenkjenner det: kommandoene fester den offentlige nøkkelen til serveren din (`HYPHA_TLS_PIN`), som installasjonsprogrammet og deretter agenten kontrollerer ved hver tilkobling. På Windows laster kommandoen ned med `curl.exe`, som følger med siden Windows Server 2019 og Windows 10 1803.

For å fornye dette sertifikatet uten å røre agentene beholder du den samme nøkkelen: `-key certs/privkey.pem` i stedet for `-newkey rsa:2048 -nodes -keyout certs/privkey.pem`, og deretter `docker compose restart nginx`.

## Hva pakken inneholder

| Tjeneste | Rolle |
|---|---|
| `db` | PostgreSQL 18; data i volumet `hypha-db` |
| `migrate` | oppdaterer skjemaet og stopper deretter |
| `api` | HYPHA-API og agentinnsamling |
| `worker` | overvåkere, syntetiske tester, varsler, databasepartisjoner |
| `nginx` | grensesnitt, signerte agentprogrammer, den eneste publiserte porten (HTTPS) |

Offentlige images: `registre-vm.s33d.fr/hypha/server` og `registre-vm.s33d.fr/hypha/web`, for amd64 og arm64.

## Nyttige innstillinger

| Variabel | Formål |
|---|---|
| `HYPHA_SMTP_HOST`, `_PORT`, `_USER`, `_PASSWORD`, `_FROM`, `_SECURITY` | sending av alarmer med e-post |
| `HYPHA_OIDC_ISSUER`, `_CLIENT_ID`, `_CLIENT_SECRET` | pålogging med OpenID Connect, i tillegg til lokale kontoer; bare inviterte kontoer slipper inn |
| `HYPHA_VAPID_PRIVATE_KEY`, `HYPHA_VAPID_SUBJECT` | push-varsler til telefoner og datamaskiner: nøkkel generert av `docker compose exec api python -m hypha vapid-key` (se [Mobilapp](/nb/docs/mobile-app/)); tom, og kanalen er av |
| `HYPHA_PUSH_RELAY` | varsler fra HYPHA-appene for iPhone og Android: `https://hypha.s33d.fr` sender dem gjennom S33Ds relé, som mottar en enhetsbillett og et ende-til-ende-kryptert varsel det ikke kan lese; tom (standard) er disse varslene slått av, mens pålogging og visning i appene fortsatt virker |
| `HYPHA_LLM_URL`, `HYPHA_LLM_MODEL` | din modellserver av Ollama-typen, som kan nås fra containeren `api`, og modellnavnet på den, for forklaringer av driftsstans og etteranalyser; tom, og funksjonen er av |
| `HYPHA_LLM_TIMEOUT_S` | maksimal ventetid på et modellsvar, i sekunder (90 som standard); uten GPU bruker en liten modell flere minutter på å lese konteksten til en driftsstans: 600 (900 på det meste bak nginx i pakken) |
| `HYPHA_INGEST_RATE_PER_MIN` | forespørsler per minutt og per innsamlingsnøkkel, per API-prosess; 0 (standard ved egendrift): ingen grense. Utover den kommer svar 429 og agenten sender på nytt senere |
| `HYPHA_ALLOW_PRIVATE_TARGETS` | tillate syntetiske tester og webhooks mot interne adresser |
| `HYPHA_LOG_LEVEL` | loggnivå for serveren |
| `HYPHA_OTEL_ENDPOINT`, `HYPHA_OTEL_SAMPLE` | sporinger av selve serveren, via OTLP-relayet til en agent |

## Kontoer

Ved egendrift er kontoene lokale. Legg dem til fra **Innstillinger › Medlemmer**, eller fra kommandolinjen:

```bash
docker compose exec api python -m hypha create-user --org <slug> --login maria --role member
```

## Oppdater

```bash
# in .env: HYPHA_VERSION=<new version>
docker compose pull
docker compose up -d
```

Tjenesten `migrate` kjører migreringene før API-et starter på nytt. Pakken serverer de signerte agentprogrammene og signaturen deres: agentene dine oppdateres fra serveren din (se [Serverpark og oppdateringer](/nb/docs/fleet/)).

## Ta sikkerhetskopi

```bash
docker compose exec -T db pg_dump -U hypha -Fc hypha > hypha-$(date +%F).dump
```

## Lisenser

Serveren og grensesnittet distribueres under lisensen **AGPL v3**, agenten under lisensen **Apache 2.0**. Abonnementet Libre har ingen grense og ingen fakturering. Support med garanterte responstider er en del av abonnementet Entreprise i den driftede tjenesten.
