---
id: self-hosting
path: /sl/docs/self-hosting/
title: Lastno gostovanje
nav: Lastno gostovanje
section: Upravljanje
order: 53
updated: 2026-11-21
description: "Namestite HYPHA na lasten strežnik z Docker Compose (paket Libre): zahteve, namestitev, računi, lokalna umetna inteligenca, posodobitev, varnostna kopija. Vaši podatki ostanejo pri vas."
lead: Ista programska oprema kot hypha.s33d.fr, na vašem računalniku, brezplačno in brez omejitev. Vaše metrike, dnevniki in sledi ostanejo v vaši bazi PostgreSQL.
---
## Zahteve

- 64-bitni strežnik Linux (amd64 ali arm64) z Dockerjem in Docker Compose.
- Pomnilnik in disk glede na število nadzorovanih gostiteljev in hrambo dnevnikov.
- Ime DNS in njegovo potrdilo TLS (`fullchain.pem`, `privkey.pem`) ali, za preizkus, samopodpisano potrdilo (glejte [Preizkus v lokalnem omrežju](#trial-on-a-local-network)). Objavljena so samo vrata HTTPS.

## Namestitev

```bash
mkdir hypha && cd hypha
curl -fsSLO https://hypha.s33d.fr/auto-hebergement/docker-compose.yml
curl -fsSL https://hypha.s33d.fr/auto-hebergement/env.example -o .env
```

Izpolnite `.env`. Štiri obvezne vrednosti:

```bash
HYPHA_DB_PASSWORD=     # openssl rand -hex 24
HYPHA_PUBLIC_URL=      # https://hypha.your-domain.com
HYPHA_ADMIN_PASSWORD=  # password of the "admin" account
HYPHA_SECRET=          # openssl rand -hex 32
```

Namestite potrdilo, nato zaženite:

```bash
mkdir certs
cp /path/fullchain.pem /path/privkey.pem certs/
docker compose up -d
```

Ob prvem zagonu HYPHA ustvari bazo, organizacijo (`HYPHA_ORG_NAME`), skrbniški račun (`HYPHA_ADMIN_LOGIN`, privzeto `admin`) in šest osnovnih monitorjev. Odprite `HYPHA_PUBLIC_URL` in se prijavite. Ta naslov je tudi pričakovani izvor zapisov vmesnika (zaščita pred ponarejanjem zahtev): HYPHA odpirajte prek njega.

Nato namestite agente iz **Nastavitve › Namestite agenta**: ukaz prenese agenta z vašega strežnika in ga poveže z njim (`HYPHA_URL`).

## Preizkus v lokalnem omrežju

Brez imena DNS ali overitelja potrdil zadošča samopodpisano potrdilo za naslov strežnika (tu `192.0.2.20`, zamenjajte ga s svojim):

```bash
mkdir -p certs
openssl req -x509 -newkey rsa:2048 -nodes -days 825 -subj "/CN=192.0.2.20" \
  -addext "subjectAltName=IP:192.0.2.20" \
  -keyout certs/privkey.pem -out certs/fullchain.pem
```

`HYPHA_PUBLIC_URL` je potem `https://192.0.2.20`. Brskalnik to potrdilo ob prvem obisku označi kot sumljivo. Stran **Nastavitve › Namestite agenta** ga prepozna: njeni ukazi pripnejo javni ključ vašega strežnika (`HYPHA_TLS_PIN`), ki ga namestitveni program in nato agent preverita ob vsaki povezavi. V Windowsu ukaz prenaša s `curl.exe`, ki je vključen od Windows Server 2019 in Windows 10 1803.

Za obnovitev tega potrdila, ne da bi se dotaknili agentov, obdržite isti ključ: `-key certs/privkey.pem` namesto `-newkey rsa:2048 -nodes -keyout certs/privkey.pem`, nato `docker compose restart nginx`.

## Kaj vsebuje komplet

| Storitev | Vloga |
|---|---|
| `db` | PostgreSQL 18; podatki v nosilcu `hypha-db` |
| `migrate` | posodobi shemo, nato se ustavi |
| `api` | API HYPHA in zajem agentov |
| `worker` | monitorji, sintetični testi, obvestila, particije baze |
| `nginx` | vmesnik, podpisane izvršljive datoteke agenta, edina objavljena vrata (HTTPS) |

Javne slike: `registre-vm.s33d.fr/hypha/server` in `registre-vm.s33d.fr/hypha/web`, za amd64 in arm64.

## Uporabne nastavitve

| Spremenljivka | Namen |
|---|---|
| `HYPHA_SMTP_HOST`, `_PORT`, `_USER`, `_PASSWORD`, `_FROM`, `_SECURITY` | pošiljanje alarmov po e-pošti |
| `HYPHA_OIDC_ISSUER`, `_CLIENT_ID`, `_CLIENT_SECRET` | prijava OpenID Connect poleg lokalnih računov; vstopijo samo povabljeni računi |
| `HYPHA_VAPID_PRIVATE_KEY`, `HYPHA_VAPID_SUBJECT` | potisna obvestila na telefone in računalnike: ključ ustvari `docker compose exec api python -m hypha vapid-key` (glejte [Mobilna aplikacija](/sl/docs/mobile-app/)); če je prazno, je kanal izklopljen |
| `HYPHA_PUSH_RELAY` | obvestila aplikacij HYPHA za iPhone in Android: `https://hypha.s33d.fr` jih pošlje prek releja S33D, ki prejme vstopnico naprave in od konca do konca šifrirano obvestilo, ki ga ne more prebrati; prazno (privzeto) ta obvestila izklopi, prijava in pregledovanje v aplikacijah pa delujeta tudi brez njih |
| `HYPHA_LLM_URL`, `HYPHA_LLM_MODEL` | vaš strežnik modelov v slogu Ollama, dosegljiv iz vsebnika `api`, in ime modela na njem, za razlage izpadov in analize po incidentu; če je prazno, je funkcija izklopljena |
| `HYPHA_LLM_TIMEOUT_S` | največje čakanje na odgovor modela v sekundah (privzeto 90); brez GPU majhen model potrebuje več minut za branje konteksta izpada: 600 (največ 900 za komplet nginx) |
| `HYPHA_INGEST_RATE_PER_MIN` | zahtev na minuto in na ključ za zajem, na proces API; 0 (privzeto pri lastnem gostovanju): brez omejitve. Nad njo odgovor 429 in agent kasneje pošlje znova |
| `HYPHA_ALLOW_PRIVATE_TARGETS` | dovoli sintetične teste in spletne klice proti notranjim naslovom |
| `HYPHA_LOG_LEVEL` | raven dnevnika strežnika |
| `HYPHA_OTEL_ENDPOINT`, `HYPHA_OTEL_SAMPLE` | sledi samega strežnika prek releja OTLP agenta |

## Računi

Pri lastnem gostovanju so računi lokalni. Dodajte jih iz **Nastavitve › Člani** ali iz ukazne vrstice:

```bash
docker compose exec api python -m hypha create-user --org <slug> --login maria --role member
```

## Posodobitev

```bash
# in .env: HYPHA_VERSION=<new version>
docker compose pull
docker compose up -d
```

Storitev `migrate` izvede migracije, preden se API znova zažene. Komplet streže podpisane izvršljive datoteke agenta in njihov podpis: vaši agenti se posodabljajo z vašega strežnika (glejte [Flota in posodobitve](/sl/docs/fleet/)).

## Varnostna kopija

```bash
docker compose exec -T db pg_dump -U hypha -Fc hypha > hypha-$(date +%F).dump
```

## Licence

Strežnik in vmesnik se distribuirata pod licenco **AGPL v3**, agent pod licenco **Apache 2.0**. Paket Libre nima omejitev in obračuna. Podpora z zajamčenimi odzivnimi časi je del paketa Entreprise gostovane storitve.
