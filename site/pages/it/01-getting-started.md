---
id: getting-started
path: /it/docs/getting-started/
title: Iniziare con HYPHA
nav: Iniziare
section: Iniziare
order: 2
updated: 2026-11-19
description: Crea un account HYPHA, installa il primo agente e ricevi il primo avviso in dieci minuti.
lead: Un account, un agente, e i primi dati arrivano entro un minuto. Calcola dieci minuti.
---
## 1. Crea un account

1. Apri [hypha.s33d.fr](https://hypha.s33d.fr) e scegli **Accedi**.
2. Accedi con il tuo account S33D, oppure creane uno: indirizzo email, oppure un account Google, Microsoft, Apple, Facebook o GitHub.
3. Al primo accesso, HYPHA crea il tuo **workspace** con la formula Découverte, gratuita e senza carta di credito.

Un nuovo workspace include:

- un canale di notifica via email verso l’indirizzo del tuo account;
- sei monitor collegati a quel canale: host che non risponde, disco quasi pieno, memoria satura, unit systemd in errore, servizio Windows arrestato, certificato in scadenza (per ora i nomi sono in francese; rinominali come preferisci).

Vieni avvisato di un guasto comune senza configurare nulla.

> I tuoi dati devono restare nei tuoi locali? Installa lo stesso software sul tuo server: vedi [Self-hosting](/it/docs/self-hosting/).

## 2. Installa l’agente

Apri **Impostazioni › Installa l’agente**. La pagina fornisce il comando per il tuo sistema e può creare per te la chiave di acquisizione (pulsante **Crea una chiave e inseriscila**).

Su Linux:

```bash
curl -fsSL https://hypha.s33d.fr/install/install.sh | sudo HYPHA_API_KEY=hph_your_key bash
```

Su Windows, in PowerShell eseguito come amministratore:

```powershell
$env:HYPHA_API_KEY='hph_your_key'; iwr -useb https://hypha.s33d.fr/install/install.ps1 | iex
```

Dettagli per sistema: [Linux](/it/docs/agent-linux/), [Windows](/it/docs/agent-windows/), [macOS](/it/docs/agent-macos/), [Docker](/it/docs/agent-docker/), [Kubernetes](/it/docs/kubernetes/).

## 3. Guarda i tuoi dati

Entro un minuto l’host compare in **Infrastruttura**. La panoramica mostra le sue metriche; la pagina dell’host mostra processi, log, controlli e inventario.

Finché nessun agente è connesso, la panoramica mostra tre passaggi per guidarti.

## 4. Ricevi un avviso

I sei monitor predefiniti sorvegliano già l’host. Per andare oltre:

- **Monitor › Nuovo monitor › Da un modello** propone più di 90 modelli: CPU, memoria, disco pieno entro 48 h, certificati, database, cloud, Kubernetes;
- **Impostazioni › Canali di notifica** aggiunge Slack, Teams, Telegram, Discord, PagerDuty, un webhook e altri canali;
- il pulsante **Invia un test** di ogni canale verifica che il messaggio arrivi a destinazione.

## 5. Invita il tuo team

**Impostazioni › Membri** invita una persona tramite indirizzo email, con un ruolo: sola lettura, membro, amministratore o proprietario. L’invito diventa attivo al primo accesso. Vedi [Account e ruoli](/it/docs/accounts-and-roles/).

## Passi successivi

- Collega il software dell’host: [Integrazioni](/it/docs/integrations/) e [Database](/it/docs/databases/).
- Monitora i dispositivi di rete: [SNMP](/it/docs/snmp/).
- Leggi un account AWS, Azure, Google Cloud, OVHcloud o Scaleway: [Cloud](/it/docs/cloud/).
- Capisci un guasto e riparalo: [Spiegare e riparare](/it/docs/explain-and-repair/).
