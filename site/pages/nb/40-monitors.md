---
id: monitors
path: /nb/docs/monitors/
title: Overvåkere og maler
nav: Overvåkere
section: Varsle og handle
order: 40
updated: 2026-12-04
description: Typene overvåkere i HYPHA (metrikk, vert, kontroll, logger, APM, syntetisk, anomali, prognose, avviker, sammensatt, endring, hendelse, prosess, feil, SLO), terskler, alternativer og malkatalogen.
lead: En overvåker evaluerer data hvert minutt og endrer tilstand. Start fra en mal i katalogen, det finnes mer enn 90, eller skriv din egen med forhåndsvisning direkte.
---
{{video:5-moniteurs}}

## Tilstander

| Tilstand | Betydning |
|---|---|
| OK | under tersklene |
| Advarsel | terskelen `warning` er krysset |
| Alarm | terskelen `critical` er krysset |
| Ingen data | ingen data i vinduet (`no_data_s`) |

En gruppert overvåker (`by {host}`) har én tilstand per gruppe. Hver tilstandsendring registreres, varsler kanalene til overvåkeren og oppretter en hendelse.

## Typer

| Type | Hva den evaluerer |
|---|---|
| `metric` | en metrikkspørring over et vindu (gjennomsnitt, maks, min, sum, siste verdi) |
| `host` | en vert hvis agent ikke har sendt noe på den fastsatte tiden |
| `service_check` | den verste nylige tilstanden til en kontroll (`systemd.unit`, `windows.service`, `launchd.job`, `tls.cert.expiry`…) |
| `log` | antall linjer i et søk over et vindu, gruppert etter felt eller attributt |
| `apm` | feilrate, ventetid p95 eller gjennomstrømning for en tjeneste |
| `synthetic` | N feil på rad i en syntetisk test |
| `anomaly` | andelen punkter utenfor de vanlige grensene (glidende gjennomsnitt, samme tidsrom de siste 7 dagene, eller sesongdekomponering) |
| `forecast` | tiden før en kurve krysser en terskel, med robust regresjon (for eksempel disk full innen 48 t) |
| `outlier` | gruppen som avviker fra de andre (median absolutt avvik) |
| `composite` | et logisk uttrykk over andre overvåkere: `12 && (13 \|\| !14)` |
| `change` | endringen i en spørring sammenlignet med samme vindu tidligere |
| `event` | antall hendelser i et søk (for eksempel SNMP-traps) |
| `process` | antall prosesser med et gitt navn på hver vert |
| `error_tracking` | nye eller regresserte saker på siden Feil |
| `slo` | gjenstående feilbudsjett eller forbruksrate for en SLO |

Skjemaet viser en forhåndsvisning direkte: gruppene, tilstanden deres, diagrammet, og etter typen grensene for anomalien eller prognosen.

## Terskler og alternativer

- `critical` og `warning`, med en valgfri gjenopprettingsterskel (`critical_recovery`, `warning_recovery`) for å unngå svingninger rundt en verdi.
- **Prioritet** fra P1 (kritisk) til P5 (informasjon).
- **Påfølgende evalueringer** før varsling, og før retur til OK.
- **Evalueringsforsinkelse** for data som kommer sent.
- **Vertsavhengighet** (på som standard): når en vert slutter å svare, holdes de andre alarmene fra den verten tilbake og varsler ikke. En overvåker kan også avhenge av andre overvåkere.
- **Flapping**: utover 5 endringer på 30 minutter kommer ett enkelt «ustabil»-varsel, deretter stillhet til det roer seg.
- **Gjentatt varsling** så lenge alarmen varer, og **eskaleringer** til andre kanaler etter en frist uten kvittering.
- **Dempe** til en dato, eller på ubestemt tid.

## Meldingen

Varslingsmeldingen godtar variabler og betingede blokker:

```text
{{#is_alert}}{{name}} on {{host}}: {{value}} (threshold {{threshold}}).{{/is_alert}}
{{#is_warning}}{{host}} is close to the threshold: {{value}}.{{/is_warning}}
{{#is_recovery}}{{host}}: back to normal after {{duration}}.{{/is_recovery}}
```

Variabler: `{{name}}`, `{{group}}`, `{{host}}`, `{{value}}`, `{{last_value}}`, `{{state}}`, `{{priority}}`, `{{threshold}}`, `{{duration}}`, `{{url}}`, `{{tags.<key>}}`, og `{{eta}}` for en prognose. Blokker: `is_alert`, `is_warning`, `is_recovery`, `is_nodata`. Omtalen `@canal-<id>` legger til en kanal for den meldingen.

## Malkatalogen

**Overvåkere › Ny overvåker › Fra en mal**: mer enn 180 maler etter familie, hver med sine variabler (tagger som rettes mot, terskler, tjeneste). Navn og beskrivelser av maler, og overvåkerne de oppretter, er foreløpig skrevet på fransk; alle overvåkere kan gis nytt navn.

| Familie | Eksempler |
|---|---|
| System | CPU eller minne mettet, I/O-venting på disk, disk nesten full, disk full innen 48 t, inoder, swap, unormal last, vert som ikke rapporterer, omstart nødvendig |
| Tjenester | systemd-enhet feilet, Windows-tjeneste stoppet, launchd-daemon stoppet, Supervisor-program feilet |
| Sikkerhet | sertifikat nær utløp, ventende sikkerhetsoppdateringer, brute force-angrep mot SSH, SSH utilgjengelig, Wazuh-daemon stoppet, Wazuh-agenter frakoblet, Suricata stille, pakker forkastet av Suricata, Suricata-alarmer med alvorlighet 1 |
| Applikasjoner | HTTP 5xx-feil, ventetid p95, ny applikasjonsfeil |
| Databaser, Meldingskøer, Søk | PostgreSQL, MySQL, Redis, Memcached, MongoDB, RabbitMQ, OpenSearch, PgBouncer, ProxySQL, ClickHouse, CouchDB, Couchbase |
| Web | PHP-FPM (lyttekø, grense for prosesser nådd), Varnish (syk backend, forkastede økter), Squid, Lighttpd, Gunicorn |
| Lagring | ZooKeeper, helse i Ceph-klynge, Ceph-pool nesten full, Btrfs degradert eller tom for uallokert plass, hengende NFS-montering, NFS-server stoppet, NFS-retransmisjoner |
| Katalog og identitet, DNS | OpenLDAP, Keycloak, PowerDNS og Recursor (sårbar versjon, SERVFAIL) |
| Depoter og registre, Logger | Nexus (skrivebeskyttet, helse), Harbor (komponent nede, disk), Fluentd (buffer full, utgang fastlåst) |
| Nettverk | grensesnitt nede, enhet utilgjengelig |
| E-post | Postfix-kø |
| Syntetiske tester | syntetisk test feiler |
| Kubernetes, Sky, Virtualisering | klynger, noder, AWS, Azure, Google Cloud, OVHcloud, Scaleway, vSphere, Proxmox, Hyper-V, KVM |
| Generisk innsamling | OpenMetrics-mål utilgjengelig, grense for serier nådd, plugin som varsler, mottak av syslog feiler, syslog-enhet stille, forkastede syslog-linjer, alvorlige feil mottatt via syslog |
| KI og GPU | Ollama, vLLM, LiteLLM, TGI, llama.cpp: utilgjengelig, kø, ventetid; NVIDIA-GPU for varm, mettet, minne fullt, defekt |

Et nytt arbeidsområde får seks overvåkere fra katalogen, koblet til en e-postkanal til kontoens adresse: vert som ikke rapporterer, disk nesten full, minne mettet, systemd-enhet feilet, Windows-tjeneste stoppet, sertifikat nær utløp.
