---
id: monitors
path: /cs/docs/monitors/
title: Monitory a šablony
nav: Monitory
section: Výstrahy a akce
order: 40
updated: 2026-12-04
description: "Typy monitorů HYPHA (metrika, hostitel, kontrola, záznamy, APM, syntetický test, anomálie, předpověď, odlehlá hodnota, složený, změna, událost, proces, chyby, SLO), jejich prahové hodnoty, volby a katalog šablon."
lead: Monitor vyhodnocuje data každou minutu a mění stav. Začněte šablonou z katalogu, je jich více než 90, nebo napište vlastní s živým náhledem.
---
{{video:5-moniteurs}}

## Stavy

| Stav | Význam |
|---|---|
| OK | pod prahovými hodnotami |
| Upozornění | překročena prahová hodnota `warning` |
| Výstraha | překročena prahová hodnota `critical` |
| Bez dat | žádná data v okně (`no_data_s`) |

Seskupený monitor (`by {host}`) má jeden stav na skupinu. Každá změna stavu se zaznamená, oznámí se kanálům monitoru a vytvoří událost.

## Typy

| Typ | Co vyhodnocuje |
|---|---|
| `metric` | dotaz na metriku v okně (průměr, maximum, minimum, součet, poslední hodnota) |
| `host` | hostitel, jehož agent nic neposlal po stanovenou dobu |
| `service_check` | nejhorší nedávný stav kontroly (`systemd.unit`, `windows.service`, `launchd.job`, `tls.cert.expiry`…) |
| `log` | počet řádků vyhledávání v okně, seskupený podle pole nebo atributu |
| `apm` | míra chyb, latence p95 nebo propustnost služby |
| `synthetic` | N po sobě jdoucích selhání syntetického testu |
| `anomaly` | podíl bodů mimo obvyklé meze (klouzavý průměr, stejné intervaly za posledních 7 dní nebo sezónní dekompozice) |
| `forecast` | doba, než křivka překročí prahovou hodnotu, robustní regresí (například plný disk do 48 h) |
| `outlier` | skupina, která se odchyluje od ostatních (medián absolutních odchylek) |
| `composite` | logický výraz nad jinými monitory: `12 && (13 \|\| !14)` |
| `change` | změna dotazu oproti stejnému oknu dříve |
| `event` | počet událostí vyhledávání (například pasti SNMP) |
| `process` | počet procesů s daným názvem na každém hostiteli |
| `error_tracking` | nové nebo regresní problémy stránky Chyby |
| `slo` | zbývající rozpočet chyb nebo rychlost spotřeby SLO |

Formulář zobrazuje živý náhled: skupiny, jejich stav, graf a podle typu meze anomálie nebo předpověď.

## Prahové hodnoty a volby

- `critical` a `warning`, s volitelnou prahovou hodnotou obnovení (`critical_recovery`, `warning_recovery`), aby se zabránilo kolísání kolem hodnoty.
- **Priorita** od P1 (kritická) do P5 (informace).
- **Po sobě jdoucí vyhodnocení** před výstrahou a před návratem do OK.
- **Zpoždění vyhodnocení** pro pozdě došlá data.
- **Závislost na hostiteli** (ve výchozím stavu zapnutá): když hostitel přestane odpovídat, ostatní výstrahy tohoto hostitele se pozdrží a neoznamují se. Monitor může také záviset na jiných monitorech.
- **Kolísání**: po více než 5 změnách za 30 minut jediné oznámení „nestabilní“, poté ticho, dokud se situace neuklidní.
- **Opakované oznámení**, dokud výstraha trvá, a **eskalace** na jiné kanály po prodlevě bez potvrzení.
- **Ztlumit** do data nebo bez omezení.

## Zpráva

Zpráva oznámení přijímá proměnné a podmíněné bloky:

```text
{{#is_alert}}{{name}} on {{host}}: {{value}} (threshold {{threshold}}).{{/is_alert}}
{{#is_warning}}{{host}} is close to the threshold: {{value}}.{{/is_warning}}
{{#is_recovery}}{{host}}: back to normal after {{duration}}.{{/is_recovery}}
```

Proměnné: `{{name}}`, `{{group}}`, `{{host}}`, `{{value}}`, `{{last_value}}`, `{{state}}`, `{{priority}}`, `{{threshold}}`, `{{duration}}`, `{{url}}`, `{{tags.<key>}}` a `{{eta}}` pro předpověď. Bloky: `is_alert`, `is_warning`, `is_recovery`, `is_nodata`. Zmínka `@canal-<id>` přidá k dané zprávě kanál.

## Katalog šablon

**Monitory › Nový monitor › Ze šablony**: více než 180 šablon podle rodin, každá s vlastními proměnnými (cílené štítky, prahové hodnoty, služba). Názvy a popisy šablon i monitory, které vytvářejí, jsou zatím psány francouzsky; kterýkoli monitor lze přejmenovat.

| Rodina | Příklady |
|---|---|
| Systém | CPU nebo paměť nasycená, čekání na V/V disku, disk téměř plný, disk plný do 48 h, inody, swap, abnormální zátěž, hostitel nehlásí, vyžadován restart |
| Služby | selhala jednotka systemd, zastavená služba Windows, zastavený démon launchd, selhal program Supervisoru |
| Zabezpečení | certifikát před vypršením, čekající bezpečnostní aktualizace, útok hrubou silou na SSH, SSH nedostupné, zastavený démon Wazuh, odpojení agenti Wazuh, mlčící Suricata, pakety zahozené Suricatou, výstrahy Suricaty se závažností 1 |
| Aplikace | chyby HTTP 5xx, latence p95, nová chyba aplikace |
| Databáze, Fronty zpráv, Vyhledávání | PostgreSQL, MySQL, Redis, Memcached, MongoDB, RabbitMQ, OpenSearch, PgBouncer, ProxySQL, ClickHouse, CouchDB, Couchbase |
| Web | PHP-FPM (fronta naslouchání, dosažen limit procesů), Varnish (nemocný backend, zahozené relace), Squid, Lighttpd, Gunicorn |
| Úložiště | ZooKeeper, zdraví clusteru Ceph, téměř plný pool Ceph, Btrfs degradovaný nebo bez nepřiděleného místa, zaseknuté připojení NFS, zastavený server NFS, opakované přenosy NFS |
| Adresáře a identita, DNS | OpenLDAP, Keycloak, PowerDNS a jeho Recursor (zranitelná verze, SERVFAIL) |
| Repozitáře a registry, Záznamy | Nexus (jen pro čtení, zdraví), Harbor (komponenta nefunguje, disk), Fluentd (plný buffer, zablokovaný výstup) |
| Síť | rozhraní nefunguje, zařízení nedostupné |
| Pošta | fronta Postfixu |
| Syntetické testy | syntetický test selhává |
| Kubernetes, Cloud, Virtualizace | clustery, uzly, AWS, Azure, Google Cloud, OVHcloud, Scaleway, vSphere, Proxmox, Hyper-V, KVM |
| Obecný sběr | cíl OpenMetrics nedostupný, dosažen strop řad, výstraha pluginu, selhává příjem syslogu, mlčící zařízení syslog, zahozené řádky syslogu, závažné chyby přijaté přes syslog |
| AI a GPU | Ollama, vLLM, LiteLLM, TGI, llama.cpp: nedostupné, fronta, latence; GPU NVIDIA příliš horká, nasycená, plná paměť, vadná |

Nový prostor dostane šest monitorů z katalogu, propojených s e-mailovým kanálem na adresu účtu: hostitel nehlásí, disk téměř plný, paměť nasycená, selhala jednotka systemd, zastavená služba Windows, certifikát před vypršením.
