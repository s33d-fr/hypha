---
id: monitors
path: /ro/docs/monitors/
title: Monitoare și șabloane
nav: Monitoare
section: Alertare și acțiune
order: 40
updated: 2026-12-04
description: "Tipurile de monitoare HYPHA (metrică, gazdă, verificare, jurnale, APM, sintetic, anomalie, prognoză, valoare aberantă, compus, variație, eveniment, proces, erori, SLO), pragurile, opțiunile lor și catalogul de șabloane."
lead: Un monitor evaluează datele în fiecare minut și schimbă starea. Pornește de la un șablon din catalog, sunt peste 90, sau scrie-l pe al tău cu o previzualizare în direct.
---
{{video:5-moniteurs}}

## Stări

| Stare | Semnificație |
|---|---|
| OK | sub praguri |
| Avertisment | pragul `warning` a fost depășit |
| Alertă | pragul `critical` a fost depășit |
| Fără date | nicio dată pe fereastră (`no_data_s`) |

Un monitor grupat (`by {host}`) are o stare pe grup. Fiecare schimbare de stare este înregistrată, notifică canalele monitorului și creează un eveniment.

## Tipuri

| Tip | Ce evaluează |
|---|---|
| `metric` | o interogare de metrică pe o fereastră (medie, maxim, minim, sumă, ultima valoare) |
| `host` | o gazdă al cărei agent nu a trimis nimic de la întârzierea stabilită |
| `service_check` | cea mai proastă stare recentă a unei verificări (`systemd.unit`, `windows.service`, `launchd.job`, `tls.cert.expiry`…) |
| `log` | numărul de linii al unei căutări pe o fereastră, grupat după câmp sau atribut |
| `apm` | rata de erori, latența p95 sau debitul unui serviciu |
| `synthetic` | N eșecuri consecutive ale unui test sintetic |
| `anomaly` | ponderea punctelor din afara limitelor obișnuite (medie glisantă, aceleași intervale din ultimele 7 zile sau descompunere sezonieră) |
| `forecast` | timpul până când o curbă depășește un prag, prin regresie robustă (de exemplu, disc plin în 48 h) |
| `outlier` | grupul care se abate de la celelalte (deviație absolută mediană) |
| `composite` | o expresie logică peste alte monitoare: `12 && (13 \|\| !14)` |
| `change` | variația unei interogări față de aceeași fereastră de mai devreme |
| `event` | numărul de evenimente ale unei căutări (de exemplu, trap-uri SNMP) |
| `process` | numărul de procese cu un nume dat pe fiecare gazdă |
| `error_tracking` | problemele noi sau regresate din pagina Erori |
| `slo` | bugetul de erori rămas sau ritmul de consum al unui SLO |

Formularul arată o previzualizare în direct: grupurile, starea lor, graficul și, în funcție de tip, limitele anomaliei sau prognoza.

## Praguri și opțiuni

- `critical` și `warning`, cu un prag de revenire opțional (`critical_recovery`, `warning_recovery`) pentru a evita oscilațiile în jurul unei valori.
- **Prioritate** de la P1 (critic) la P5 (informație).
- **Evaluări consecutive** înainte de alertare și înainte de revenirea la OK.
- **Întârziere de evaluare** pentru datele care sosesc târziu.
- **Dependență de gazdă** (activă implicit): când o gazdă nu mai răspunde, celelalte alerte ale gazdei sunt reținute și nu notifică. Un monitor poate depinde și de alte monitoare.
- **Oscilație**: peste 5 schimbări în 30 de minute, o singură notificare „instabil”, apoi liniște până când lucrurile se calmează.
- **Renotificare** cât timp alerta durează și **escaladări** către alte canale după o întârziere fără confirmare.
- **Silențiere** până la o dată sau pe termen nedefinit.

## Mesajul

Mesajul de notificare acceptă variabile și blocuri condiționale:

```text
{{#is_alert}}{{name}} on {{host}}: {{value}} (threshold {{threshold}}).{{/is_alert}}
{{#is_warning}}{{host}} is close to the threshold: {{value}}.{{/is_warning}}
{{#is_recovery}}{{host}}: back to normal after {{duration}}.{{/is_recovery}}
```

Variabile: `{{name}}`, `{{group}}`, `{{host}}`, `{{value}}`, `{{last_value}}`, `{{state}}`, `{{priority}}`, `{{threshold}}`, `{{duration}}`, `{{url}}`, `{{tags.<key>}}` și `{{eta}}` pentru o prognoză. Blocuri: `is_alert`, `is_warning`, `is_recovery`, `is_nodata`. Mențiunea `@canal-<id>` adaugă un canal pentru acel mesaj.

## Catalogul de șabloane

**Monitoare › Monitor nou › Dintr-un șablon**: peste 180 de șabloane pe familii, fiecare cu variabilele ei (etichete vizate, praguri, serviciu). Numele și descrierile șabloanelor, precum și monitoarele create de ele, sunt scrise deocamdată în franceză; orice monitor poate fi redenumit.

| Familie | Exemple |
|---|---|
| Sistem | CPU sau memorie saturată, așteptare I/O pe disc, disc aproape plin, disc plin în 48 h, inode-uri, swap, încărcare anormală, gazdă care nu raportează, repornire necesară |
| Servicii | unitate systemd eșuată, serviciu Windows oprit, daemon launchd oprit, program Supervisor eșuat |
| Securitate | certificat aproape de expirare, actualizări de securitate în așteptare, atac prin forță brută SSH, SSH inaccesibil, daemon Wazuh oprit, agenți Wazuh deconectați, Suricata mută, pachete abandonate de Suricata, alerte de severitate 1 Suricata |
| Aplicații | erori HTTP 5xx, latența p95, eroare nouă de aplicație |
| Baze de date, Cozi de mesaje, Căutare | PostgreSQL, MySQL, Redis, Memcached, MongoDB, RabbitMQ, OpenSearch, PgBouncer, ProxySQL, ClickHouse, CouchDB, Couchbase |
| Web | PHP-FPM (coadă de ascultare, plafon de procese atins), Varnish (backend bolnav, sesiuni abandonate), Squid, Lighttpd, Gunicorn |
| Stocare | ZooKeeper, starea clusterului Ceph, pool Ceph aproape plin, Btrfs degradat sau fără spațiu nealocat, montare NFS blocată, server NFS oprit, retransmisii NFS |
| Director și identitate, DNS | OpenLDAP, Keycloak, PowerDNS și Recursor-ul său (versiune vulnerabilă, SERVFAIL) |
| Depozite și registre, Jurnale | Nexus (doar citire, sănătate), Harbor (componentă căzută, disc), Fluentd (buffer plin, ieșire blocată) |
| Rețea | interfață căzută, dispozitiv inaccesibil |
| E-mail | coada Postfix |
| Teste sintetice | test sintetic în eșec |
| Kubernetes, Cloud, Virtualizare | clustere, noduri, AWS, Azure, Google Cloud, OVHcloud, Scaleway, vSphere, Proxmox, Hyper-V, KVM |
| Colectare generică | țintă OpenMetrics inaccesibilă, plafon de serii atins, plugin care alertează, recepție syslog în eșec, dispozitiv syslog mut, linii syslog abandonate, erori severe primite prin syslog |
| IA și GPU | Ollama, vLLM, LiteLLM, TGI, llama.cpp: inaccesibil, coadă, latență; GPU NVIDIA prea fierbinte, saturat, memorie plină, defect |

Un spațiu de lucru nou primește șase monitoare din catalog, legate de un canal de e-mail către adresa contului: gazdă care nu raportează, disc aproape plin, memorie saturată, unitate systemd eșuată, serviciu Windows oprit, certificat aproape de expirare.
