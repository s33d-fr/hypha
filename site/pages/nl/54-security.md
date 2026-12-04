---
id: security
path: /nl/docs/security/
title: Beveiliging
nav: Beveiliging
section: Beheren
order: 54
updated: 2026-12-02
description: "Beveiligingsmaatregelen van HYPHA: agent zonder open poort, ondertekende updates, connectoren met alleen-leestoegang, herstelacties op een toelatingslijst, gehashte sleutels, maskering, audit, hosting in Frankrijk."
lead: Wat HYPHA doet om te beperken wat een agent, een sleutel of een account kan doen, en waar je gegevens heen gaan.
---
## De agent

- **Standaard geen open poort** op de host: de agent stuurt zijn gegevens via HTTPS en vraagt zelf bij de server om instructies. StatsD en de OTLP-relay luisteren alleen op de loopback; elk ander adres geeft een waarschuwing.
- **Netwerkontvangers, standaard uit**: twee ontvangers openen een poort op elk adres van de host zodra je ze inschakelt. SNMP-traps (`snmp.traps`) luisteren op UDP-poort 162. De ontvangst van syslog (`syslog`) luistert op poort 514 via UDP en TCP. Om ze te beperken stel je een specifiek luisteradres in (`snmp.traps.listen`, `syslog.udp`, `syslog.tcp`), som je de toegestane syslog-afzenders op in `syslog.allowed_sources` en filter je deze poorten op de firewall.
- **Routers en verdediging**: de agent leest de router alleen-lezen en wijzigt er niets aan; van de aangesloten apparaten verlaat alleen hun aantal het netwerk, en elke openstelling van de router wordt doorgegeven met haar poort en het lokale adres waarop ze gericht is. Webtoegangslogboeken worden ter plekke gelezen en nooit verstuurd. Windows-aanmeldingen (4624, 4625), die de agent standaard leest voor de verdediging, blijven op de host, tenzij je het Security-kanaal in de lijst opneemt. Om al geziene apparaten te herkennen, bewaart de agent op de host een gezouten hash van hun MAC-adressen; die hash is niet anoniem en verlaat de host nooit. De verdediging detecteert, maar blokkeert niets. Zie [Routers en verdediging](/nl/docs/boxes-and-defense/).
- **Servercertificaat gecontroleerd**; de controle uitschakelen (`tls_skip_verify`) geeft een waarschuwing.
- **Rechten**: op Linux draait de agent als root om elk logboek en `/proc` te lezen. De systemd-unit beperkt hem: `/usr`, `/boot` en `/etc` alleen-lezen voor hem, `/home` alleen-lezen, privé-`/tmp`, geen rechtenverhoging, schrijven alleen onder `/var/lib/hypha`, plafonds voor CPU en geheugen. Op Windows draait hij als LocalSystem-service.
- **Configuratie**: `hypha.yaml` in modus 600. Geheimen (SNMP, databases, clouds) blijven in de configuratie van de agent en gaan nooit naar de server; `check-config` toont ze gemaskeerd.

## Ondertekende updates

Elke gepubliceerde binary staat in `SHA256SUMS`, ondertekend met **ed25519**. De agent controleert de handtekening met de publieke sleutel die erin is ingebouwd, daarna de som van de binary, en voert hem dan uit om zijn versie en de configuratie te controleren, voordat hij hem installeert. Een ontbrekende of onjuiste handtekening stopt de update. Zie [Serverpark en updates](/nl/docs/fleet/).

De installatie via script controleert de SHA-256-som van de gedownloade binary.

## Connectoren met alleen-leestoegang

Elke connector vraagt de kleinste leesmachtiging die de aanbieder biedt:

| Connector | Gevraagde machtiging |
|---|---|
| AWS | `ec2:DescribeInstances`, `ec2:DescribeInstanceStatus`, `ec2:DescribeVolumes`, `cloudwatch:DescribeAlarms`, `sts:GetCallerIdentity` |
| Azure | rol Reader op het abonnement |
| Google Cloud | `roles/compute.viewer` |
| OVHcloud | “consumer”-sleutel beperkt tot `GET` |
| Scaleway | `InstancesReadOnly`, `ElasticMetalReadOnly` |
| vSphere | rol ReadOnly |
| Proxmox VE | token met de rol PVEAuditor |
| Kubernetes | `get`, `list`, `watch` op nodes, pods, gebeurtenissen, workloads; geen secrets, logboeken of `exec` |
| Databases | `pg_monitor`, `PROCESS` en `REPLICATION CLIENT`, `clusterMonitor`, RabbitMQ-tag `monitoring`; sessies alleen-lezen |
| SNMP | v3-account alleen-lezen, `authPriv` aanbevolen |

## Herstelacties op een toelatingslijst

Acties op afstand staan standaard uit. Als ze aan staan, laten ze alleen benoemde acties door, op de services die de configuratie van de host toestaat, met een weigerlijst (SSH, de agent zelf, systemd). Geen vrije opdracht; een script wordt aangeduid met zijn naam, het pad komt van de host. Een actie moet door een beheerder worden goedgekeurd en vervalt als niemand haar ophaalt. Zie [Uitleggen en herstellen](/nl/docs/explain-and-repair/).

## Accounts, sleutels en registraties

- Vier rollen (lezer, lid, beheerder, eigenaar).
- Sleutels van 40 willekeurige tekens; HYPHA bewaart alleen hun SHA-256-vingerafdruk en toont ze maar één keer. Een ingestiesleutel geeft geen toegang tot de API van de interface.
- Geheimen van meldingskanalen worden nooit meer getoond.
- Een schrijfactie via de interface (sessiecookie) wordt alleen geaccepteerd als ze van het adres van HYPHA komt (`Sec-Fetch-Site`, `Origin` of `Referer`): geen enkele andere site, zelfs geen naburig subdomein, handelt namens jou. Via HTTPS heeft het sessiecookie het voorvoegsel `__Host-`: geen enkele andere site kan het instellen.
- Het [auditlogboek](/nl/docs/accounts-and-roles/#audit-log) bewaart elke schrijfactie, haar auteur en IP-adres 13 maanden.

## Gegevens

- Gehoste dienst: op de eigen infrastructuur van S33D, in Frankrijk. Versleuteling tijdens het transport (HTTPS).
- Uitleg en post-mortems worden geschreven door het model van S33D, op zijn eigen servers: er gaat niets naar een AI-aanbieder.
- [Maskering](/nl/docs/logs/#masking-sensitive-data) verwijdert geheimen voordat ze worden weggeschreven, standaard met de regel `secrets`: logboeken, opdrachtregels van processen, traces, databasequeries, RUM, gebeurtenissen, uitvoer van acties en de context die naar het model gaat. Eigen expressies draaien op een engine met lineaire looptijd (RE2).
- Synthetische tests en webhooks vanuit S33D richten zich alleen op openbare adressen: het interne netwerk van S33D is voor hen gesloten.
- Openbare statuspagina’s en gedeelde dashboards tonen alleen wat je hebt gekozen.
- Zelf hosten: niets verlaat je server.

De verwerking van persoonsgegevens wordt beschreven in het [privacybeleid](/nl/privacy/).

## Een kwetsbaarheid melden

Schrijf naar [contact@s33d.fr](mailto:contact@s33d.fr) met de stappen om haar te reproduceren. Geef ons de tijd om haar te verhelpen voordat je iets openbaar maakt.
