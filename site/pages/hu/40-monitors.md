---
id: monitors
path: /hu/docs/monitors/
title: Monitorok és sablonok
nav: Monitorok
section: Riasztás és beavatkozás
order: 40
updated: 2026-12-04
description: "A HYPHA monitortípusai (metrika, gazdagép, ellenőrzés, naplók, APM, szintetikus, anomália, előrejelzés, kiugró érték, összetett, változás, esemény, folyamat, hibák, SLO), küszöbeik, beállításaik és a sablonkatalógus."
lead: Egy monitor percenként kiértékeli az adatokat, és állapotot vált. Indulj egy katalógussablonból, több mint 90 van, vagy írd meg a sajátodat élő előnézettel.
---
{{video:5-moniteurs}}

## Állapotok

| Állapot | Jelentés |
|---|---|
| OK | a küszöbök alatt |
| Figyelmeztetés | a `warning` küszöböt átlépte |
| Riasztás | a `critical` küszöböt átlépte |
| Nincs adat | nincs adat az ablakban (`no_data_s`) |

A csoportosított monitornak (`by {host}`) csoportonként egy állapota van. Minden állapotváltozás rögzítésre kerül, értesíti a monitor csatornáit, és eseményt hoz létre.

## Típusok

| Típus | Mit értékel ki |
|---|---|
| `metric` | egy metrikalekérdezés egy ablakon (átlag, maximum, minimum, összeg, utolsó érték) |
| `host` | egy gazdagép, amelynek ügynöke a megadott késleltetés óta nem küldött semmit |
| `service_check` | egy ellenőrzés legrosszabb friss állapota (`systemd.unit`, `windows.service`, `launchd.job`, `tls.cert.expiry`…) |
| `log` | egy keresés sorainak száma egy ablakon, mező vagy attribútum szerint csoportosítva |
| `apm` | egy szolgáltatás hibaaránya, p95 késleltetése vagy átbocsátása |
| `synthetic` | egy szintetikus teszt N egymást követő hibája |
| `anomaly` | a szokásos határokon kívül eső pontok hányada (gördülő átlag, az utolsó 7 nap azonos idősávjai, vagy szezonális felbontás) |
| `forecast` | az idő, amíg egy görbe átlép egy küszöböt, robusztus regresszióval (például a lemez 48 órán belül megtelik) |
| `outlier` | a többitől eltérő csoport (medián abszolút eltérés) |
| `composite` | logikai kifejezés más monitorokra: `12 && (13 \|\| !14)` |
| `change` | egy lekérdezés változása ugyanazon ablak korábbi értékéhez képest |
| `event` | egy keresés eseményeinek száma (például SNMP-trapek) |
| `process` | az adott nevű folyamatok száma minden gazdagépen |
| `error_tracking` | a Hibák oldal új vagy visszatérő problémái |
| `slo` | egy SLO hátralévő hibakerete vagy kimerülési sebessége |

Az űrlap élő előnézetet mutat: a csoportokat, az állapotukat, a grafikont, és a típustól függően az anomália határait vagy az előrejelzést.

## Küszöbök és beállítások

- `critical` és `warning`, opcionális visszaállási küszöbbel (`critical_recovery`, `warning_recovery`), hogy elkerüld az egy érték körüli ingadozást.
- **Prioritás** P1-től (kritikus) P5-ig (tájékoztatás).
- **Egymást követő kiértékelések** a riasztás előtt, és az OK-hoz való visszatérés előtt.
- **Kiértékelési késleltetés** a késve érkező adatokhoz.
- **Gazdagép-függőség** (alapértelmezés szerint be van kapcsolva): ha egy gazdagép nem válaszol többé, a gazdagép többi riasztása visszatartásra kerül, és nem értesít. Egy monitor más monitoroktól is függhet.
- **Ingadozás**: 30 percen belül 5 változás fölött egyetlen „instabil” értesítés, majd csend, amíg a helyzet le nem nyugszik.
- **Újraértesítés**, amíg a riasztás tart, és **eszkalációk** más csatornákra egy nyugtázás nélküli késleltetés után.
- **Némítás** egy dátumig, vagy határozatlan ideig.

## Az üzenet

Az értesítési üzenet változókat és feltételes blokkokat fogad:

```text
{{#is_alert}}{{name}} on {{host}}: {{value}} (threshold {{threshold}}).{{/is_alert}}
{{#is_warning}}{{host}} is close to the threshold: {{value}}.{{/is_warning}}
{{#is_recovery}}{{host}}: back to normal after {{duration}}.{{/is_recovery}}
```

Változók: `{{name}}`, `{{group}}`, `{{host}}`, `{{value}}`, `{{last_value}}`, `{{state}}`, `{{priority}}`, `{{threshold}}`, `{{duration}}`, `{{url}}`, `{{tags.<key>}}`, és `{{eta}}` az előrejelzéshez. Blokkok: `is_alert`, `is_warning`, `is_recovery`, `is_nodata`. A `@canal-<id>` említés az adott üzenethez egy csatornát ad hozzá.

## A sablonkatalógus

**Monitorok › Új monitor › Sablonból**: több mint 180 sablon család szerint, mindegyik a saját változóival (célzott címkék, küszöbök, szolgáltatás). A sablonok nevei és leírásai, valamint az általuk létrehozott monitorok egyelőre franciául vannak megírva; bármelyik monitor átnevezhető.

| Család | Példák |
|---|---|
| Rendszer | CPU vagy memória telített, lemez I/O-várakozás, a lemez majdnem megtelt, a lemez 48 órán belül megtelik, inode-ok, swap, szokatlan terhelés, a gazdagép nem jelentkezik, újraindítás szükséges |
| Szolgáltatások | systemd egység hibás, Windows-szolgáltatás leállt, launchd démon leállt, Supervisor-program hibás |
| Biztonság | lejárathoz közeli tanúsítvány, függőben lévő biztonsági frissítések, SSH brute-force támadás, SSH nem elérhető, Wazuh démon leállt, Wazuh ügynökök lecsatlakoztak, Suricata néma, a Suricata által eldobott csomagok, Suricata 1-es súlyosságú riasztásai |
| Alkalmazások | HTTP 5xx hibák, p95 késleltetés, új alkalmazáshiba |
| Adatbázisok, Üzenetsorok, Keresés | PostgreSQL, MySQL, Redis, Memcached, MongoDB, RabbitMQ, OpenSearch, PgBouncer, ProxySQL, ClickHouse, CouchDB, Couchbase |
| Web | PHP-FPM (figyelősor, folyamatplafon elérve), Varnish (beteg backend, eldobott munkamenetek), Squid, Lighttpd, Gunicorn |
| Tárolás | ZooKeeper, a Ceph-fürt állapota, Ceph-készlet majdnem megtelt, Btrfs degradált vagy elfogyott a nem lefoglalt hely, lefagyott NFS-csatolás, NFS-szerver leállt, NFS-újraküldések |
| Címtár és identitás, DNS | OpenLDAP, Keycloak, PowerDNS és Recursorja (sebezhető verzió, SERVFAIL) |
| Tárolók és registryk, Naplók | Nexus (csak olvasható, állapot), Harbor (összetevő leállt, lemez), Fluentd (puffer megtelt, kimenet elakadt) |
| Hálózat | interfész leállt, eszköz nem elérhető |
| Levelezés | Postfix-sor |
| Szintetikus tesztek | szintetikus teszt hibázik |
| Kubernetes, Felhő, Virtualizáció | fürtök, csomópontok, AWS, Azure, Google Cloud, OVHcloud, Scaleway, vSphere, Proxmox, Hyper-V, KVM |
| Általános gyűjtés | OpenMetrics-célpont nem elérhető, adatsorplafon elérve, bővítmény riaszt, a syslog-fogadás hibázik, néma syslog-eszköz, eldobott syslog-sorok, syslogon fogadott súlyos hibák |
| MI és GPU | Ollama, vLLM, LiteLLM, TGI, llama.cpp: nem elérhető, sor, késleltetés; NVIDIA GPU túl forró, telített, megtelt memória, hibás |

Egy új munkaterület hat katalógusmonitort kap, a fiók címére küldő e-mail-csatornához kötve: a gazdagép nem jelentkezik, a lemez majdnem megtelt, a memória telített, systemd egység hibás, Windows-szolgáltatás leállt, lejárathoz közeli tanúsítvány.
