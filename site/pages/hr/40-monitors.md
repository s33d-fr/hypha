---
id: monitors
path: /hr/docs/monitors/
title: Monitori i predlošci
nav: Monitori
section: Alarmi i djelovanje
order: 40
updated: 2026-12-04
description: Vrste monitora HYPHA-e (metrika, host, provjera, dnevnici, APM, sintetički, anomalija, prognoza, outlier, složeni, promjena, događaj, proces, pogreške, SLO), njihovi pragovi, opcije i katalog predložaka.
lead: Monitor svake minute procjenjuje podatke i mijenja stanje. Počnite s predloškom iz kataloga, njih je više od 90, ili napišite vlastiti uz pregled uživo.
---
{{video:5-moniteurs}}

## Stanja

| Stanje | Značenje |
|---|---|
| OK | ispod pragova |
| Upozorenje | prag `warning` prijeđen |
| Alarm | prag `critical` prijeđen |
| Bez podataka | u prozoru nema podataka (`no_data_s`) |

Grupirani monitor (`by {host}`) ima jedno stanje po grupi. Svaka promjena stanja se bilježi, obavještava kanale monitora i stvara događaj.

## Vrste

| Vrsta | Što procjenjuje |
|---|---|
| `metric` | upit nad metrikom u prozoru (prosjek, maksimum, minimum, suma, zadnja vrijednost) |
| `host` | host čiji agent nije ništa poslao u zadanoj odgodi |
| `service_check` | najgore nedavno stanje provjere (`systemd.unit`, `windows.service`, `launchd.job`, `tls.cert.expiry`…) |
| `log` | broj redaka pretrage u prozoru, grupiranih po polju ili atributu |
| `apm` | stopa pogrešaka, latencija p95 ili propusnost servisa |
| `synthetic` | N uzastopnih neuspjeha sintetičkog testa |
| `anomaly` | udio točaka izvan uobičajenih granica (klizni prosjek, isti intervali zadnjih 7 dana ili sezonska dekompozicija) |
| `forecast` | vrijeme prije nego krivulja prijeđe prag, robusnom regresijom (na primjer disk pun za 48 h) |
| `outlier` | grupa koja odstupa od ostalih (medijan apsolutnih odstupanja) |
| `composite` | logički izraz nad drugim monitorima: `12 && (13 \|\| !14)` |
| `change` | promjena upita u usporedbi s istim prozorom ranije |
| `event` | broj događaja pretrage (na primjer SNMP trapovi) |
| `process` | broj procesa sa zadanim imenom na svakom hostu |
| `error_tracking` | novi ili regresirani problemi stranice Pogreške |
| `slo` | preostali proračun pogrešaka ili brzina potrošnje SLO-a |

Obrazac prikazuje pregled uživo: grupe, njihovo stanje, grafikon i, ovisno o vrsti, granice anomalije ili prognozu.

## Pragovi i opcije

- `critical` i `warning`, s neobveznim pragom oporavka (`critical_recovery`, `warning_recovery`) kako bi se izbjeglo treperenje oko vrijednosti.
- **Prioritet** od P1 (kritično) do P5 (informacija).
- **Uzastopne procjene** prije alarmiranja i prije povratka na OK.
- **Odgoda procjene** za zakašnjele podatke.
- **Ovisnost o hostu** (prema zadanim postavkama uključena): kad host prestane odgovarati, ostali alarmi tog hosta zadržavaju se i ne obavještavaju. Monitor može ovisiti i o drugim monitorima.
- **Treperenje**: nakon više od 5 promjena u 30 minuta, jedna jedina obavijest „nestabilno”, zatim tišina dok se stvari ne smire.
- **Ponovna obavijest** dok alarm traje i **eskalacije** na druge kanale nakon odgode bez potvrde.
- **Utišavanje** do datuma ili na neodređeno vrijeme.

## Poruka

Poruka obavijesti prihvaća varijable i uvjetne blokove:

```text
{{#is_alert}}{{name}} on {{host}}: {{value}} (threshold {{threshold}}).{{/is_alert}}
{{#is_warning}}{{host}} is close to the threshold: {{value}}.{{/is_warning}}
{{#is_recovery}}{{host}}: back to normal after {{duration}}.{{/is_recovery}}
```

Varijable: `{{name}}`, `{{group}}`, `{{host}}`, `{{value}}`, `{{last_value}}`, `{{state}}`, `{{priority}}`, `{{threshold}}`, `{{duration}}`, `{{url}}`, `{{tags.<key>}}` i `{{eta}}` za prognozu. Blokovi: `is_alert`, `is_warning`, `is_recovery`, `is_nodata`. Spominjanje `@canal-<id>` dodaje kanal za tu poruku.

## Katalog predložaka

**Monitori › Novi monitor › Iz predloška**: više od 180 predložaka po obiteljima, svaki sa svojim varijablama (ciljane oznake, pragovi, servis). Nazivi i opisi predložaka te monitori koje stvaraju za sada su napisani na francuskom; svaki se monitor može preimenovati.

| Obitelj | Primjeri |
|---|---|
| Sustav | CPU ili memorija zasićeni, čekanje na I/O diska, disk gotovo pun, disk pun za 48 h, inodeovi, swap, neuobičajeno opterećenje, host ne javlja, potrebno ponovno pokretanje |
| Servisi | systemd jedinica propala, Windows servis zaustavljen, launchd daemon zaustavljen, Supervisor program propao |
| Sigurnost | certifikat pred istekom, sigurnosna ažuriranja na čekanju, brute-force napad na SSH, SSH nedostupan, Wazuh daemon zaustavljen, Wazuh agenti prekinuti, Suricata šuti, paketi koje je Suricata odbacila, Suricata alarmi ozbiljnosti 1 |
| Aplikacije | HTTP 5xx pogreške, latencija p95, nova pogreška aplikacije |
| Baze podataka, Redovi poruka, Pretraživanje | PostgreSQL, MySQL, Redis, Memcached, MongoDB, RabbitMQ, OpenSearch, PgBouncer, ProxySQL, ClickHouse, CouchDB, Couchbase |
| Web | PHP-FPM (red slušanja, dosegnuto ograničenje procesa), Varnish (bolestan backend, odbačene sesije), Squid, Lighttpd, Gunicorn |
| Pohrana | ZooKeeper, zdravlje Ceph klastera, Ceph pool gotovo pun, Btrfs degradiran ili bez nedodijeljenog prostora, zaglavljeni NFS mount, NFS poslužitelj zaustavljen, NFS retransmisije |
| Direktorij i identitet, DNS | OpenLDAP, Keycloak, PowerDNS i njegov Recursor (ranjiva verzija, SERVFAIL) |
| Repozitoriji i registri, Dnevnici | Nexus (samo za čitanje, zdravlje), Harbor (komponenta pala, disk), Fluentd (međuspremnik pun, izlaz zaglavljen) |
| Mreža | sučelje palo, uređaj nedostupan |
| Pošta | Postfix red |
| Sintetički testovi | sintetički test ne prolazi |
| Kubernetes, Oblak, Virtualizacija | klasteri, čvorovi, AWS, Azure, Google Cloud, OVHcloud, Scaleway, vSphere, Proxmox, Hyper-V, KVM |
| Generičko prikupljanje | OpenMetrics cilj nedostupan, dosegnuto ograničenje serija, alarmiranje dodatka, prijem syslogga ne uspijeva, syslog uređaj šuti, odbačeni syslog retci, teške pogreške primljene preko syslogga |
| AI i GPU | Ollama, vLLM, LiteLLM, TGI, llama.cpp: nedostupni, red, latencija; NVIDIA GPU pretopao, zasićen, memorija puna, neispravan |

Novi prostor prima šest monitora iz kataloga, povezanih s e-mail kanalom na adresu računa: host ne javlja, disk gotovo pun, memorija zasićena, systemd jedinica propala, Windows servis zaustavljen, certifikat pred istekom.
