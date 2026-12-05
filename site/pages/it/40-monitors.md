---
id: monitors
path: /it/docs/monitors/
title: Monitor e modelli
nav: Monitor
section: Avvisare e agire
order: 40
updated: 2026-12-04
description: I tipi di monitor di HYPHA (metrica, host, controllo, log, APM, sintetico, anomalia, previsione, outlier, composito, variazione, evento, processo, errori, SLO), le loro soglie, opzioni e il catalogo di modelli.
lead: Un monitor valuta i dati ogni minuto e cambia stato. Parti da un modello del catalogo, ce ne sono più di 90, oppure scrivi il tuo con un’anteprima in tempo reale.
---
{{video:5-moniteurs}}

## Stati

| Stato | Significato |
|---|---|
| OK | sotto le soglie |
| Avvertimento | soglia `warning` superata |
| Allarme | soglia `critical` superata |
| Nessun dato | nessun dato sulla finestra (`no_data_s`) |

Un monitor raggruppato (`by {host}`) ha uno stato per gruppo. Ogni cambio di stato viene registrato, notifica i canali del monitor e crea un evento.

## Tipi

| Tipo | Cosa valuta |
|---|---|
| `metric` | una query di metrica su una finestra (media, massimo, minimo, somma, ultimo valore) |
| `host` | un host il cui agente non ha inviato nulla per il ritardo impostato |
| `service_check` | il peggiore stato recente di un controllo (`systemd.unit`, `windows.service`, `launchd.job`, `tls.cert.expiry`…) |
| `log` | il numero di righe di una ricerca su una finestra, raggruppate per campo o attributo |
| `apm` | tasso di errore, latenza p95 o throughput di un servizio |
| `synthetic` | N errori consecutivi di un test sintetico |
| `anomaly` | la quota di punti fuori dai limiti abituali (media mobile, stessi slot degli ultimi 7 giorni, o decomposizione stagionale) |
| `forecast` | il tempo prima che una curva superi una soglia, tramite regressione robusta (per esempio, disco pieno entro 48 h) |
| `outlier` | il gruppo che si discosta dagli altri (deviazione assoluta mediana) |
| `composite` | un’espressione logica su altri monitor: `12 && (13 \|\| !14)` |
| `change` | la variazione di una query rispetto alla stessa finestra precedente |
| `event` | il numero di eventi di una ricerca (per esempio, trap SNMP) |
| `process` | il numero di processi con un dato nome su ogni host |
| `error_tracking` | issue nuove o regredite della pagina Errori |
| `slo` | l’error budget residuo o il burn rate di uno SLO |

Il modulo mostra un’anteprima in tempo reale: i gruppi, il loro stato, il grafico e, a seconda del tipo, i limiti dell’anomalia o la previsione.

## Soglie e opzioni

- `critical` e `warning`, con una soglia di ripristino facoltativa (`critical_recovery`, `warning_recovery`) per evitare il flapping attorno a un valore.
- **Priorità** da P1 (critica) a P5 (informazione).
- **Valutazioni consecutive** prima di avvisare e prima di tornare a OK.
- **Ritardo di valutazione** per i dati in ritardo.
- **Dipendenza dall’host** (attiva per impostazione predefinita): quando un host smette di rispondere, gli altri avvisi di quell’host vengono trattenuti e non notificano. Un monitor può anche dipendere da altri monitor.
- **Flapping**: oltre 5 cambi in 30 minuti, una sola notifica «instabile», poi silenzio finché la situazione non si calma.
- **Rinotifica** finché l’allarme dura, ed **escalation** verso altri canali dopo un ritardo senza presa in carico.
- **Silenziamento** fino a una data, o a tempo indeterminato.

## Il messaggio

Il messaggio di notifica accetta variabili e blocchi condizionali:

```text
{{#is_alert}}{{name}} on {{host}}: {{value}} (threshold {{threshold}}).{{/is_alert}}
{{#is_warning}}{{host}} is close to the threshold: {{value}}.{{/is_warning}}
{{#is_recovery}}{{host}}: back to normal after {{duration}}.{{/is_recovery}}
```

Variabili: `{{name}}`, `{{group}}`, `{{host}}`, `{{value}}`, `{{last_value}}`, `{{state}}`, `{{priority}}`, `{{threshold}}`, `{{duration}}`, `{{url}}`, `{{tags.<key>}}` e `{{eta}}` per una previsione. Blocchi: `is_alert`, `is_warning`, `is_recovery`, `is_nodata`. La menzione `@canal-<id>` aggiunge un canale per quel messaggio.

## Il catalogo di modelli

**Monitor › Nuovo monitor › Da un modello**: più di 180 modelli per famiglia, ciascuno con le sue variabili (tag mirati, soglie, servizio). Per ora i nomi e le descrizioni dei modelli, e i monitor che creano, sono scritti in francese; qualsiasi monitor può essere rinominato.

| Famiglia | Esempi |
|---|---|
| Sistema | CPU o memoria sature, attesa I/O del disco, disco quasi pieno, disco pieno entro 48 h, inode, swap, carico anomalo, host che non risponde, riavvio necessario |
| Servizi | unit systemd in errore, servizio Windows arrestato, demone launchd arrestato, programma Supervisor in errore |
| Sicurezza | certificato in scadenza, aggiornamenti di sicurezza in sospeso, attacco brute-force SSH, SSH irraggiungibile, demone Wazuh fermo, agenti Wazuh disconnessi, Suricata silenzioso, pacchetti scartati da Suricata, avvisi di gravità 1 di Suricata |
| Applicazioni | errori HTTP 5xx, latenza p95, nuovo errore applicativo |
| Database, Code di messaggi, Ricerca | PostgreSQL, MySQL, Redis, Memcached, MongoDB, RabbitMQ, OpenSearch, PgBouncer, ProxySQL, ClickHouse, CouchDB, Couchbase |
| Web | PHP-FPM (listen queue, limite di processi raggiunto), Varnish (backend malato, sessioni scartate), Squid, Lighttpd, Gunicorn |
| Storage | ZooKeeper, salute del cluster Ceph, pool Ceph quasi pieno, Btrfs degradato o senza spazio non allocato, mount NFS bloccato, server NFS fermo, ritrasmissioni NFS |
| Directory e identità, DNS | OpenLDAP, Keycloak, PowerDNS e il suo Recursor (versione vulnerabile, SERVFAIL) |
| Repository e registry, Log | Nexus (sola lettura, salute), Harbor (componente giù, disco), Fluentd (buffer pieno, output bloccato) |
| Rete | interfaccia giù, dispositivo irraggiungibile |
| Posta | coda Postfix |
| Sintetici | test sintetico in errore |
| Kubernetes, Cloud, Virtualizzazione | cluster, nodi, AWS, Azure, Google Cloud, OVHcloud, Scaleway, vSphere, Proxmox, Hyper-V, KVM |
| Raccolta generica | destinazione OpenMetrics irraggiungibile, limite di serie raggiunto, plugin in allarme, ricezione syslog in errore, dispositivo syslog silenzioso, righe syslog scartate, errori gravi ricevuti via syslog |
| IA e GPU | Ollama, vLLM, LiteLLM, TGI, llama.cpp: irraggiungibile, coda, latenza; GPU NVIDIA troppo calda, satura, memoria piena, difettosa |

Un nuovo workspace riceve sei monitor del catalogo, collegati a un canale email verso l’indirizzo dell’account: host che non risponde, disco quasi pieno, memoria satura, unit systemd in errore, servizio Windows arrestato, certificato in scadenza.
