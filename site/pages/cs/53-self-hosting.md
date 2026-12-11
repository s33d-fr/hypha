---
id: self-hosting
path: /cs/docs/self-hosting/
title: Vlastní hostování
nav: Vlastní hostování
section: Správa
order: 53
updated: 2026-11-21
description: "Nainstalujte HYPHA na vlastní server pomocí Docker Compose (tarif Libre): požadavky, instalace, účty, místní AI, aktualizace, záloha. Vaše data zůstávají u vás."
lead: Stejný software jako hypha.s33d.fr, na vašem stroji, zdarma a bez omezení. Vaše metriky, záznamy a trasy zůstávají ve vaší databázi PostgreSQL.
---
## Požadavky

- 64bitový linuxový server (amd64 nebo arm64) s Dockerem a Docker Compose.
- Paměť a disk podle počtu sledovaných hostitelů a uchovávání záznamů.
- Název DNS a jeho certifikát TLS (`fullchain.pem`, `privkey.pem`), nebo pro vyzkoušení certifikát podepsaný sám sebou (viz [Zkouška v místní síti](#trial-on-a-local-network)). Zveřejňuje se jen port HTTPS.

## Instalace

```bash
mkdir hypha && cd hypha
curl -fsSLO https://hypha.s33d.fr/auto-hebergement/docker-compose.yml
curl -fsSL https://hypha.s33d.fr/auto-hebergement/env.example -o .env
```

Vyplňte `.env`. Čtyři povinné hodnoty:

```bash
HYPHA_DB_PASSWORD=     # openssl rand -hex 24
HYPHA_PUBLIC_URL=      # https://hypha.your-domain.com
HYPHA_ADMIN_PASSWORD=  # password of the "admin" account
HYPHA_SECRET=          # openssl rand -hex 32
```

Nainstalujte certifikát a poté spusťte:

```bash
mkdir certs
cp /path/fullchain.pem /path/privkey.pem certs/
docker compose up -d
```

Při prvním spuštění HYPHA vytvoří databázi, organizaci (`HYPHA_ORG_NAME`), účet správce (`HYPHA_ADMIN_LOGIN`, ve výchozím stavu `admin`) a šest základních monitorů. Otevřete `HYPHA_PUBLIC_URL` a přihlaste se. Tato adresa je také očekávaným původem zápisů z rozhraní (ochrana proti padělání požadavků): HYPHA otevírejte přes ni.

Poté nainstalujte agenty z **Nastavení › Nainstalovat agenta**: příkaz stáhne agenta z vašeho serveru a propojí ho s ním (`HYPHA_URL`).

## Zkouška v místní síti

Bez názvu DNS nebo certifikační autority stačí certifikát podepsaný sám sebou pro adresu serveru (zde `192.0.2.20`, nahraďte ji svou):

```bash
mkdir -p certs
openssl req -x509 -newkey rsa:2048 -nodes -days 825 -subj "/CN=192.0.2.20" \
  -addext "subjectAltName=IP:192.0.2.20" \
  -keyout certs/privkey.pem -out certs/fullchain.pem
```

`HYPHA_PUBLIC_URL` je pak `https://192.0.2.20`. Váš prohlížeč tento certifikát při první návštěvě označí. Stránka **Nastavení › Nainstalovat agenta** jej pozná: její příkazy připnou veřejný klíč vašeho serveru (`HYPHA_TLS_PIN`), který instalátor a poté agent kontrolují při každém spojení. Ve Windows příkaz stahuje pomocí `curl.exe`, který je součástí od Windows Server 2019 a Windows 10 1803.

Chcete-li tento certifikát obnovit bez zásahu do agentů, ponechte stejný klíč: `-key certs/privkey.pem` místo `-newkey rsa:2048 -nodes -keyout certs/privkey.pem`, poté `docker compose restart nginx`.

## Co sada obsahuje

| Služba | Úloha |
|---|---|
| `db` | PostgreSQL 18; data ve svazku `hypha-db` |
| `migrate` | aktualizuje schéma a poté se zastaví |
| `api` | API HYPHA a příjem dat od agentů |
| `worker` | monitory, syntetické testy, oznámení, oddíly databáze |
| `nginx` | rozhraní, podepsané binární soubory agenta, jediný zveřejněný port (HTTPS) |

Veřejné obrazy: `registre-vm.s33d.fr/hypha/server` a `registre-vm.s33d.fr/hypha/web`, pro amd64 a arm64.

## Užitečná nastavení

| Proměnná | Účel |
|---|---|
| `HYPHA_SMTP_HOST`, `_PORT`, `_USER`, `_PASSWORD`, `_FROM`, `_SECURITY` | odesílání výstrah e-mailem |
| `HYPHA_OIDC_ISSUER`, `_CLIENT_ID`, `_CLIENT_SECRET` | přihlášení přes OpenID Connect vedle místních účtů; dovnitř se dostanou jen pozvané účty |
| `HYPHA_VAPID_PRIVATE_KEY`, `HYPHA_VAPID_SUBJECT` | push oznámení do telefonů a počítačů: klíč vygenerovaný příkazem `docker compose exec api python -m hypha vapid-key` (viz [Mobilní aplikace](/cs/docs/mobile-app/)); prázdné, kanál je vypnutý |
| `HYPHA_PUSH_RELAY` | oznámení aplikací HYPHA pro iPhone a Android: `https://hypha.s33d.fr` je posílá přes relé S33D, které dostává tiket zařízení a end-to-end šifrované oznámení, jež nemůže přečíst; prázdné (výchozí) tato oznámení vypíná, přihlášení a prohlížení v aplikacích fungují i tak |
| `HYPHA_LLM_URL`, `HYPHA_LLM_MODEL` | váš server s modelem typu Ollama, dosažitelný z kontejneru `api`, a název modelu na něm, pro vysvětlení výpadků a postmortemy; prázdné, funkce je vypnutá |
| `HYPHA_LLM_TIMEOUT_S` | nejdelší čekání na odpověď modelu v sekundách (ve výchozím stavu 90); bez GPU malý model čte kontext výpadku několik minut: 600 (nejvýše 900 za nginxem sady) |
| `HYPHA_INGEST_RATE_PER_MIN` | požadavků za minutu na klíč pro příjem dat a na proces API; 0 (výchozí při vlastním hostování): bez omezení. Nad limit odpověď 429 a agent odešle znovu později |
| `HYPHA_ALLOW_PRIVATE_TARGETS` | povolit syntetické testy a webhooky na interní adresy |
| `HYPHA_LOG_LEVEL` | úroveň záznamů serveru |
| `HYPHA_OTEL_ENDPOINT`, `HYPHA_OTEL_SAMPLE` | trasy samotného serveru přes přenos OTLP agenta |

## Účty

Při vlastním hostování jsou účty místní. Přidávejte je z **Nastavení › Členové** nebo z příkazového řádku:

```bash
docker compose exec api python -m hypha create-user --org <slug> --login maria --role member
```

## Aktualizace

```bash
# in .env: HYPHA_VERSION=<new version>
docker compose pull
docker compose up -d
```

Služba `migrate` spouští migrace dříve, než se API restartuje. Sada poskytuje podepsané binární soubory agenta a jejich podpis: vaši agenti se aktualizují z vašeho serveru (viz [Flotila a aktualizace](/cs/docs/fleet/)).

## Záloha

```bash
docker compose exec -T db pg_dump -U hypha -Fc hypha > hypha-$(date +%F).dump
```

## Licence

Server a rozhraní se šíří pod licencí **AGPL v3**, agent pod licencí **Apache 2.0**. Tarif Libre nemá žádný limit ani fakturaci. Podpora s garantovanými dobami odezvy je součástí tarifu Entreprise hostované služby.
