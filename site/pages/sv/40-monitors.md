---
id: monitors
path: /sv/docs/monitors/
title: Övervakare och mallar
nav: Övervakare
section: Larma och agera
order: 40
updated: 2026-12-04
description: "HYPHA:s övervakartyper (mätvärde, värd, kontroll, loggar, APM, syntetisk, anomali, prognos, avvikare, sammansatt, förändring, händelse, process, fel, SLO), deras trösklar, alternativ och mallkatalogen."
lead: "En övervakare utvärderar data varje minut och ändrar tillstånd. Börja med en mall ur katalogen, det finns över 90, eller skriv din egen med en live-förhandsvisning."
---
{{video:5-moniteurs}}

## Tillstånd

| Tillstånd | Betydelse |
|---|---|
| OK | under trösklarna |
| Varning | tröskeln `warning` överskriden |
| Larm | tröskeln `critical` överskriden |
| Inga data | inga data under fönstret (`no_data_s`) |

En grupperad övervakare (`by {host}`) har ett tillstånd per grupp. Varje tillståndsändring registreras, aviserar övervakarens kanaler och skapar en händelse.

## Typer

| Typ | Vad den utvärderar |
|---|---|
| `metric` | en mätvärdesfråga över ett fönster (medelvärde, max, min, summa, senaste värde) |
| `host` | en värd vars agent inte har skickat något under den angivna fördröjningen |
| `service_check` | det sämsta senaste tillståndet för en kontroll (`systemd.unit`, `windows.service`, `launchd.job`, `tls.cert.expiry`…) |
| `log` | antalet rader i en sökning över ett fönster, grupperade per fält eller attribut |
| `apm` | felfrekvens, latens p95 eller genomströmning för en tjänst |
| `synthetic` | N på varandra följande misslyckanden i ett syntetiskt test |
| `anomaly` | andelen punkter utanför de vanliga gränserna (glidande medelvärde, samma tidsluckor de senaste 7 dagarna, eller säsongsuppdelning) |
| `forecast` | tiden innan en kurva passerar en tröskel, med robust regression (till exempel disk full inom 48 h) |
| `outlier` | gruppen som avviker från de andra (median av absoluta avvikelser) |
| `composite` | ett logiskt uttryck över andra övervakare: `12 && (13 \|\| !14)` |
| `change` | förändringen av en fråga jämfört med samma fönster tidigare |
| `event` | antalet händelser i en sökning (till exempel SNMP-traps) |
| `process` | antalet processer med ett visst namn på varje värd |
| `error_tracking` | nya eller återkomna ärenden på sidan Fel |
| `slo` | återstående felbudget eller förbrukningstakt för ett SLO |

Formuläret visar en live-förhandsvisning: grupperna, deras tillstånd, diagrammet och, beroende på typ, anomaligränserna eller prognosen.

## Trösklar och alternativ

- `critical` och `warning`, med en valfri återhämtningströskel (`critical_recovery`, `warning_recovery`) för att undvika fladder kring ett värde.
- **Prioritet** från P1 (kritisk) till P5 (information).
- **På varandra följande utvärderingar** innan larm ges, och innan återgång till OK.
- **Utvärderingsfördröjning** för data som kommer sent.
- **Värdberoende** (på som standard): när en värd slutar svara hålls värdens övriga larm kvar och aviserar inte. En övervakare kan också bero på andra övervakare.
- **Fladder**: efter fler än 5 ändringar på 30 minuter kommer en enda avisering ”instabil”, därefter tystnad tills det lugnar sig.
- **Ny avisering** så länge larmet pågår, och **eskaleringar** till andra kanaler efter en fördröjning utan kvittering.
- **Tysta** till ett datum, eller tills vidare.

## Meddelandet

Aviseringsmeddelandet accepterar variabler och villkorsblock:

```text
{{#is_alert}}{{name}} on {{host}}: {{value}} (threshold {{threshold}}).{{/is_alert}}
{{#is_warning}}{{host}} is close to the threshold: {{value}}.{{/is_warning}}
{{#is_recovery}}{{host}}: back to normal after {{duration}}.{{/is_recovery}}
```

Variabler: `{{name}}`, `{{group}}`, `{{host}}`, `{{value}}`, `{{last_value}}`, `{{state}}`, `{{priority}}`, `{{threshold}}`, `{{duration}}`, `{{url}}`, `{{tags.<key>}}` och `{{eta}}` för en prognos. Block: `is_alert`, `is_warning`, `is_recovery`, `is_nodata`. Omnämnandet `@canal-<id>` lägger till en kanal för det meddelandet.

## Mallkatalogen

**Övervakare › Ny övervakare › Från en mall**: över 180 mallar per familj, var och en med sina variabler (riktade taggar, trösklar, tjänst). Mallarnas namn och beskrivningar, och de övervakare de skapar, är tills vidare skrivna på franska; vilken övervakare som helst kan döpas om.

| Familj | Exempel |
|---|---|
| System | cpu eller minne mättat, disk-I/O-väntetid, disk nästan full, disk full inom 48 h, inoder, swap, onormal belastning, värd rapporterar inte, omstart krävs |
| Tjänster | systemd-enhet misslyckad, Windows-tjänst stoppad, launchd-daemon stoppad, Supervisor-program misslyckat |
| Säkerhet | certifikat nära utgång, väntande säkerhetsuppdateringar, SSH-brute force-attack, SSH onåbar, Wazuh-daemon stoppad, Wazuh-agenter frånkopplade, Suricata tyst, paket som Suricata kastat, Suricata-larm av allvarlighetsgrad 1 |
| Applikationer | HTTP 5xx-fel, latens p95, nytt applikationsfel |
| Databaser, Meddelandeköer, Sök | PostgreSQL, MySQL, Redis, Memcached, MongoDB, RabbitMQ, OpenSearch, PgBouncer, ProxySQL, ClickHouse, CouchDB, Couchbase |
| Webb | PHP-FPM (lyssningskö, processtak nått), Varnish (sjuk backend, kastade sessioner), Squid, Lighttpd, Gunicorn |
| Lagring | ZooKeeper, Ceph-klustrets hälsa, Ceph-pool nästan full, Btrfs degraderat eller utan oallokerat utrymme, hängd NFS-montering, NFS-server stoppad, NFS-återsändningar |
| Katalog och identitet, DNS | OpenLDAP, Keycloak, PowerDNS och dess Recursor (sårbar version, SERVFAIL) |
| Förråd och register, Loggar | Nexus (skrivskyddat, hälsa), Harbor (komponent nere, disk), Fluentd (buffert full, utdata fastnat) |
| Nätverk | gränssnitt nere, enhet onåbar |
| E-post | Postfix-kö |
| Syntetiska tester | syntetiskt test misslyckas |
| Kubernetes, Moln, Virtualisering | kluster, noder, AWS, Azure, Google Cloud, OVHcloud, Scaleway, vSphere, Proxmox, Hyper-V, KVM |
| Generisk insamling | OpenMetrics-mål onåbart, serietak nått, larm från insticksmodul, syslog-mottagning misslyckas, tyst syslog-enhet, kastade syslog-rader, allvarliga fel som tas emot via syslog |
| AI och GPU | Ollama, vLLM, LiteLLM, TGI, llama.cpp: onåbar, kö, latens; NVIDIA-GPU för varm, mättad, minne fullt, felaktig |

En ny miljö får sex katalogövervakare, kopplade till en e-postkanal till kontots adress: värd rapporterar inte, disk nästan full, minne mättat, systemd-enhet misslyckad, Windows-tjänst stoppad, certifikat nära utgång.
