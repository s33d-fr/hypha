---
id: syslog-devices
path: /cs/docs/syslog-devices/
title: Síťová a bezpečnostní zařízení (syslog)
nav: Zařízení (syslog)
section: Integrace
order: 26
updated: 2026-11-20
description: "Posílejte syslog firewallu nebo routeru (Fortinet, Stormshield, pfSense, OPNsense, Palo Alto, Cisco ASA, SonicWall, WatchGuard, Check Point, MikroTik, Ubiquiti) agentovi HYPHA a čtěte zamítnutí, hrozby, přihlášení správců a události VPN."
lead: Zařízení posílá své záznamy agentovi ve vaší síti; server je rozdělí podle modelu výrobce a odvodí atributy společné všem zařízením.
---
## Jak to funguje

1. Zařízení posílá svůj syslog (UDP nebo TCP) agentovi HYPHA ve své síti.
2. Agent jej přijme, dekóduje hlavičku syslogu a podle svého pravidla `parsers` zaznamená, který model zpracování platí (atribut `syslog.parser`).
3. Server zprávu podle tohoto modelu rozdělí: akce firewallu, adresy a porty, protokol, pravidlo, uživatel, rozhraní, vlastní závažnost zařízení, typ události.

> **Testováno na vzorcích, nikoli na zařízeních.** Každý model byl ověřen na řádcích převzatých z veřejné dokumentace výrobce (nebo, pokud výrobce žádnou nezveřejňuje, z veřejného návodu k integraci či z dokumentovaného formátu) a odeslaných přes UDP a TCP testovacímu agentovi. Žádné z těchto zařízení nebylo skutečně připojeno. Řádek, který model nerozpozná, si ponechá celý svůj text ve zprávě, bez přidaného atributu.

## Zapnutí příjmu v agentovi

Příjem syslogu je ve výchozím stavu vypnutý. Přidejte soubor `conf.d/40-syslog.yaml` agentovi, který bude záznamy přijímat:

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

- Port nad 1024 (zde 5514) nevyžaduje pro agenta žádná zvláštní oprávnění; port 80 je odmítnut.
- Agent se firewallu nikdy nedotýká: port na hostiteli otevřete jen pro odesílající zařízení.
- `match` je adresa, síť CIDR nebo vzor (`*`, `?`) na názvu hostitele v hlavičce syslogu (jinak na adrese). Platí první odpovídající pravidlo.
- `rate_limit` (ve výchozím stavu 2 000 řádků/s) a `max_connections` (64) příjem omezují; zahozené řádky se počítají v `syslog.dropped`.
- Ověřte příkazem `sudo hypha-agent check-config` a poté agenta restartujte.

## Modely

| Zařízení | `parser` | Přijímaný formát | Vzorky použité v testech |
|---|---|---|---|
| Fortinet FortiGate (FortiOS) | `fortinet` | key=value (`date=… logid=…`) | výrobce: „Sample logs by log type“ (FortiOS 7.0) a Fortinet Community |
| Stormshield SNS | `stormshield` | WELF key=value (`id=firewall …`) | výrobce (alarm), FortiSIEM (filtr) |
| pfSense | `pfsense` | CSV `filterlog` | výrobce (kapitola o zobrazení záznamu firewallu); gramatika Netgate |
| OPNsense | `opnsense` | CSV `filterlog` (stejný formát) | postaveno na gramatice Netgate |
| Palo Alto Networks (PAN-OS) | `paloalto` | CSV TRAFFIC, THREAT, SYSTEM, CONFIG, GLOBALPROTECT | postaveno na pořadí polí PAN-OS 10.2 |
| Cisco ASA a FTD | `cisco-asa` | `%ASA-n-nnnnnn: …` | výrobce (Cisco Security Center); šablony z příručky zpráv |
| SonicWall (SonicOS) | `sonicwall` | key=value (`id=firewall … m=… msg=…`) | FortiSIEM, IBM/Juniper JSA |
| WatchGuard Firebox | `watchguard` | `msg_id="…"` a poté `Allow` nebo `Deny …` | výrobce (katalog záznamů Fireware 12.12); Graylog |
| Check Point | `checkpoint` | Log Exporter: syslog `[key:"value"; …]`, CEF, LEEF | postaveno na formátu z příručky Log Exporter |
| MikroTik RouterOS | `mikrotik` | `topics message` (`firewall,info input: …`) | výrobce (stránka „Log“ v RouterOS) |
| Ubiquiti UniFi a EdgeOS | `ubiquiti` | záznamy jádra (`[RULE] IN=… SRC=…`), UniFi Network CEF | Graylog (web výrobce automatizované čtení odmítá) |

Model `kv` (první vlna) zůstává k dispozici pro každé další zařízení, které zapisuje dvojice `key=value`: každý klíč se stane atributem, bez normalizace.

## Vytvářené atributy

Stejné pro všechny modely, pokud je zařízení poskytuje:

| Atribut | Hodnoty |
|---|---|
| `evt.category` | `traffic`, `threat`, `vpn`, `admin`, `system` |
| `evt.name` | název události podle výrobce (podtyp, číslo zprávy, `admin_login`…) |
| `evt.outcome` | `success`, `failure` (přihlášení, VPN) |
| `fw.action` | `allow`, `deny` |
| `fw.rule` | název nebo číslo pravidla, politiky či přístupového seznamu |
| `network.source.ip`, `network.source.port` | zdroj toku |
| `network.destination.ip`, `network.destination.port` | cíl toku |
| `network.protocol`, `network.interface.in`, `network.interface.out` | protokol a rozhraní |
| `usr.name` | uživatel nebo správce |
| `threat.name`, `threat.type` | signatura, virus, typ hrozby |
| `vpn.tunnel`, `vpn.peer`, `vpn.status` | tunel, vzdálená strana, `up` nebo `down` |
| `device.vendor`, `device.product`, `device.name`, `device.severity` | zařízení a závažnost, kterou hlásí |

Nezpracovaná pole výrobce zůstávají pod jeho předponou (`fortinet.*`, `stormshield.*`, `filterlog.*`, `paloalto.*`, `cisco.asa.*`, `sonicwall.*`, `watchguard.*`, `checkpoint.*`, `mikrotik.*`, `ubiquiti.*`). `network.client.ip` zůstává adresou odesílajícího zařízení.

Stav řádku se pouze zvyšuje, nikdy nesnižuje: hrozba → `warning` (`error`, pokud ji zařízení hodnotí jako vysokou nebo kritickou); neúspěšné přihlášení správce, selhání VPN, tunel nefunguje → `warning`.

Příklady vyhledávání: `source:syslog @fw.action:deny`, `@evt.category:threat`, `@evt.category:admin @evt.outcome:failure`, `@syslog.parser:cisco-asa @vpn.status:down`.

## Nastavení odesílání na zařízení

Nahraďte `192.0.2.50` adresou agenta a `5514` jeho portem. Nabídky se mezi verzemi mění: ověřte si dokumentaci své verze.

- **Fortinet**: `config log syslogd setting`, `set status enable`, `set server "192.0.2.50"`, `set port 5514`, `set mode udp` (nebo `reliable` pro TCP), `set format default`; poté zapněte záznamy u požadovaných politik.
- **Stormshield**: modul *Logs - Syslog - IPFIX*, karta *Syslog*: profil směřující na agenta (UDP nebo TCP, port, formát RFC 5424), zaškrtnuté rodiny záznamů (filtrování, alarmy, VPN, správa).
- **pfSense**: *Status > System Logs > Settings*, *Enable Remote Logging*, server `192.0.2.50:5514`, obsah *Firewall Events* a *System Events*. pfSense odesílá pouze přes UDP.
- **OPNsense**: *System > Settings > Logging*, karta vzdálených cílů: přenos UDP nebo TCP, aplikace `filter` (filterlog) a `audit`, port.
- **Palo Alto**: *Device > Server Profiles > Syslog* (server, UDP nebo TCP, port, formát BSD nebo IETF), poté profil *Log Forwarding* u pravidel (provoz, hrozby) a *Device > Log Settings* (systém, konfigurace, GlobalProtect). Výchozí formát CSV je to, co model očekává.
- **Cisco ASA**: `logging enable`, `logging timestamp`, `logging trap informational`, `logging host inside 192.0.2.50 udp/5514` (nebo `tcp/5514`; u TCP přidejte `logging permit-hostdown`, jinak ASA blokuje provoz, když server syslog přestane odpovídat).
- **SonicWall**: *Device > Log > Syslog*, přidejte server (adresa, port), formát *Default*.
- **WatchGuard**: *System > Logging*, karta *Syslog Server*: adresa, port, formát *Syslog*.
- **Check Point**: na serveru záznamů `cp_log_export add name hypha target-server 192.0.2.50 target-port 5514 protocol udp format syslog`, poté `cp_log_export restart name hypha`.
- **MikroTik**: `/system logging action add name=hypha target=remote remote=192.0.2.50 remote-port=5514`, poté `/system logging add topics=firewall action=hypha`, `/system logging add topics=account action=hypha`, `/system logging add topics=critical action=hypha`. RouterOS neříká, co pravidlo provedlo: nastavte `log=yes log-prefix="drop"` u pravidel drop, aby `fw.action` mělo hodnotu `deny`.
- **Ubiquiti**: UniFi Network 9 a novější, *Settings > Control Plane > Integrations > Activity Logging*, server SIEM (CEF); záznamy zapnuté u požadovaných pravidel firewallu. EdgeOS: `set system syslog host 192.0.2.50:5514 facility all level info` a `log enable` u pravidel.

## Hotové monitory a řídicí panely

Rodina *Síťová a bezpečnostní zařízení* v [katalogu monitorů](/cs/docs/monitors/), každý seskupený podle odesílajícího zařízení a volitelně omezený na jeden model (proměnná `parser`):

- **Nárůst zamítnutí firewallu** (`fw.action:deny`, 5 minut);
- **Hrozby zjištěné zařízením** (`evt.category:threat`);
- **Neúspěšná přihlášení správců na zařízení** (10 minut);
- **Tunel VPN nefunguje** (`vpn.status:down`) a **Opakovaná selhání VPN** (15 minut).

Samotný příjem má své vlastní: *Příjem syslogu selhává*, *Mlčící zařízení syslog*, *Zahozené řádky syslogu*.

Katalog řídicích panelů nabízí jeden panel na model (*Fortinet FortiGate (syslog)*, *Cisco ASA et FTD (syslog)*…): řádky přijaté podle zařízení, zahozené řádky, poté zamítnutý provoz, hrozby, správa, VPN a chyby, filtrovatelné podle agenta a zařízení.

## Co bylo testováno

Na testovacím počítači agent přijal na neprivilegovaném portu, nejprve přes UDP a poté TCP, každý vzorový řádek všech jedenácti modelů, přičemž každý model byl odeslán z vlastní adresy; zpracované atributy byly zpětně přečteny v HYPHA. Vzorové řádky a jejich zdroje jsou v `server/tests/test_equipements.py`. Netestováno: chování skutečných zařízení (formáty závislé na verzi, chybějící pole, objemy) a zprávy o správě a VPN, které výrobci nezveřejňují jako vzorky (Stormshield, SonicWall, Check Point, UniFi). Pokud záznam z vašeho zařízení není rozpoznán, řádek si ponechá celý svůj text: pošlete nám anonymizovaný vzorek.
