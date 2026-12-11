---
id: self-hosting
path: /ro/docs/self-hosting/
title: Găzduire proprie
nav: Găzduire proprie
section: Administrare
order: 53
updated: 2026-11-21
description: "Instalează HYPHA pe propriul server cu Docker Compose (formula Libre): cerințe, instalare, conturi, IA locală, actualizare, copie de rezervă. Datele tale rămân la tine."
lead: Același software ca hypha.s33d.fr, pe mașina ta, gratuit și fără limite. Metricile, jurnalele și urmele tale rămân în baza ta de date PostgreSQL.
---
## Cerințe

- Un server Linux pe 64 de biți (amd64 sau arm64) cu Docker și Docker Compose.
- Memorie și disc în funcție de numărul de gazde monitorizate și de retenția jurnalelor.
- Un nume DNS și certificatul lui TLS (`fullchain.pem`, `privkey.pem`) sau, pentru o încercare, un certificat autosemnat (vezi [Încercare pe o rețea locală](#trial-on-a-local-network)). Doar portul HTTPS este publicat.

## Instalare

```bash
mkdir hypha && cd hypha
curl -fsSLO https://hypha.s33d.fr/auto-hebergement/docker-compose.yml
curl -fsSL https://hypha.s33d.fr/auto-hebergement/env.example -o .env
```

Completează `.env`. Cele patru valori obligatorii:

```bash
HYPHA_DB_PASSWORD=     # openssl rand -hex 24
HYPHA_PUBLIC_URL=      # https://hypha.your-domain.com
HYPHA_ADMIN_PASSWORD=  # password of the "admin" account
HYPHA_SECRET=          # openssl rand -hex 32
```

Instalează certificatul, apoi pornește:

```bash
mkdir certs
cp /path/fullchain.pem /path/privkey.pem certs/
docker compose up -d
```

La prima pornire, HYPHA creează baza de date, organizația (`HYPHA_ORG_NAME`), contul de administrare (`HYPHA_ADMIN_LOGIN`, implicit `admin`) și șase monitoare de bază. Deschide `HYPHA_PUBLIC_URL` și autentifică-te. Această adresă este și originea așteptată a scrierilor din interfață (protecție împotriva falsificării cererilor): deschide HYPHA prin ea.

Apoi instalează agenții de la **Setări › Instalează agentul**: comanda descarcă agentul de pe serverul tău și îl leagă de el (`HYPHA_URL`).

## Încercare pe o rețea locală

Fără nume DNS sau autoritate de certificare, un certificat autosemnat pentru adresa serverului este suficient (aici `192.0.2.20`, înlocuiește-o cu a ta):

```bash
mkdir -p certs
openssl req -x509 -newkey rsa:2048 -nodes -days 825 -subj "/CN=192.0.2.20" \
  -addext "subjectAltName=IP:192.0.2.20" \
  -keyout certs/privkey.pem -out certs/fullchain.pem
```

`HYPHA_PUBLIC_URL` este atunci `https://192.0.2.20`. Browserul tău semnalează acest certificat la prima vizită. Pagina **Setări › Instalează agentul** îl recunoaște: comenzile ei fixează cheia publică a serverului tău (`HYPHA_TLS_PIN`), pe care instalatorul, apoi agentul o verifică la fiecare conexiune. Pe Windows, comanda descarcă cu `curl.exe`, inclus începând cu Windows Server 2019 și Windows 10 1803.

Ca să reînnoiești acest certificat fără să atingi agenții, păstrează aceeași cheie: `-key certs/privkey.pem` în loc de `-newkey rsa:2048 -nodes -keyout certs/privkey.pem`, apoi `docker compose restart nginx`.

## Ce conține kitul

| Serviciu | Rol |
|---|---|
| `db` | PostgreSQL 18; datele în volumul `hypha-db` |
| `migrate` | actualizează schema, apoi se oprește |
| `api` | API-ul HYPHA și ingestia agenților |
| `worker` | monitoare, teste sintetice, notificări, partiții ale bazei de date |
| `nginx` | interfață, binarele semnate ale agentului, singurul port publicat (HTTPS) |

Imagini publice: `registre-vm.s33d.fr/hypha/server` și `registre-vm.s33d.fr/hypha/web`, pentru amd64 și arm64.

## Setări utile

| Variabilă | Rol |
|---|---|
| `HYPHA_SMTP_HOST`, `_PORT`, `_USER`, `_PASSWORD`, `_FROM`, `_SECURITY` | trimiterea alertelor prin e-mail |
| `HYPHA_OIDC_ISSUER`, `_CLIENT_ID`, `_CLIENT_SECRET` | autentificare OpenID Connect, în plus față de conturile locale; intră doar conturile invitate |
| `HYPHA_VAPID_PRIVATE_KEY`, `HYPHA_VAPID_SUBJECT` | notificări push pe telefoane și calculatoare: cheia este generată de `docker compose exec api python -m hypha vapid-key` (vezi [Aplicația mobilă](/ro/docs/mobile-app/)); goală, canalul este dezactivat |
| `HYPHA_PUSH_RELAY` | notificările aplicațiilor HYPHA pentru iPhone și Android: `https://hypha.s33d.fr` le trece prin releul S33D, care primește un bilet al dispozitivului și o notificare criptată integral, pe care nu o poate citi; gol (implicit), aceste notificări sunt oprite, iar autentificarea și consultarea din aplicații funcționează oricum |
| `HYPHA_LLM_URL`, `HYPHA_LLM_MODEL` | serverul tău de modele de tip Ollama, accesibil din containerul `api`, și numele modelului de pe el, pentru explicarea defecțiunilor și pentru post-mortem; goale, funcția este dezactivată |
| `HYPHA_LLM_TIMEOUT_S` | așteptarea maximă a unui răspuns al modelului, în secunde (90 implicit); fără GPU, un model mic ia câteva minute ca să citească contextul unei defecțiuni: 600 (cel mult 900 în spatele nginx-ului kitului) |
| `HYPHA_INGEST_RATE_PER_MIN` | solicitări pe minut și pe cheie de ingestie, pe proces API; 0 (valoarea implicită în găzduire proprie): fără limită. Peste, răspuns 429, iar agentul retrimite mai târziu |
| `HYPHA_ALLOW_PRIVATE_TARGETS` | permite testele sintetice și webhook-urile către adrese interne |
| `HYPHA_LOG_LEVEL` | nivelul de jurnal al serverului |
| `HYPHA_OTEL_ENDPOINT`, `HYPHA_OTEL_SAMPLE` | urmele serverului însuși, prin releul OTLP al unui agent |

## Conturi

În găzduire proprie, conturile sunt locale. Adaugă-le de la **Setări › Membri** sau din linia de comandă:

```bash
docker compose exec api python -m hypha create-user --org <slug> --login maria --role member
```

## Actualizare

```bash
# in .env: HYPHA_VERSION=<new version>
docker compose pull
docker compose up -d
```

Serviciul `migrate` rulează migrările înainte ca API-ul să repornească. Kitul servește binarele semnate ale agentului și semnătura lor: agenții tăi se actualizează de pe serverul tău (vezi [Flotă și actualizări](/ro/docs/fleet/)).

## Copie de rezervă

```bash
docker compose exec -T db pg_dump -U hypha -Fc hypha > hypha-$(date +%F).dump
```

## Licențe

Serverul și interfața sunt distribuite sub licența **AGPL v3**, agentul sub licența **Apache 2.0**. Formula Libre nu are nicio limită și nicio facturare. Suportul cu timpi de răspuns garantați face parte din formula Entreprise a serviciului găzduit.
