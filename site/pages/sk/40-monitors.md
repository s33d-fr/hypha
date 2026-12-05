---
id: monitors
path: /sk/docs/monitors/
title: Monitory a šablóny
nav: Monitory
section: Výstrahy a akcie
order: 40
updated: 2026-12-04
description: "Typy monitorov HYPHA (metrika, hostiteľ, kontrola, záznamy, APM, syntetický test, anomálie, predpoveď, odľahlá hodnota, zložený, zmena, udalosť, proces, chyby, SLO), ich prahové hodnoty, voľby a katalóg šablón."
lead: Monitor vyhodnocuje údaje každú minútu a mení stav. Začnite šablónou z katalógu, je ich viac ako 90, alebo napíšte vlastnú so živým náhľadom.
---
{{video:5-moniteurs}}

## Stavy

| Stav | Význam |
|---|---|
| OK | pod prahovými hodnotami |
| Upozornenie | prekročená prahová hodnota `warning` |
| Výstraha | prekročená prahová hodnota `critical` |
| Bez údajov | žiadne údaje v okne (`no_data_s`) |

Zoskupený monitor (`by {host}`) má jeden stav na skupinu. Každá zmena stavu sa zaznamená, oznámi sa kanálom monitora a vytvorí udalosť.

## Typy

| Typ | Čo vyhodnocuje |
|---|---|
| `metric` | dopyt na metriku v okne (priemer, maximum, minimum, súčet, posledná hodnota) |
| `host` | hostiteľ, ktorého agent nič neposlal po stanovenú dobu |
| `service_check` | najhorší nedávny stav kontroly (`systemd.unit`, `windows.service`, `launchd.job`, `tls.cert.expiry`…) |
| `log` | počet riadkov vyhľadávania v okne, zoskupený podľa poľa alebo atribútu |
| `apm` | miera chýb, latencia p95 alebo priepustnosť služby |
| `synthetic` | N po sebe idúcich zlyhaní syntetického testu |
| `anomaly` | podiel bodov mimo obvyklé medze (kĺzavý priemer, rovnaké intervaly za posledných 7 dní alebo sezónna dekompozícia) |
| `forecast` | doba, kým krivka prekročí prahovú hodnotu, robustnou regresiou (napríklad plný disk do 48 h) |
| `outlier` | skupina, ktorá sa odchyľuje od ostatných (medián absolútnych odchýlok) |
| `composite` | logický výraz nad inými monitormi: `12 && (13 \|\| !14)` |
| `change` | zmena dopytu oproti rovnakému oknu skôr |
| `event` | počet udalostí vyhľadávania (napríklad pasce SNMP) |
| `process` | počet procesov s daným názvom na každom hostiteľovi |
| `error_tracking` | nové alebo regresné problémy stránky Chyby |
| `slo` | zostávajúci rozpočet chýb alebo rýchlosť spotreby SLO |

Formulár zobrazuje živý náhľad: skupiny, ich stav, graf a podľa typu medze anomálie alebo predpoveď.

## Prahové hodnoty a voľby

- `critical` a `warning`, s voliteľnou prahovou hodnotou obnovenia (`critical_recovery`, `warning_recovery`), aby sa zabránilo kolísaniu okolo hodnoty.
- **Priorita** od P1 (kritická) do P5 (informácia).
- **Po sebe idúce vyhodnotenia** pred výstrahou a pred návratom do OK.
- **Oneskorenie vyhodnotenia** pre neskoro došlé údaje.
- **Závislosť od hostiteľa** (predvolene zapnutá): keď hostiteľ prestane odpovedať, ostatné výstrahy tohto hostiteľa sa pozdržia a neoznamujú sa. Monitor môže tiež závisieť od iných monitorov.
- **Kolísanie**: po viac ako 5 zmenách za 30 minút jediné oznámenie „nestabilný“, potom ticho, kým sa situácia neupokojí.
- **Opakované oznámenie**, kým výstraha trvá, a **eskalácie** na iné kanály po prestávke bez potvrdenia.
- **Stlmiť** do dátumu alebo bez obmedzenia.

## Správa

Správa oznámenia prijíma premenné a podmienené bloky:

```text
{{#is_alert}}{{name}} on {{host}}: {{value}} (threshold {{threshold}}).{{/is_alert}}
{{#is_warning}}{{host}} is close to the threshold: {{value}}.{{/is_warning}}
{{#is_recovery}}{{host}}: back to normal after {{duration}}.{{/is_recovery}}
```

Premenné: `{{name}}`, `{{group}}`, `{{host}}`, `{{value}}`, `{{last_value}}`, `{{state}}`, `{{priority}}`, `{{threshold}}`, `{{duration}}`, `{{url}}`, `{{tags.<key>}}` a `{{eta}}` pre predpoveď. Bloky: `is_alert`, `is_warning`, `is_recovery`, `is_nodata`. Zmienka `@canal-<id>` pridá k danej správe kanál.

## Katalóg šablón

**Monitory › Nový monitor › Zo šablóny**: viac ako 180 šablón podľa rodín, každá s vlastnými premennými (cielené štítky, prahové hodnoty, služba). Názvy a popisy šablón i monitory, ktoré vytvárajú, sú zatiaľ písané po francúzsky; ktorýkoľvek monitor možno premenovať.

| Rodina | Príklady |
|---|---|
| Systém | CPU alebo pamäť nasýtená, čakanie na V/V disku, disk takmer plný, disk plný do 48 h, inody, swap, abnormálna záťaž, hostiteľ nehlási, vyžadovaný reštart |
| Služby | zlyhala jednotka systemd, zastavená služba Windows, zastavený démon launchd, zlyhal program Supervisoru |
| Zabezpečenie | certifikát pred vypršaním, čakajúce bezpečnostné aktualizácie, útok hrubou silou na SSH, SSH nedostupné, zastavený démon Wazuh, odpojení agenti Wazuh, mlčiaca Suricata, pakety zahodené Suricatou, výstrahy Suricaty so závažnosťou 1 |
| Aplikácie | chyby HTTP 5xx, latencia p95, nová chyba aplikácie |
| Databázy, Fronty správ, Vyhľadávanie | PostgreSQL, MySQL, Redis, Memcached, MongoDB, RabbitMQ, OpenSearch, PgBouncer, ProxySQL, ClickHouse, CouchDB, Couchbase |
| Web | PHP-FPM (fronta počúvania, dosiahnutý limit procesov), Varnish (chorý backend, zahodené relácie), Squid, Lighttpd, Gunicorn |
| Úložisko | ZooKeeper, zdravie clustra Ceph, takmer plný pool Ceph, Btrfs degradovaný alebo bez neprideleného miesta, zaseknuté pripojenie NFS, zastavený server NFS, opakované prenosy NFS |
| Adresáre a identita, DNS | OpenLDAP, Keycloak, PowerDNS a jeho Recursor (zraniteľná verzia, SERVFAIL) |
| Repozitáre a registre, Záznamy | Nexus (iba na čítanie, zdravie), Harbor (komponent nefunguje, disk), Fluentd (plný buffer, zablokovaný výstup) |
| Sieť | rozhranie nefunguje, zariadenie nedostupné |
| Pošta | fronta Postfixu |
| Syntetické testy | syntetický test zlyháva |
| Kubernetes, Cloud, Virtualizácia | clustre, uzly, AWS, Azure, Google Cloud, OVHcloud, Scaleway, vSphere, Proxmox, Hyper-V, KVM |
| Všeobecný zber | cieľ OpenMetrics nedostupný, dosiahnutý strop radov, výstraha pluginu, zlyháva príjem syslogu, mlčiace zariadenie syslog, zahodené riadky syslogu, závažné chyby prijaté cez syslog |
| AI a GPU | Ollama, vLLM, LiteLLM, TGI, llama.cpp: nedostupné, fronta, latencia; GPU NVIDIA príliš horúca, nasýtená, plná pamäť, chybná |

Nový priestor dostane šesť monitorov z katalógu, prepojených s e-mailovým kanálom na adresu účtu: hostiteľ nehlási, disk takmer plný, pamäť nasýtená, zlyhala jednotka systemd, zastavená služba Windows, certifikát pred vypršaním.
