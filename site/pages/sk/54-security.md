---
id: security
path: /sk/docs/security/
title: Bezpečnosť
nav: Bezpečnosť
section: Správa
order: 54
updated: 2026-12-02
description: "Bezpečnostné opatrenia HYPHA: agent bez otvoreného portu, podpísané aktualizácie, konektory len na čítanie, opravy zo schváleného zoznamu, hashované kľúče, maskovanie, audit, hostovanie vo Francúzsku."
lead: Čo HYPHA robí na obmedzenie toho, čo môže agent, kľúč alebo účet, a kam vaše údaje putujú.
---
## Agent

- **Žiadny otvorený port** na hostiteľovi predvolene: agent odosiela údaje cez HTTPS a sám sa na serveri pýta na pokyny. StatsD a prenos OTLP počúvajú len na slučke loopback; akákoľvek iná adresa vyvolá upozornenie.
- **Sieťové prijímače, predvolene vypnuté**: dva prijímače po zapnutí otvoria port na každej adrese hostiteľa. Pasce SNMP (`snmp.traps`) počúvajú na porte UDP 162. Príjem syslogu (`syslog`) počúva na porte 514 cez UDP a TCP. Ak ich chcete zúžiť, nastavte konkrétnu adresu počúvania (`snmp.traps.listen`, `syslog.udp`, `syslog.tcp`), v `syslog.allowed_sources` uveďte povolených odosielateľov syslogu a tieto porty filtrujte na firewalle.
- **Routery a obrana**: agent číta router len na čítanie a nič na ňom nemení; z pripojených zariadení opúšťa sieť len ich počet a každé otvorenie routera sa odosiela s portom a miestnou adresou, na ktorú mieri. Prístupové záznamy webu sa čítajú na mieste a nikdy sa neodosielajú. Prihlásenia vo Windows (4624, 4625), ktoré agent na obranu predvolene číta, zostávajú na hostiteľovi, pokiaľ neuvediete kanál Security. Aby agent rozpoznal už videné zariadenia, uchováva na hostiteľovi solený hash ich adries MAC; tento hash nie je anonymný a nikdy neopúšťa hostiteľa. Obrana detekuje, ale nič neblokuje. Pozrite [Routery a obrana](/sk/docs/boxes-and-defense/).
- **Certifikát servera sa overuje**; vypnutie overovania (`tls_skip_verify`) vyvolá upozornenie.
- **Oprávnenia**: v Linuxe agent beží ako root, aby čítal všetky záznamy a `/proc`. Jednotka systemd ho zabezpečuje: `/usr`, `/boot` a `/etc` sú pre neho len na čítanie, `/home` len na čítanie, súkromný `/tmp`, žiadne zvyšovanie oprávnení, zápisy len pod `/var/lib/hypha`, stropy CPU a pamäte. Vo Windowse beží ako služba LocalSystem.
- **Konfigurácia**: `hypha.yaml` v režime 600. Tajné údaje (SNMP, databázy, cloudy) zostávajú v konfigurácii agenta a nikdy nejdú na server; `check-config` ich zobrazí maskované.

## Podpísané aktualizácie

Každý zverejnený binárny súbor je uvedený v `SHA256SUMS`, podpísanom algoritmom **ed25519**. Agent overí podpis verejným kľúčom, ktorý je v ňom zabudovaný, potom súčet binárneho súboru, a pred inštaláciou ho spustí, aby skontroloval jeho verziu a konfiguráciu. Chýbajúci alebo chybný podpis aktualizáciu zastaví. Pozrite [Flotila a aktualizácie](/sk/docs/fleet/).

Inštalácia skriptom overuje súčet SHA-256 stiahnutého binárneho súboru.

## Konektory len na čítanie

Každý konektor žiada o najmenšie oprávnenie na čítanie, ktoré poskytovateľ ponúka:

| Konektor | Požadované oprávnenie |
|---|---|
| AWS | `ec2:DescribeInstances`, `ec2:DescribeInstanceStatus`, `ec2:DescribeVolumes`, `cloudwatch:DescribeAlarms`, `sts:GetCallerIdentity` |
| Azure | rola Reader na predplatnom |
| Google Cloud | `roles/compute.viewer` |
| OVHcloud | kľúč „consumer“ obmedzený na `GET` |
| Scaleway | `InstancesReadOnly`, `ElasticMetalReadOnly` |
| vSphere | rola ReadOnly |
| Proxmox VE | token s rolou PVEAuditor |
| Kubernetes | `get`, `list`, `watch` na uzloch, podoch, udalostiach, úlohách; žiadne secrets, záznamy ani `exec` |
| Databázy | `pg_monitor`, `PROCESS` a `REPLICATION CLIENT`, `clusterMonitor`, štítok RabbitMQ `monitoring`; relácie len na čítanie |
| SNMP | účet v3 len na čítanie, odporúča sa `authPriv` |

## Opravy zo schváleného zoznamu

Vzdialené akcie sú predvolene vypnuté. Po zapnutí prepúšťajú len pomenované akcie, na službách povolených konfiguráciou hostiteľa, so zoznamom zakázaných (SSH, samotný agent, systemd). Žiadny voľný príkaz; skript je určený svojím názvom, jeho cesta pochádza z hostiteľa. Akciu musí schváliť správca a vyprší, ak ju nikto neprevezme. Pozrite [Vysvetlenie a oprava](/sk/docs/explain-and-repair/).

## Účty, kľúče a záznamy

- Štyri roly (čitateľ, člen, správca, vlastník).
- Kľúče s 40 náhodnými znakmi; HYPHA uchováva len ich odtlačok SHA-256 a zobrazí ich iba raz. Kľúč na príjem údajov neotvára API rozhrania.
- Tajné údaje kanálov oznámení sa už nikdy nezobrazia.
- Zápis vykonaný rozhraním (cookie relácie) sa prijme, len ak pochádza z adresy HYPHA (`Sec-Fetch-Site`, `Origin` alebo `Referer`): žiadny iný web, ani susedná subdoména, nekoná vaším menom. Cez HTTPS má cookie relácie predponu `__Host-`: žiadny iný web ju nemôže nastaviť.
- [Protokol auditu](/sk/docs/accounts-and-roles/#audit-log) uchováva každý zápis, jeho autora a adresu IP 13 mesiacov.

## Údaje

- Hostovaná služba: na vlastnej infraštruktúre S33D vo Francúzsku. Šifrovanie pri prenose (HTTPS).
- Vysvetlenia a postmortemy píše model S33D na vlastných serveroch: nič nejde poskytovateľovi AI.
- [Maskovanie](/sk/docs/logs/#masking-sensitive-data) odstráni tajné údaje skôr, než sa zapíšu, predvolene pravidlom `secrets`: záznamy, príkazové riadky procesov, trasy, databázové dopyty, RUM, udalosti, výstupy akcií a kontext odosielaný modelu. Vlastné výrazy bežia na stroji s lineárnym časom (RE2).
- Syntetické testy a webhooky spúšťané zo S33D mieria len na verejné adresy: interná sieť S33D je im uzavretá.
- Verejné stavové stránky a zdieľané prístrojové panely zverejňujú len to, čo ste zvolili.
- Vlastné hostovanie: nič neopúšťa váš server.

Spracúvanie osobných údajov je opísané v [zásadách ochrany osobných údajov](/sk/privacy/).

## Nahlásenie zraniteľnosti

Napíšte na [contact@s33d.fr](mailto:contact@s33d.fr) a uveďte kroky na jej reprodukovanie. Dajte nám, prosím, čas na opravu pred akýmkoľvek zverejnením.
