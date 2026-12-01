---
id: docs
path: /it/docs/
title: Documentazione di HYPHA
nav: Panoramica
section: Iniziare
order: 1
updated: 2026-11-20
description: Documentazione di HYPHA, la piattaforma di monitoraggio di S33D: installa l’agente, collega le integrazioni, segui metriche, log e tracce, avvisa e ripara.
lead: HYPHA monitora server, applicazioni, reti e cloud. Ti spiega nella tua lingua la causa di un guasto, poi propone la riparazione, che approvi con un clic.
---
## Da dove iniziare

<div class="cards">
<a class="card" href="/it/docs/getting-started/"><b>Iniziare</b><span>Crea un account, installa il primo agente, ricevi il primo avviso.</span></a>
<a class="card" href="/it/docs/videos/"><b>Video</b><span>Sette brevi demo registrate nell’interfaccia reale.</span></a>
<a class="card" href="/it/docs/agent-linux/"><b>Installare l’agente</b><span>Linux, Windows, Docker e Kubernetes.</span></a>
<a class="card" href="/it/docs/integrations/"><b>Integrazioni</b><span>Database, posta, web server, SNMP, cloud e hypervisor.</span></a>
<a class="card" href="/it/docs/monitors/"><b>Monitor</b><span>Soglie, anomalie, previsioni e oltre 90 modelli pronti all’uso.</span></a>
<a class="card" href="/it/docs/explain-and-repair/"><b>Spiegare e riparare</b><span>La causa di un guasto, le sue prove, poi l’azione approvata con un clic.</span></a>
<a class="card" href="/it/docs/api/"><b>API</b><span>Chiavi, acquisizione dei dati, OpenTelemetry, automazione.</span></a>
<a class="card" href="/it/docs/self-hosting/"><b>Self-hosting</b><span>Lo stesso software sul tuo server, i tuoi dati restano da te.</span></a>
</div>

## Cosa fa HYPHA

- **Infrastruttura**: host Linux e Windows, processi, rete, container, hardware e inventario software, certificati.
- **Log**: raccolta, ricerca full-text, faccette, pattern, filtri di esclusione, mascheramento dei dati sensibili.
- **Tracce**: OpenTelemetry, mappa dei servizi, tracciamento degli errori, real user monitoring (RUM).
- **Rete e cloud**: dispositivi SNMP, AWS, Azure, Google Cloud, OVHcloud, Scaleway, vSphere, Proxmox, Hyper-V, KVM.
- **Avvisi**: monitor, vista Problemi, dodici tipi di canale tra cui le notifiche push sul telefono, manutenzioni, escalation, incidenti, SLO, pagine di stato.
- **Spiegare e riparare**: l’IA di S33D descrive la causa probabile con le sue prove; un’azione con nome si approva con un clic e l’agente la esegue.

## Due modi di usarlo

| | Servizio ospitato | Self-hosted |
|---|---|---|
| Dove risiedono i dati | sull’infrastruttura di S33D, in Francia | sul tuo server |
| Formule | Découverte (gratuita), Pro, Entreprise | Libre (gratuita) |
| Per iniziare | un account S33D, poi l’agente | `docker compose up -d`, poi l’agente |

Formule e prezzi sono nella pagina [Prezzi](/it/pricing/). Il server è rilasciato con licenza AGPL v3, l’agente con licenza Apache 2.0.

## Il vocabolario di HYPHA

- **Workspace**: la tua organizzazione in HYPHA. Membri, chiavi, monitor e dati appartengono a un workspace.
- **Agente**: il programma `hypha-agent`, installato su ogni macchina. Invia metriche, log e controlli, e interroga i dispositivi e le API che gli indichi.
- **Host**: una macchina monitorata. Anche un dispositivo SNMP o una risorsa cloud compare come host.
- **Monitor**: una regola che valuta i dati e cambia stato (OK, avvertimento, allarme, nessun dato).
- **Gruppo**: una riga di un monitor, per esempio `host:web-02` per un monitor raggruppato per host.
