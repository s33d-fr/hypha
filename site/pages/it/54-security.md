---
id: security
path: /it/docs/security/
title: Sicurezza
nav: Sicurezza
section: Amministrare
order: 54
updated: 2026-12-02
description: Le misure di sicurezza di HYPHA: agente senza porte aperte, aggiornamenti firmati, connettori in sola lettura, riparazioni in allowlist, chiavi con hash, mascheramento, audit, hosting in Francia.
lead: Cosa fa HYPHA per limitare ciò che un agente, una chiave o un account possono fare, e dove vanno i tuoi dati.
---
## L’agente

- **Nessuna porta aperta** per impostazione predefinita sull’host: l’agente invia i suoi dati in HTTPS e interroga lui stesso il server per le istruzioni. StatsD e il relay OTLP sono in ascolto solo sul loopback; qualsiasi altro indirizzo genera un avvertimento.
- **Ricevitori di rete, disattivati per impostazione predefinita**: due ricevitori aprono una porta su tutti gli indirizzi dell’host quando li attivi. Le trap SNMP (`snmp.traps`) sono in ascolto sulla porta UDP 162. La ricezione syslog (`syslog`) è in ascolto sulla porta 514 in UDP e TCP. Per limitarli, imposta un indirizzo di ascolto preciso (`snmp.traps.listen`, `syslog.udp`, `syslog.tcp`), indica i mittenti syslog ammessi in `syslog.allowed_sources` e filtra queste porte nel firewall.
- **Router e difesa**: l'agente legge il router in sola lettura e non vi modifica nulla; dei dispositivi connessi esce dalla rete solo il numero, e ogni apertura del router viene inviata con la sua porta e l'indirizzo locale di destinazione. I log di accesso web sono letti sul posto e mai inviati. Gli accessi di Windows (4624, 4625), che l'agente legge d'ufficio per la difesa, restano sull'host, a meno che tu non elenchi il canale Security. Per riconoscere i dispositivi già visti, l'agente conserva sull'host un hash con sale dei loro indirizzi MAC; questo hash non è anonimo e non lascia mai l'host. La difesa rileva e non blocca nulla. Vedi [Router e difesa](/it/docs/boxes-and-defense/).
- **Certificato del server verificato**; disattivare la verifica (`tls_skip_verify`) genera un avvertimento.
- **Privilegi**: su Linux, l’agente gira come root per leggere tutti i log e `/proc`. L’unit systemd lo protegge: `/usr`, `/boot` e `/etc` in sola lettura per lui, `/home` in sola lettura, `/tmp` privato, nessuna escalation di privilegi, scritture solo sotto `/var/lib/hypha`, limiti di CPU e memoria. Su Windows, gira come servizio LocalSystem.
- **Configurazione**: `hypha.yaml` in modo 600. I segreti (SNMP, database, cloud) restano nella configurazione dell’agente e non vanno mai al server; `check-config` li mostra mascherati.

## Aggiornamenti firmati

Ogni binario pubblicato è elencato in `SHA256SUMS`, firmato con **ed25519**. L’agente verifica la firma con la chiave pubblica integrata, poi la somma del binario, poi lo esegue per verificarne la versione e la configurazione, prima di installarlo. Una firma assente o errata blocca l’aggiornamento. Vedi [Flotta e aggiornamenti](/it/docs/fleet/).

L’installazione tramite script verifica la somma SHA-256 del binario scaricato.

## Connettori in sola lettura

Ogni connettore richiede il più piccolo permesso di lettura che il provider offre:

| Connettore | Permesso richiesto |
|---|---|
| AWS | `ec2:DescribeInstances`, `ec2:DescribeInstanceStatus`, `ec2:DescribeVolumes`, `cloudwatch:DescribeAlarms`, `sts:GetCallerIdentity` |
| Azure | ruolo Reader sulla sottoscrizione |
| Google Cloud | `roles/compute.viewer` |
| OVHcloud | chiave «consumer» limitata a `GET` |
| Scaleway | `InstancesReadOnly`, `ElasticMetalReadOnly` |
| vSphere | ruolo ReadOnly |
| Proxmox VE | token con il ruolo PVEAuditor |
| Kubernetes | `get`, `list`, `watch` su nodi, pod, eventi, workload; nessun secret, log né `exec` |
| Database | `pg_monitor`, `PROCESS` e `REPLICATION CLIENT`, `clusterMonitor`, tag `monitoring` di RabbitMQ; sessioni in sola lettura |
| SNMP | account v3 in sola lettura, `authPriv` consigliato |

## Riparazioni in allowlist

Le azioni remote sono disattivate per impostazione predefinita. Quando sono attive, lasciano passare solo azioni con nome, sui servizi consentiti dalla configurazione dell’host, con una lista di esclusione (SSH, l’agente stesso, systemd). Nessun comando libero; uno script è indicato dal suo nome, il suo percorso deriva dall’host. Un’azione deve essere approvata da un amministratore e scade se nessuno la ritira. Vedi [Spiegare e riparare](/it/docs/explain-and-repair/).

## Account, chiavi e registri

- Quattro ruoli (sola lettura, membro, amministratore, proprietario).
- Chiavi di 40 caratteri casuali; HYPHA ne conserva solo l’impronta SHA-256 e le mostra una sola volta. Una chiave di acquisizione non apre l’API dell’interfaccia.
- I segreti dei canali di notifica non vengono mai più mostrati.
- Il [registro di audit](/it/docs/accounts-and-roles/#registro-di-audit) conserva ogni scrittura, il suo autore e il suo indirizzo IP per 13 mesi.

## Dati

- Servizio ospitato: sull’infrastruttura di S33D, in Francia. Cifratura in transito (HTTPS).
- Spiegazioni e postmortem sono scritti dal modello di S33D, sui suoi server: nulla va a un fornitore di IA.
- Il [mascheramento](/it/docs/logs/#mascheramento-dei-dati-sensibili) rimuove i segreti dai log prima della scrittura, per impostazione predefinita con la regola `secrets`.
- I test sintetici e i webhook eseguiti da S33D puntano solo a indirizzi pubblici: la rete interna di S33D è loro preclusa.
- Le pagine di stato pubbliche e le dashboard condivise espongono solo ciò che hai scelto.
- Self-hosting: nulla lascia il tuo server.

Il trattamento dei dati personali è descritto nell’[informativa sulla privacy](/it/privacy/).

## Segnalare una vulnerabilità

Scrivi a [contact@s33d.fr](mailto:contact@s33d.fr) indicando i passaggi per riprodurla. Ti chiediamo di concederci il tempo di correggerla prima di qualsiasi divulgazione.
