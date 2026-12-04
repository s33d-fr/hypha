---
id: syslog-devices
path: /sk/docs/syslog-devices/
title: Sieťové a bezpečnostné zariadenia (syslog)
nav: Zariadenia (syslog)
section: Integrácie
order: 26
updated: 2026-11-20
description: "Posielajte syslog firewallu alebo routera (Fortinet, Stormshield, pfSense, OPNsense, Palo Alto, Cisco ASA, SonicWall, WatchGuard, Check Point, MikroTik, Ubiquiti) agentovi HYPHA a čítajte zamietnutia, hrozby, prihlásenia správcov a udalosti VPN."
lead: Zariadenie posiela svoje záznamy agentovi vo vašej sieti; server ich rozdelí podľa modelu výrobcu a odvodí atribúty spoločné všetkým zariadeniam.
---
## Ako to funguje

1. Zariadenie posiela svoj syslog (UDP alebo TCP) agentovi HYPHA vo svojej sieti.
2. Agent ho prijme, dekóduje hlavičku syslogu a podľa svojho pravidla `parsers` zaznamená, ktorý model spracovania platí (atribút `syslog.parser`).
3. Server správu podľa tohto modelu rozdelí: akcia firewallu, adresy a porty, protokol, pravidlo, používateľ, rozhranie, vlastná závažnosť zariadenia, typ udalosti.

> **Testované na vzorkách, nie na zariadeniach.** Každý model bol overený na riadkoch prevzatých z verejnej dokumentácie výrobcu (alebo, ak výrobca žiadnu nezverejňuje, z verejného návodu na integráciu či z dokumentovaného formátu) a odoslaných cez UDP a TCP testovaciemu agentovi. Žiadne z týchto zariadení nebolo skutočne pripojené. Riadok, ktorý model nerozpozná, si ponechá celý svoj text v správe, bez pridaného atribútu.

## Zapnutie príjmu v agentovi

Príjem syslogu je predvolene vypnutý. Pridajte súbor `conf.d/40-syslog.yaml` agentovi, ktorý bude záznamy prijímať:

```yaml
syslog:
  enabled: true
  udp: "0.0.0.0:5514"          # address:port; empty = no UDP
  tcp: "0.0.0.0:5514"          # newline-terminated or length-prefixed frames
  allowed_sources: ["192.0.2.0/24"]   # only these senders (empty = all)
  parsers:
    - {match: 192.0.2.1, parser: fortinet}        # sender address
    - {match: 192.0.2.16/29, parser: cisco-asa}   # CIDR network
    - {match: "pfsense*", parser: pfsense}         # pattern on the header's host name
  tags: {site: hq}
```

- Port nad 1024 (tu 5514) nevyžaduje pre agenta žiadne osobitné oprávnenia; port 80 je odmietnutý.
- Agent sa firewallu nikdy nedotýka: port na hostiteľovi otvorte len pre odosielajúce zariadenia.
- `match` je adresa, sieť CIDR alebo vzor (`*`, `?`) na názve hostiteľa v hlavičke syslogu (inak na adrese). Platí prvé zodpovedajúce pravidlo.
- `rate_limit` (predvolene 2 000 riadkov/s) a `max_connections` (64) príjem obmedzujú; zahodené riadky sa počítajú v `syslog.dropped`.
- Overte príkazom `sudo hypha-agent check-config` a potom agenta reštartujte.

## Modely

| Zariadenie | `parser` | Prijímaný formát | Vzorky použité v testoch |
|---|---|---|---|
| Fortinet FortiGate (FortiOS) | `fortinet` | key=value (`date=… logid=…`) | výrobca: „Sample logs by log type“ (FortiOS 7.0) a Fortinet Community |
| Stormshield SNS | `stormshield` | WELF key=value (`id=firewall …`) | výrobca (alarm), FortiSIEM (filter) |
| pfSense | `pfsense` | CSV `filterlog` | výrobca (kapitola o zobrazení záznamu firewallu); gramatika Netgate |
| OPNsense | `opnsense` | CSV `filterlog` (rovnaký formát) | postavené na gramatike Netgate |
| Palo Alto Networks (PAN-OS) | `paloalto` | CSV TRAFFIC, THREAT, SYSTEM, CONFIG, GLOBALPROTECT | postavené na poradí polí PAN-OS 10.2 |
| Cisco ASA a FTD | `cisco-asa` | `%ASA-n-nnnnnn: …` | výrobca (Cisco Security Center); šablóny z príručky správ |
| SonicWall (SonicOS) | `sonicwall` | key=value (`id=firewall … m=… msg=…`) | FortiSIEM, IBM/Juniper JSA |
| WatchGuard Firebox | `watchguard` | `msg_id="…"` a potom `Allow` alebo `Deny …` | výrobca (katalóg záznamov Fireware 12.12); Graylog |
| Check Point | `checkpoint` | Log Exporter: syslog `[key:"value"; …]`, CEF, LEEF | postavené na formáte z príručky Log Exporter |
| MikroTik RouterOS | `mikrotik` | `topics message` (`firewall,info input: …`) | výrobca (stránka „Log“ v RouterOS) |
| Ubiquiti UniFi a EdgeOS | `ubiquiti` | záznamy jadra (`[RULE] IN=… SRC=…`), UniFi Network CEF | Graylog (web výrobcu automatizované čítanie odmieta) |

Model `kv` (prvá vlna) zostáva k dispozícii pre každé ďalšie zariadenie, ktoré zapisuje dvojice `key=value`: každý kľúč sa stane atribútom, bez normalizácie.

## Vytvárané atribúty

Rovnaké pre všetky modely, ak ich zariadenie poskytuje:

| Atribút | Hodnoty |
|---|---|
| `evt.category` | `traffic`, `threat`, `vpn`, `admin`, `system` |
| `evt.name` | názov udalosti podľa výrobcu (podtyp, číslo správy, `admin_login`…) |
| `evt.outcome` | `success`, `failure` (prihlásenia, VPN) |
| `fw.action` | `allow`, `deny` |
| `fw.rule` | názov alebo číslo pravidla, politiky či prístupového zoznamu |
| `network.source.ip`, `network.source.port` | zdroj toku |
| `network.destination.ip`, `network.destination.port` | cieľ toku |
| `network.protocol`, `network.interface.in`, `network.interface.out` | protokol a rozhrania |
| `usr.name` | používateľ alebo správca |
| `threat.name`, `threat.type` | signatúra, vírus, typ hrozby |
| `vpn.tunnel`, `vpn.peer`, `vpn.status` | tunel, vzdialená strana, `up` alebo `down` |
| `device.vendor`, `device.product`, `device.name`, `device.severity` | zariadenie a závažnosť, ktorú hlási |

Nespracované polia výrobcu zostávajú pod jeho predponou (`fortinet.*`, `stormshield.*`, `filterlog.*`, `paloalto.*`, `cisco.asa.*`, `sonicwall.*`, `watchguard.*`, `checkpoint.*`, `mikrotik.*`, `ubiquiti.*`). `network.client.ip` zostáva adresou odosielajúceho zariadenia.

Stav riadka sa iba zvyšuje, nikdy neznižuje: hrozba → `warning` (`error`, ak ju zariadenie hodnotí ako vysokú alebo kritickú); neúspešné prihlásenie správcu, zlyhanie VPN, tunel nefunguje → `warning`.

Príklady vyhľadávania: `source:syslog @fw.action:deny`, `@evt.category:threat`, `@evt.category:admin @evt.outcome:failure`, `@syslog.parser:cisco-asa @vpn.status:down`.

## Nastavenie odosielania na zariadení

Nahraďte `192.0.2.50` adresou agenta a `5514` jeho portom. Ponuky sa medzi verziami menia: overte si dokumentáciu svojej verzie.

- **Fortinet**: `config log syslogd setting`, `set status enable`, `set server "192.0.2.50"`, `set port 5514`, `set mode udp` (alebo `reliable` pre TCP), `set format default`; potom zapnite záznamy pri požadovaných politikách.
- **Stormshield**: modul *Logs - Syslog - IPFIX*, karta *Syslog*: profil smerujúci na agenta (UDP alebo TCP, port, formát RFC 5424), zaškrtnuté rodiny záznamov (filtrovanie, alarmy, VPN, správa).
- **pfSense**: *Status > System Logs > Settings*, *Enable Remote Logging*, server `192.0.2.50:5514`, obsah *Firewall Events* a *System Events*. pfSense odosiela iba cez UDP.
- **OPNsense**: *System > Settings > Logging*, karta vzdialených cieľov: prenos UDP alebo TCP, aplikácie `filter` (filterlog) a `audit`, port.
- **Palo Alto**: *Device > Server Profiles > Syslog* (server, UDP alebo TCP, port, formát BSD alebo IETF), potom profil *Log Forwarding* pri pravidlách (prevádzka, hrozby) a *Device > Log Settings* (systém, konfigurácia, GlobalProtect). Predvolený formát CSV je to, čo model očakáva.
- **Cisco ASA**: `logging enable`, `logging timestamp`, `logging trap informational`, `logging host inside 192.0.2.50 udp/5514` (alebo `tcp/5514`; pri TCP pridajte `logging permit-hostdown`, inak ASA blokuje prevádzku, keď server syslog prestane odpovedať).
- **SonicWall**: *Device > Log > Syslog*, pridajte server (adresa, port), formát *Default*.
- **WatchGuard**: *System > Logging*, karta *Syslog Server*: adresa, port, formát *Syslog*.
- **Check Point**: na serveri záznamov `cp_log_export add name hypha target-server 192.0.2.50 target-port 5514 protocol udp format syslog`, potom `cp_log_export restart name hypha`.
- **MikroTik**: `/system logging action add name=hypha target=remote remote=192.0.2.50 remote-port=5514`, potom `/system logging add topics=firewall action=hypha`, `/system logging add topics=account action=hypha`, `/system logging add topics=critical action=hypha`. RouterOS nehovorí, čo pravidlo vykonalo: nastavte `log=yes log-prefix="drop"` pri pravidlách drop, aby `fw.action` malo hodnotu `deny`.
- **Ubiquiti**: UniFi Network 9 a novší, *Settings > Control Plane > Integrations > Activity Logging*, server SIEM (CEF); záznamy zapnuté pri požadovaných pravidlách firewallu. EdgeOS: `set system syslog host 192.0.2.50:5514 facility all level info` a `log enable` pri pravidlách.

## Hotové monitory a prístrojové panely

Rodina *Sieťové a bezpečnostné zariadenia* v [katalógu monitorov](/sk/docs/monitors/), každý zoskupený podľa odosielajúceho zariadenia a voliteľne obmedzený na jeden model (premenná `parser`):

- **Nárast zamietnutí firewallu** (`fw.action:deny`, 5 minút);
- **Hrozby zistené zariadením** (`evt.category:threat`);
- **Neúspešné prihlásenia správcov na zariadení** (10 minút);
- **Tunel VPN nefunguje** (`vpn.status:down`) a **Opakované zlyhania VPN** (15 minút).

Samotný príjem má svoje vlastné: *Príjem syslogu zlyháva*, *Mlčiace zariadenie syslog*, *Zahodené riadky syslogu*.

Katalóg prístrojových panelov ponúka jeden panel na model (*Fortinet FortiGate (syslog)*, *Cisco ASA et FTD (syslog)*…): riadky prijaté podľa zariadenia, zahodené riadky, potom zamietnutá prevádzka, hrozby, správa, VPN a chyby, filtrovateľné podľa agenta a zariadenia.

## Čo bolo testované

Na testovacom počítači agent prijal na neprivilegovanom porte, najprv cez UDP a potom TCP, každý vzorový riadok všetkých jedenástich modelov, pričom každý model bol odoslaný z vlastnej adresy; spracované atribúty boli spätne prečítané v HYPHA. Vzorové riadky a ich zdroje sú v `server/tests/test_equipements.py`. Netestované: správanie skutočných zariadení (formáty závislé od verzie, chýbajúce polia, objemy) a správy o správe a VPN, ktoré výrobcovia nezverejňujú ako vzorky (Stormshield, SonicWall, Check Point, UniFi). Ak záznam z vášho zariadenia nie je rozpoznaný, riadok si ponechá celý svoj text: pošlite nám anonymizovanú vzorku.
