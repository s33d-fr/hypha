---
id: explain
path: /it/docs/explain-and-repair/
title: Spiegazione di un guasto e riparazione con un clic
nav: Spiegare e riparare
section: Avvisare e agire
order: 46
updated: 2026-11-19
description: Come HYPHA spiega un guasto con le sue prove, nella tua lingua, con il modello di IA di S33D, poi propone un’azione con nome che approvi con un clic e che l’agente esegue.
lead: HYPHA ti dice cosa sta succedendo, la causa probabile e le sue prove, la soluzione. Quando la soluzione è un’azione nota, la propone: una persona approva, l’agente esegue.
---
{{video:4-alerte-expliquee}}

## Spiegare

Il pulsante **Spiega** si trova su un allarme (vista Problemi, panoramica, monitor), sulla pagina di un host, nei dettagli di una riga di log, su una traccia e su un errore applicativo.

HYPHA raccoglie allora, all’interno del workspace e per l’oggetto interessato:

- l’host: sistema, core, memoria, tag, ultimo contatto;
- il monitor: query, soglie, stato, valore e le sue dieci ultime variazioni;
- i controlli non OK dell’host;
- i suoi log degli ultimi 30 minuti, prima gli errori, i messaggi ripetuti raggruppati;
- i suoi eventi delle ultime 24 ore;
- le sue metriche degli ultimi 30 minuti, riassunte (CPU, memoria, carico, dischi, swap, rete);
- i suoi processi più esigenti;
- per una traccia, gli span di errore e il percorso critico.

Il modello risponde in quattro parti: **Cosa sta succedendo**, **Causa probabile** (con le sue prove: una riga di log, un valore misurato), **Soluzione** (comandi per il sistema dell’host), **Come prevenirlo**. Non deve inventare nulla; se le prove non bastano, lo dice e indica cosa verificare. Il pannello mostra anche il modello usato, la durata e il contesto letto.

### Dove gira il modello

- **Servizio ospitato**: sui server GPU di S33D, in Francia. I dati inviati al modello non vanno a nessuna terza parte.
- **Self-hosting**: sul tuo server di modelli in stile Ollama (`HYPHA_LLM_URL`). Senza un server di modelli, il pulsante non compare.

Limite: 60 spiegazioni all’ora per workspace; il numero mensile dipende dalla formula (vedi i [prezzi](/it/pricing/)).

## Riparare con un clic

HYPHA rilegge la parte **Soluzione**. Se trova un’azione che conosce (`systemctl restart|start|stop <unit>`, `Restart-Service <service>`, `service <name> restart`), la propone come pulsante, per esempio «Riavvia shop-worker.service su web-01», a due condizioni: l’agente dell’host accetta quell’azione e l’unit o il servizio esiste sull’host.

1. Un clic apre una conferma: azione, host, motivo.
2. Se sei amministratore, l’azione viene creata e approvata nello stesso passaggio. Altrimenti attende l’approvazione di un amministratore in **Impostazioni › Azioni**.
3. L’agente la riceve tramite il suo canale di controllo, verifica che sia consentita, la esegue, poi restituisce l’exit code e l’output.
4. Il monitoraggio è in tempo reale: in attesa, inviata, in esecuzione, riuscita o fallita. L’agente invia subito lo stato dell’unit.

Un’azione non approvata scade dopo un’ora; un’azione approvata che l’agente non ha ritirato scade dopo 10 minuti. Tutto va nel [registro di audit](/it/docs/accounts-and-roles/#registro-di-audit).

## Cosa accetta l’agente

Le azioni sono **disattivate per impostazione predefinita**. Su ogni host decidi tu:

```yaml
actions:
  enabled: true
  allow: [restart_service, start_service]        # allowed actions
  services: ["nginx*", "shop-*"]                 # targeted units or services
  deny_services: ["sshd*", "ssh*", "hypha-agent*", "systemd-*"]
  scripts:
    clear-cache: /etc/hypha/scripts/clear-cache.sh
  timeout: 120s
```

- Nessun comando libero: solo azioni con nome (`restart_service`, `start_service`, `stop_service`, `run_script`, `update_agent`).
- Un’azione fuori elenco, un servizio vietato o un’azione scaduta vengono rifiutati dall’agente, con il motivo.
- Il servizio dell’agente stesso non viene mai toccato.
- Uno script è indicato dal suo nome; il suo percorso deriva dalla configurazione dell’agente, mai dal server. Viene eseguito senza argomenti, il suo output è limitato a 64 KiB.
- In un container, le azioni sui servizi dell’host non sono disponibili.

Un’azione può anche essere proposta a mano, tramite il modulo di proposta (azione, unit o script, motivo) o l’[API](/it/docs/api/). Storico e azioni in sospeso sono in **Impostazioni › Azioni**.
