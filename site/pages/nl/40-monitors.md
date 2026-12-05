---
id: monitors
path: /nl/docs/monitors/
title: Monitoren en sjablonen
nav: Monitoren
section: Alarmeren en handelen
order: 40
updated: 2026-12-04
description: "Monitortypen van HYPHA (metriek, host, controle, logboeken, APM, synthetisch, anomalie, voorspelling, uitschieter, samengesteld, verandering, gebeurtenis, proces, fouten, SLO), hun drempels, opties en de sjablooncatalogus."
lead: "Een monitor evalueert elke minuut gegevens en verandert van status. Begin bij een sjabloon uit de catalogus, er zijn er meer dan 90, of schrijf je eigen monitor met een live voorvertoning."
---
{{video:5-moniteurs}}

## Statussen

| Status | Betekenis |
|---|---|
| OK | onder de drempels |
| Waarschuwing | drempel `warning` overschreden |
| Alarm | drempel `critical` overschreden |
| Geen gegevens | geen gegevens over het venster (`no_data_s`) |

Een gegroepeerde monitor (`by {host}`) heeft één status per groep. Elke statuswijziging wordt vastgelegd, meldt zich bij de kanalen van de monitor en maakt een gebeurtenis aan.

## Typen

| Type | Wat het evalueert |
|---|---|
| `metric` | een metriekquery over een venster (gemiddelde, max, min, som, laatste waarde) |
| `host` | een host waarvan de agent gedurende de ingestelde vertraging niets heeft verstuurd |
| `service_check` | de slechtste recente status van een controle (`systemd.unit`, `windows.service`, `launchd.job`, `tls.cert.expiry`…) |
| `log` | het aantal regels van een zoekopdracht over een venster, gegroepeerd per veld of attribuut |
| `apm` | foutpercentage, latentie p95 of doorvoer van een service |
| `synthetic` | N opeenvolgende mislukkingen van een synthetische test |
| `anomaly` | het aandeel punten buiten de gebruikelijke grenzen (voortschrijdend gemiddelde, dezelfde tijdvakken van de laatste 7 dagen, of seizoensdecompositie) |
| `forecast` | de tijd voordat een curve een drempel overschrijdt, via robuuste regressie (bijvoorbeeld schijf vol binnen 48 u) |
| `outlier` | de groep die van de andere afwijkt (mediane absolute afwijking) |
| `composite` | een logische expressie over andere monitoren: `12 && (13 \|\| !14)` |
| `change` | de verandering van een query ten opzichte van hetzelfde venster eerder |
| `event` | het aantal gebeurtenissen van een zoekopdracht (bijvoorbeeld SNMP-traps) |
| `process` | het aantal processen met een bepaalde naam op elke host |
| `error_tracking` | nieuwe of teruggekeerde issues van de pagina Fouten |
| `slo` | het resterende foutbudget of de verbruikssnelheid van een SLO |

Het formulier toont een live voorvertoning: de groepen, hun status, de grafiek en, afhankelijk van het type, de grenzen van de anomalie of de voorspelling.

## Drempels en opties

- `critical` en `warning`, met een optionele herstelwaarde-drempel (`critical_recovery`, `warning_recovery`) om flapperen rond een waarde te voorkomen.
- **Prioriteit** van P1 (kritiek) tot P5 (informatie).
- **Opeenvolgende evaluaties** voordat er alarm wordt geslagen, en voordat er wordt teruggekeerd naar OK.
- **Evaluatievertraging** voor gegevens die te laat komen.
- **Hostafhankelijkheid** (standaard aan): wanneer een host niet meer antwoordt, worden de andere alarmen van die host vastgehouden en melden ze niets. Een monitor kan ook van andere monitoren afhangen.
- **Flapperen**: bij meer dan 5 wijzigingen in 30 minuten komt er één enkele melding “onstabiel” en daarna stilte tot het rustig wordt.
- **Hermelding** zolang het alarm duurt, en **escalaties** naar andere kanalen na een vertraging zonder bevestiging.
- **Dempen** tot een datum, of voor onbepaalde tijd.

## Het bericht

Het meldingsbericht accepteert variabelen en voorwaardelijke blokken:

```text
{{#is_alert}}{{name}} on {{host}}: {{value}} (threshold {{threshold}}).{{/is_alert}}
{{#is_warning}}{{host}} is close to the threshold: {{value}}.{{/is_warning}}
{{#is_recovery}}{{host}}: back to normal after {{duration}}.{{/is_recovery}}
```

Variabelen: `{{name}}`, `{{group}}`, `{{host}}`, `{{value}}`, `{{last_value}}`, `{{state}}`, `{{priority}}`, `{{threshold}}`, `{{duration}}`, `{{url}}`, `{{tags.<key>}}` en `{{eta}}` voor een voorspelling. Blokken: `is_alert`, `is_warning`, `is_recovery`, `is_nodata`. De vermelding `@canal-<id>` voegt een kanaal toe voor dat bericht.

## De sjablooncatalogus

**Monitoren › Nieuwe monitor › Vanuit een sjabloon**: meer dan 180 sjablonen per familie, elk met zijn variabelen (beoogde tags, drempels, service). Namen en beschrijvingen van sjablonen, en de monitoren die ze aanmaken, zijn voorlopig in het Frans geschreven; elke monitor kan worden hernoemd.

| Familie | Voorbeelden |
|---|---|
| Systeem | cpu of geheugen verzadigd, I/O-wachttijd van schijven, schijf bijna vol, schijf vol binnen 48 u, inodes, swap, abnormale belasting, host meldt zich niet, herstart vereist |
| Services | systemd-unit mislukt, Windows-service gestopt, launchd-daemon gestopt, Supervisor-programma mislukt |
| Beveiliging | certificaat bijna verlopen, openstaande beveiligingsupdates, SSH-brute-forceaanval, SSH onbereikbaar, Wazuh-daemon gestopt, Wazuh-agents losgekoppeld, Suricata zwijgt, door Suricata weggegooide pakketten, Suricata-alarmen van ernst 1 |
| Applicaties | HTTP 5xx-fouten, latentie p95, nieuwe applicatiefout |
| Databases, Berichtenwachtrijen, Zoeken | PostgreSQL, MySQL, Redis, Memcached, MongoDB, RabbitMQ, OpenSearch, PgBouncer, ProxySQL, ClickHouse, CouchDB, Couchbase |
| Web | PHP-FPM (luisterwachtrij, procesplafond bereikt), Varnish (zieke backend, weggegooide sessies), Squid, Lighttpd, Gunicorn |
| Opslag | ZooKeeper, gezondheid van het Ceph-cluster, Ceph-pool bijna vol, Btrfs gedegradeerd of zonder niet-toegewezen ruimte, vastgelopen NFS-mount, NFS-server gestopt, NFS-hertransmissies |
| Directory en identiteit, DNS | OpenLDAP, Keycloak, PowerDNS en zijn Recursor (kwetsbare versie, SERVFAIL) |
| Repositories en registers, Logboeken | Nexus (alleen-lezen, gezondheid), Harbor (component uitgevallen, schijf), Fluentd (buffer vol, uitvoer vast) |
| Netwerk | interface uitgevallen, apparaat onbereikbaar |
| Mail | Postfix-wachtrij |
| Synthetische tests | synthetische test faalt |
| Kubernetes, Cloud, Virtualisatie | clusters, knooppunten, AWS, Azure, Google Cloud, OVHcloud, Scaleway, vSphere, Proxmox, Hyper-V, KVM |
| Generieke verzameling | OpenMetrics-doel onbereikbaar, reeksplafond bereikt, alarm van plug-in, syslog-ontvangst faalt, zwijgend syslog-apparaat, weggegooide syslog-regels, ernstige fouten ontvangen via syslog |
| AI en GPU | Ollama, vLLM, LiteLLM, TGI, llama.cpp: onbereikbaar, wachtrij, latentie; NVIDIA-GPU te heet, verzadigd, geheugen vol, defect |

Een nieuwe omgeving krijgt zes catalogusmonitoren, gekoppeld aan een e-mailkanaal naar het adres van het account: host meldt zich niet, schijf bijna vol, geheugen verzadigd, systemd-unit mislukt, Windows-service gestopt, certificaat bijna verlopen.
