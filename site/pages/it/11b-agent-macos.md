---
id: agent-macos
path: /it/docs/agent-macos/
title: Installare l’agente su macOS
nav: macOS
section: Installare l’agente
order: 11
updated: 2026-12-04
description: Installa hypha-agent su macOS con un solo comando, come daemon launchd; cosa raccoglie e come verificarlo, aggiornarlo e disinstallarlo.
lead: Lo stesso agente, come daemon launchd, per i Mac con chip Apple e i Mac Intel.
---
## Requisiti

- Un Mac con chip Apple (arm64) o Intel (amd64). Con Rosetta, lo script sceglie comunque il binario arm64.
- Un account amministratore (`sudo`).
- HTTPS in uscita verso `hypha.s33d.fr`. L’agente non apre alcuna porta di rete.
- Una chiave di acquisizione: **Impostazioni › Chiavi API**, oppure il pulsante **Crea una chiave e inseriscila** nella pagina **Installa l’agente**.

## Installare con un solo comando

```bash
curl -fsSL https://hypha.s33d.fr/install/install.sh | sudo HYPHA_API_KEY=hph_your_key bash
```

Lo script scarica il binario, ne verifica la somma SHA-256, scrive `/etc/hypha/hypha.yaml` (modo 600), installa il daemon `fr.s33d.hypha-agent` in `/Library/LaunchDaemons`, poi lo avvia. `HYPHA_URL`, `HYPHA_TAGS`, `HYPHA_HOSTNAME`, `HYPHA_LANG`, `HYPHA_FORCE_CONF` e `HYPHA_TLS_PIN` funzionano come su [Linux](/it/docs/agent-linux/).

| Percorso | Contenuto |
|---|---|
| `/usr/local/bin/hypha-agent` | il binario |
| `/etc/hypha/hypha.yaml`, `/etc/hypha/conf.d/*.yaml` | la configurazione |
| `/var/lib/hypha` | stato e buffer di invio |
| `/var/log/hypha-agent.log` | il log dell’agente, che lo ruota da sé a 10 MB |

Scaricato con `curl`, il binario non ha l’attributo di quarantena: Gatekeeper non lo blocca.

## Verificare

```bash
sudo hypha-agent status                           # collector state and last send
sudo hypha-agent check-config                     # merged configuration, secrets masked
sudo launchctl print system/fr.s33d.hypha-agent   # "state = running"
tail -n 50 /var/log/hypha-agent.log
```

## Cosa raccoglie l’agente su macOS

- Metriche di sistema ogni 15 secondi: CPU, memoria, swap, volumi, I/O, rete, carico, processi, descrittori aperti. L’occupazione del disco si legge su `/System/Volumes/Data`: i volumi che macOS monta per sé (sistema sigillato, VM, Preboot…) sono esclusi.
- Un’istantanea dei processi e delle connessioni di rete ogni minuto.
- Inventario all’avvio, poi ogni 6 ore: modello, numero di serie, firmware, chip, memoria, dischi NVMe e SATA (`system_profiler`), versione di macOS, formule e cask di Homebrew, applicazioni in `/Applications`.
- Aggiornamenti in sospeso: l’elenco che macOS conserva dopo il proprio controllo. L’agente non interroga mai Apple.
- Daemon launchd: un daemon di terze parti in `/Library/LaunchDaemons` che deve restare in esecuzione (`KeepAlive`) e che risulta fermo per due letture di fila porta il controllo `launchd.job` in critico. `checks.launchd_jobs` aggiunge daemon il cui stato viene riportato a ogni lettura. I daemon di Apple non sono sorvegliati.
- Porte in ascolto sulla rete (controllo `defense.listeners`) e il software rilevato, come su Linux.

Cosa l’agente non vede su macOS: il log unificato (nessuna raccolta dei log di sistema, nessun conteggio degli errori di autenticazione), l’attesa del disco (`iowait`) e se serve un riavvio dopo un aggiornamento, informazione che macOS non pubblica. Le azioni remote (riavviare un servizio) non esistono per launchd.

## Aggiornare

- Script: riesegui il comando di installazione; solo una nuova versione riavvia il daemon.
- Automatico: con `auto_update: true`, l’agente segue la versione di destinazione impostata in **Impostazioni › Agenti**, verifica la firma del binario, lo sostituisce e termina; launchd avvia quello nuovo. Vedi [Flotta e aggiornamenti](/it/docs/fleet/).

## Disinstallare

```bash
curl -fsSL https://hypha.s33d.fr/install/install.sh | sudo bash -s -- --uninstall
```

Il daemon e il binario vengono rimossi; configurazione, stato e log restano. Per cancellare tutto: `sudo rm -rf /etc/hypha /var/lib/hypha /var/log/hypha-agent.log*`.
