---
id: monitors
path: /sl/docs/monitors/
title: Monitorji in predloge
nav: Monitorji
section: Alarmi in ukrepanje
order: 40
updated: 2026-12-04
description: Vrste monitorjev HYPHA (metrika, gostitelj, preverjanje, dnevniki, APM, sintetični, anomalija, napoved, osamelec, sestavljeni, sprememba, dogodek, proces, napake, SLO), njihovi pragovi, možnosti in katalog predlog.
lead: Monitor vsako minuto ovrednoti podatke in spremeni stanje. Začnite s predlogo iz kataloga, teh je več kot 90, ali napišite svojega z živim predogledom.
---
{{video:5-moniteurs}}

## Stanja

| Stanje | Pomen |
|---|---|
| OK | pod pragovi |
| Opozorilo | prag `warning` presežen |
| Alarm | prag `critical` presežen |
| Brez podatkov | v oknu ni podatkov (`no_data_s`) |

Združeni monitor (`by {host}`) ima eno stanje na skupino. Vsaka sprememba stanja se zabeleži, obvesti kanale monitorja in ustvari dogodek.

## Vrste

| Vrsta | Kaj ovrednoti |
|---|---|
| `metric` | poizvedba po metriki v oknu (povprečje, največ, najmanj, vsota, zadnja vrednost) |
| `host` | gostitelj, katerega agent ni nič poslal v določenem zamiku |
| `service_check` | najslabše nedavno stanje preverjanja (`systemd.unit`, `windows.service`, `launchd.job`, `tls.cert.expiry`…) |
| `log` | število vrstic iskanja v oknu, združenih po polju ali atributu |
| `apm` | stopnja napak, zakasnitev p95 ali prepustnost storitve |
| `synthetic` | N zaporednih neuspehov sintetičnega testa |
| `anomaly` | delež točk zunaj običajnih meja (drseče povprečje, ista obdobja zadnjih 7 dni ali sezonski razcep) |
| `forecast` | čas, preden krivulja preseže prag, z robustno regresijo (na primer disk poln v 48 h) |
| `outlier` | skupina, ki odstopa od drugih (mediana absolutnih odklonov) |
| `composite` | logični izraz nad drugimi monitorji: `12 && (13 \|\| !14)` |
| `change` | sprememba poizvedbe v primerjavi z istim oknom prej |
| `event` | število dogodkov iskanja (na primer pasti SNMP) |
| `process` | število procesov z danim imenom na vsakem gostitelju |
| `error_tracking` | nove ali regresirane težave strani Napake |
| `slo` | preostali proračun napak ali hitrost porabe SLO |

Obrazec prikaže živ predogled: skupine, njihovo stanje, graf in glede na vrsto meje anomalije ali napoved.

## Pragovi in možnosti

- `critical` in `warning`, z neobveznim pragom okrevanja (`critical_recovery`, `warning_recovery`), da se prepreči nihanje okoli vrednosti.
- **Prioriteta** od P1 (kritično) do P5 (informacija).
- **Zaporedna ovrednotenja** pred alarmiranjem in pred vrnitvijo na OK.
- **Zamik ovrednotenja** za pozne podatke.
- **Odvisnost od gostitelja** (privzeto vklopljena): ko gostitelj preneha odgovarjati, se drugi alarmi tega gostitelja zadržijo in ne obveščajo. Monitor je lahko odvisen tudi od drugih monitorjev.
- **Nihanje**: po več kot 5 spremembah v 30 minutah eno samo obvestilo „nestabilno“, nato tišina, dokler se stvari ne umirijo.
- **Ponovno obveščanje**, dokler alarm traja, in **stopnjevanja** na druge kanale po zamiku brez potrditve.
- **Utišanje** do datuma ali za nedoločen čas.

## Sporočilo

Sporočilo obvestila sprejema spremenljivke in pogojne bloke:

```text
{{#is_alert}}{{name}} on {{host}}: {{value}} (threshold {{threshold}}).{{/is_alert}}
{{#is_warning}}{{host}} is close to the threshold: {{value}}.{{/is_warning}}
{{#is_recovery}}{{host}}: back to normal after {{duration}}.{{/is_recovery}}
```

Spremenljivke: `{{name}}`, `{{group}}`, `{{host}}`, `{{value}}`, `{{last_value}}`, `{{state}}`, `{{priority}}`, `{{threshold}}`, `{{duration}}`, `{{url}}`, `{{tags.<key>}}` in `{{eta}}` za napoved. Bloki: `is_alert`, `is_warning`, `is_recovery`, `is_nodata`. Omemba `@canal-<id>` doda kanal za to sporočilo.

## Katalog predlog

**Monitorji › Nov monitor › Iz predloge**: več kot 180 predlog po družinah, vsaka s svojimi spremenljivkami (ciljane oznake, pragovi, storitev). Imena in opisi predlog ter monitorji, ki jih ustvarijo, so za zdaj napisani v francoščini; vsak monitor je mogoče preimenovati.

| Družina | Primeri |
|---|---|
| Sistem | CPU ali pomnilnik nasičen, čakanje na V/I diska, disk skoraj poln, disk poln v 48 h, inodi, izmenjava (swap), nenavadna obremenitev, gostitelj ne poroča, potreben ponovni zagon |
| Storitve | enota systemd spodletela, storitev Windows ustavljena, demon launchd ustavljen, program Supervisor spodletel |
| Varnost | certifikat tik pred potekom, čakajoče varnostne posodobitve, napad s surovo silo na SSH, SSH nedosegljiv, demon Wazuh ustavljen, agenti Wazuh prekinjeni, Suricata molči, paketi, ki jih je zavrgla Suricata, alarmi resnosti 1 Suricata |
| Aplikacije | napake HTTP 5xx, zakasnitev p95, nova napaka aplikacije |
| Zbirke podatkov, Čakalne vrste sporočil, Iskanje | PostgreSQL, MySQL, Redis, Memcached, MongoDB, RabbitMQ, OpenSearch, PgBouncer, ProxySQL, ClickHouse, CouchDB, Couchbase |
| Splet | PHP-FPM (čakalna vrsta poslušanja, dosežena omejitev procesov), Varnish (bolno ozadje, zavržene seje), Squid, Lighttpd, Gunicorn |
| Shramba | ZooKeeper, zdravje gruče Ceph, bazen Ceph skoraj poln, Btrfs poslabšan ali brez nedodeljenega prostora, obešena priklopna točka NFS, strežnik NFS ustavljen, ponovna pošiljanja NFS |
| Imenik in identiteta, DNS | OpenLDAP, Keycloak, PowerDNS in njegov Recursor (ranljiva različica, SERVFAIL) |
| Repozitoriji in registri, Dnevniki | Nexus (samo za branje, zdravje), Harbor (komponenta izpadla, disk), Fluentd (medpomnilnik poln, izhod zataknjen) |
| Omrežje | vmesnik izpadel, naprava nedosegljiva |
| Pošta | čakalna vrsta Postfix |
| Sintetični testi | sintetični test odpoveduje |
| Kubernetes, Oblak, Virtualizacija | gruče, vozlišča, AWS, Azure, Google Cloud, OVHcloud, Scaleway, vSphere, Proxmox, Hyper-V, KVM |
| Splošno zbiranje | cilj OpenMetrics nedosegljiv, dosežena omejitev serij, alarmiranje vtičnika, sprejem syslog odpoveduje, naprava syslog molči, zavržene vrstice syslog, hude napake, prejete prek syslog |
| UI in GPU | Ollama, vLLM, LiteLLM, TGI, llama.cpp: nedosegljivi, čakalna vrsta, zakasnitev; grafična kartica NVIDIA pregreta, nasičena, pomnilnik poln, okvarjena |

Nov prostor prejme šest monitorjev iz kataloga, povezanih z e-poštnim kanalom na naslov računa: gostitelj ne poroča, disk skoraj poln, pomnilnik nasičen, enota systemd spodletela, storitev Windows ustavljena, certifikat tik pred potekom.
