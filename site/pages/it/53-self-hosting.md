---
id: self-hosting
path: /it/docs/self-hosting/
title: Self-hosting
nav: Self-hosting
section: Amministrare
order: 53
updated: 2026-11-21
description: Installa HYPHA sul tuo server con Docker Compose (formula Libre): requisiti, installazione, account, IA locale, aggiornamento, backup. I tuoi dati restano da te.
lead: Lo stesso software di hypha.s33d.fr, sulla tua macchina, gratuito e senza limiti. Le tue metriche, i tuoi log e le tue tracce restano nel tuo database PostgreSQL.
---
## Requisiti

- Un server Linux a 64 bit (amd64 o arm64) con Docker e Docker Compose.
- Memoria e disco in base al numero di host monitorati e alla retention dei log.
- Un nome DNS e il suo certificato TLS (`fullchain.pem`, `privkey.pem`) oppure, per una prova, un certificato autofirmato (vedi [Prova su una rete locale](#prova-su-una-rete-locale)). Viene pubblicata solo la porta HTTPS.

## Installare

```bash
mkdir hypha && cd hypha
curl -fsSLO https://hypha.s33d.fr/auto-hebergement/docker-compose.yml
curl -fsSL https://hypha.s33d.fr/auto-hebergement/env.example -o .env
```

Compila `.env`. I quattro valori obbligatori:

```bash
HYPHA_DB_PASSWORD=     # openssl rand -hex 24
HYPHA_PUBLIC_URL=      # https://hypha.your-domain.com
HYPHA_ADMIN_PASSWORD=  # password of the "admin" account
HYPHA_SECRET=          # openssl rand -hex 32
```

Installa il certificato, poi avvia:

```bash
mkdir certs
cp /path/fullchain.pem /path/privkey.pem certs/
docker compose up -d
```

Al primo avvio, HYPHA crea il database, l’organizzazione (`HYPHA_ORG_NAME`), l’account di amministrazione (`HYPHA_ADMIN_LOGIN`, `admin` per impostazione predefinita) e sei monitor di base. Apri `HYPHA_PUBLIC_URL` e accedi.

Poi installa gli agenti da **Impostazioni › Installa l’agente**: il comando scarica l’agente dal tuo server e lo collega a esso (`HYPHA_URL`).

## Prova su una rete locale

Senza un nome DNS né un’autorità di certificazione, basta un certificato autofirmato per l’indirizzo del server (qui `192.0.2.20`, sostituiscilo con il tuo):

```bash
mkdir -p certs
openssl req -x509 -newkey rsa:2048 -nodes -days 825 -subj "/CN=192.0.2.20" \
  -addext "subjectAltName=IP:192.0.2.20" \
  -keyout certs/privkey.pem -out certs/fullchain.pem
```

`HYPHA_PUBLIC_URL` diventa allora `https://192.0.2.20`. Il tuo browser segnala questo certificato alla prima visita. La pagina **Impostazioni › Installa l’agente** lo riconosce: i suoi comandi fissano la chiave pubblica del tuo server (`HYPHA_TLS_PIN`), che l’installer e poi l’agente verificano a ogni connessione. Su Windows il comando scarica con `curl.exe`, incluso da Windows Server 2019 e Windows 10 1803.

Per rinnovare questo certificato senza toccare gli agenti, mantieni la stessa chiave: `-key certs/privkey.pem` al posto di `-newkey rsa:2048 -nodes -keyout certs/privkey.pem`, poi `docker compose restart nginx`.

## Cosa contiene il kit

| Servizio | Ruolo |
|---|---|
| `db` | PostgreSQL 18; dati nel volume `hypha-db` |
| `migrate` | aggiorna lo schema, poi si ferma |
| `api` | API di HYPHA e acquisizione degli agenti |
| `worker` | monitor, test sintetici, notifiche, partizioni del database |
| `nginx` | interfaccia, binari firmati degli agenti, unica porta pubblicata (HTTPS) |

Immagini pubbliche: `registre-vm.s33d.fr/hypha/server` e `registre-vm.s33d.fr/hypha/web`, per amd64 e arm64.

## Impostazioni utili

| Variabile | Scopo |
|---|---|
| `HYPHA_SMTP_HOST`, `_PORT`, `_USER`, `_PASSWORD`, `_FROM`, `_SECURITY` | invio degli avvisi via email |
| `HYPHA_OIDC_ISSUER`, `_CLIENT_ID`, `_CLIENT_SECRET` | accesso OpenID Connect, in aggiunta agli account locali; entrano solo gli account invitati |
| `HYPHA_VAPID_PRIVATE_KEY`, `HYPHA_VAPID_SUBJECT` | notifiche push su telefoni e computer: chiave generata da `docker compose exec api python -m hypha vapid-key` (vedi [App mobile](/it/docs/mobile-app/)); vuota, il canale è disattivato |
| `HYPHA_PUSH_RELAY` | notifiche delle app HYPHA per iPhone e Android: `https://hypha.s33d.fr` le fa passare dal relay di S33D, che riceve un ticket del dispositivo e una notifica cifrata end-to-end che non può leggere; vuoto (predefinito), queste notifiche sono disattivate, mentre accesso e consultazione dalle app funzionano comunque |
| `HYPHA_LLM_URL`, `HYPHA_LLM_MODEL` | il tuo server di modelli in stile Ollama, raggiungibile dal container `api`, e il nome del modello su di esso, per le spiegazioni dei guasti e i postmortem; vuoto, la funzione è disattivata |
| `HYPHA_LLM_TIMEOUT_S` | attesa massima per la risposta di un modello, in secondi (90 per impostazione predefinita); senza GPU, un modello piccolo impiega diversi minuti a leggere il contesto di un guasto: 600 (900 al massimo dietro l’nginx del kit) |
| `HYPHA_ALLOW_PRIVATE_TARGETS` | consente test sintetici e webhook verso indirizzi interni |
| `HYPHA_LOG_LEVEL` | livello di log del server |
| `HYPHA_OTEL_ENDPOINT`, `HYPHA_OTEL_SAMPLE` | tracce del server stesso, tramite il relay OTLP di un agente |

## Account

In self-hosting gli account sono locali. Aggiungili da **Impostazioni › Membri**, oppure dalla riga di comando:

```bash
docker compose exec api python -m hypha create-user --org <slug> --login maria --role member
```

## Aggiornare

```bash
# in .env: HYPHA_VERSION=<new version>
docker compose pull
docker compose up -d
```

Il servizio `migrate` esegue le migrazioni prima che l’API si riavvii. Il kit serve i binari firmati degli agenti e la loro firma: i tuoi agenti si aggiornano dal tuo server (vedi [Flotta e aggiornamenti](/it/docs/fleet/)).

## Eseguire il backup

```bash
docker compose exec -T db pg_dump -U hypha -Fc hypha > hypha-$(date +%F).dump
```

## Licenze

Il server e l’interfaccia sono distribuiti con licenza **AGPL v3**, l’agente con licenza **Apache 2.0**. La formula Libre non ha limiti né fatturazione. Il supporto con tempi di risposta garantiti fa parte della formula Entreprise del servizio ospitato.
