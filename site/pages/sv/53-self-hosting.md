---
id: self-hosting
path: /sv/docs/self-hosting/
title: Egen drift
nav: Egen drift
section: Administrera
order: 53
updated: 2026-11-21
description: "Installera HYPHA på din egen server med Docker Compose (planen Libre): krav, installation, konton, lokal AI, uppdatering, säkerhetskopia. Dina data stannar hos dig."
lead: Samma programvara som hypha.s33d.fr, på din egen maskin, gratis och utan begränsningar. Dina mätvärden, loggar och spårningar stannar i din PostgreSQL-databas.
---
## Krav

- En 64-bitars Linux-server (amd64 eller arm64) med Docker och Docker Compose.
- Minne och disk efter antalet övervakade värdar och lagringstiden för loggar.
- Ett DNS-namn och dess TLS-certifikat (`fullchain.pem`, `privkey.pem`) eller, för ett prov, ett självsignerat certifikat (se [Prov på ett lokalt nätverk](#trial-on-a-local-network)). Bara HTTPS-porten publiceras.

## Installera

```bash
mkdir hypha && cd hypha
curl -fsSLO https://hypha.s33d.fr/auto-hebergement/docker-compose.yml
curl -fsSL https://hypha.s33d.fr/auto-hebergement/env.example -o .env
```

Fyll i `.env`. De fyra obligatoriska värdena:

```bash
HYPHA_DB_PASSWORD=     # openssl rand -hex 24
HYPHA_PUBLIC_URL=      # https://hypha.your-domain.com
HYPHA_ADMIN_PASSWORD=  # password of the "admin" account
HYPHA_SECRET=          # openssl rand -hex 32
```

Installera certifikatet och starta sedan:

```bash
mkdir certs
cp /path/fullchain.pem /path/privkey.pem certs/
docker compose up -d
```

Vid första starten skapar HYPHA databasen, organisationen (`HYPHA_ORG_NAME`), administrationskontot (`HYPHA_ADMIN_LOGIN`, som standard `admin`) och sex basövervakare. Öppna `HYPHA_PUBLIC_URL` och logga in. Den här adressen är också den förväntade ursprungsadressen för gränssnittets skrivningar (skydd mot förfalskade förfrågningar): öppna HYPHA via den.

Installera sedan agenterna från **Inställningar › Installera agenten**: kommandot laddar ned agenten från din server och länkar den till servern (`HYPHA_URL`).

## Prov på ett lokalt nätverk

Utan DNS-namn eller certifikatutfärdare räcker ett självsignerat certifikat för serveradressen (här `192.0.2.20`, ersätt den med din):

```bash
mkdir -p certs
openssl req -x509 -newkey rsa:2048 -nodes -days 825 -subj "/CN=192.0.2.20" \
  -addext "subjectAltName=IP:192.0.2.20" \
  -keyout certs/privkey.pem -out certs/fullchain.pem
```

`HYPHA_PUBLIC_URL` är då `https://192.0.2.20`. Din webbläsare flaggar det här certifikatet vid första besöket. Sidan **Inställningar › Installera agenten** känner igen det: dess kommandon fäster din servers publika nyckel (`HYPHA_TLS_PIN`), som installationsprogrammet och sedan agenten kontrollerar vid varje anslutning. På Windows laddar kommandot ned med `curl.exe`, som ingår sedan Windows Server 2019 och Windows 10 1803.

För att förnya det här certifikatet utan att röra agenterna behåller du samma nyckel: `-key certs/privkey.pem` i stället för `-newkey rsa:2048 -nodes -keyout certs/privkey.pem`, och sedan `docker compose restart nginx`.

## Vad paketet innehåller

| Tjänst | Roll |
|---|---|
| `db` | PostgreSQL 18; data i volymen `hypha-db` |
| `migrate` | uppdaterar schemat och stannar sedan |
| `api` | HYPHA-API och agenternas inmatning |
| `worker` | övervakare, syntetiska tester, aviseringar, databaspartitioner |
| `nginx` | gränssnitt, signerade agentbinärer, den enda publicerade porten (HTTPS) |

Publika avbilder: `registre-vm.s33d.fr/hypha/server` och `registre-vm.s33d.fr/hypha/web`, för amd64 och arm64.

## Användbara inställningar

| Variabel | Syfte |
|---|---|
| `HYPHA_SMTP_HOST`, `_PORT`, `_USER`, `_PASSWORD`, `_FROM`, `_SECURITY` | skicka larm med e-post |
| `HYPHA_OIDC_ISSUER`, `_CLIENT_ID`, `_CLIENT_SECRET` | inloggning med OpenID Connect, utöver lokala konton; bara inbjudna konton släpps in |
| `HYPHA_VAPID_PRIVATE_KEY`, `HYPHA_VAPID_SUBJECT` | pushaviseringar till telefoner och datorer: nyckel som genereras med `docker compose exec api python -m hypha vapid-key` (se [Mobilapp](/sv/docs/mobile-app/)); tom är kanalen avstängd |
| `HYPHA_PUSH_RELAY` | aviseringar från HYPHA-apparna för iPhone och Android: `https://hypha.s33d.fr` skickar dem via S33D:s relä, som tar emot en enhetsbiljett och en avisering krypterad från ände till ände som det inte kan läsa; tom (standard) är dessa aviseringar avstängda, inloggning och visning i apparna fungerar ändå |
| `HYPHA_LLM_URL`, `HYPHA_LLM_MODEL` | din modellserver av Ollama-typ, nåbar från containern `api`, och modellens namn på den, för förklaringar av avbrott och efteranalyser; tom är funktionen avstängd |
| `HYPHA_LLM_TIMEOUT_S` | längsta väntetid på ett svar från modellen, i sekunder (90 som standard); utan GPU behöver en liten modell flera minuter för att läsa ett avbrotts kontext: 600 (högst 900 bakom paketets nginx) |
| `HYPHA_INGEST_RATE_PER_MIN` | förfrågningar per minut och per inmatningsnyckel, per API-process; 0 (standard vid egen drift): ingen gräns. Över gränsen ett svar 429 och agenten skickar igen senare |
| `HYPHA_ALLOW_PRIVATE_TARGETS` | tillåta syntetiska tester och webhooks mot interna adresser |
| `HYPHA_LOG_LEVEL` | serverns loggnivå |
| `HYPHA_OTEL_ENDPOINT`, `HYPHA_OTEL_SAMPLE` | spårningar från själva servern, via en agents OTLP-relä |

## Konton

Vid egen drift är kontona lokala. Lägg till dem från **Inställningar › Medlemmar**, eller från kommandoraden:

```bash
docker compose exec api python -m hypha create-user --org <slug> --login maria --role member
```

## Uppdatera

```bash
# in .env: HYPHA_VERSION=<new version>
docker compose pull
docker compose up -d
```

Tjänsten `migrate` kör migreringarna innan API:et startar om. Paketet serverar de signerade agentbinärerna och deras signatur: dina agenter uppdateras från din server (se [Serverpark och uppdateringar](/sv/docs/fleet/)).

## Säkerhetskopiera

```bash
docker compose exec -T db pg_dump -U hypha -Fc hypha > hypha-$(date +%F).dump
```

## Licenser

Servern och gränssnittet distribueras under licensen **AGPL v3**, agenten under licensen **Apache 2.0**. Planen Libre har ingen begränsning och ingen fakturering. Support med garanterade svarstider ingår i planen Entreprise i den hostade tjänsten.
