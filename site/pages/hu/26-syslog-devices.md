---
id: syslog-devices
path: /hu/docs/syslog-devices/
title: Hálózati és biztonsági eszközök (syslog)
nav: Eszközök (syslog)
section: Integrációk
order: 26
updated: 2026-11-20
description: Küldd egy tűzfal vagy router syslogját (Fortinet, Stormshield, pfSense, OPNsense, Palo Alto, Cisco ASA, SonicWall, WatchGuard, Check Point, MikroTik, Ubiquiti) egy HYPHA-ügynöknek, és olvasd a tiltásokat, fenyegetéseket, adminisztrátori bejelentkezéseket és VPN-eseményeket.
lead: Az eszköz a naplóit a hálózatodon lévő ügynöknek küldi; a szerver a gyártó modelljével felbontja őket, és minden eszközre közös attribútumokat származtat.
---
## Hogyan működik

1. Az eszköz elküldi a syslogját (UDP vagy TCP) a hálózatán lévő HYPHA-ügynöknek.
2. Az ügynök fogadja, dekódolja a syslog-fejlécet, és a `parsers` szabálya alapján rögzíti, melyik értelmezési modell érvényes (`syslog.parser` attribútum).
3. A szerver ezzel a modellel bontja fel az üzenetet: tűzfalművelet, címek és portok, protokoll, szabály, felhasználó, interfész, az eszköz saját súlyossága, eseménytípus.

> **Mintákon tesztelve, nem az eszközökön.** Minden modellt a gyártó nyilvános dokumentációjából vett sorokkal ellenőriztünk (vagy ha a gyártó nem közöl ilyet, egy nyilvános integrációs útmutatóból vagy a dokumentált formátumból), UDP-n és TCP-n küldve egy tesztügynöknek. Ezen eszközök egyikét sem csatlakoztattuk ténylegesen. Az a sor, amelyet a modell nem ismer fel, a teljes szövegét megtartja az üzenetben, attribútum hozzáadása nélkül.

## Kapcsold be a fogadást egy ügynökben

A syslog-fogadás alapértelmezés szerint ki van kapcsolva. Add hozzá a `conf.d/40-syslog.yaml` fájlt ahhoz az ügynökhöz, amely a naplókat fogadja:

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

- Az 1024 feletti port (itt 5514) nem kíván plusz jogot az ügynöktől; a 80-as portot a rendszer elutasítja.
- Az ügynök soha nem nyúl tűzfalhoz: a portot a gazdagépen csak a küldő eszközöknek nyisd meg.
- A `match` egy cím, egy CIDR-hálózat, vagy egy minta (`*`, `?`) a syslog-fejléc gazdagépnevére (egyébként a címre). Az első egyező szabály nyer.
- A `rate_limit` (alapértelmezés szerint 2000 sor/s) és a `max_connections` (64) korlátozza a fogadást; az eldobott sorokat a `syslog.dropped` számolja.
- Ellenőrizd a `sudo hypha-agent check-config` paranccsal, majd indítsd újra az ügynököt.

## Modellek

| Eszköz | `parser` | Fogadott formátum | A tesztekben használt minták |
|---|---|---|---|
| Fortinet FortiGate (FortiOS) | `fortinet` | key=value (`date=… logid=…`) | gyártó: mintanaplók naplótípusonként (FortiOS 7.0) és a Fortinet Community |
| Stormshield SNS | `stormshield` | WELF key=value (`id=firewall …`) | gyártó (riasztás), FortiSIEM (szűrő) |
| pfSense | `pfsense` | `filterlog` CSV | gyártó (a tűzfalnapló megtekintéséről szóló oldal); Netgate-nyelvtan |
| OPNsense | `opnsense` | `filterlog` CSV (ugyanaz a formátum) | a Netgate-nyelvtanra építve |
| Palo Alto Networks (PAN-OS) | `paloalto` | CSV TRAFFIC, THREAT, SYSTEM, CONFIG, GLOBALPROTECT | a PAN-OS 10.2 mezősorrendjére építve |
| Cisco ASA és FTD | `cisco-asa` | `%ASA-n-nnnnnn: …` | gyártó (Cisco Security Center); az üzenetkalauz sablonjai |
| SonicWall (SonicOS) | `sonicwall` | key=value (`id=firewall … m=… msg=…`) | FortiSIEM, IBM/Juniper JSA |
| WatchGuard Firebox | `watchguard` | `msg_id="…"`, majd `Allow` vagy `Deny …` | gyártó (a Fireware 12.12 naplókatalógusa); Graylog |
| Check Point | `checkpoint` | Log Exporter: syslog `[key:"value"; …]`, CEF, LEEF | a Log Exporter útmutató formátumára építve |
| MikroTik RouterOS | `mikrotik` | `topics message` (`firewall,info input: …`) | gyártó (a RouterOS Log oldala) |
| Ubiquiti UniFi és EdgeOS | `ubiquiti` | kernelnaplók (`[RULE] IN=… SRC=…`), UniFi Network CEF | Graylog (a gyártó oldala elutasítja az automatikus olvasást) |

A `kv` modell (1. hullám) bármely más eszközhöz továbbra is használható, amely `key=value` párokat ír: minden kulcs attribútummá válik, normalizálás nélkül.

## Előállított attribútumok

Minden modellnél ugyanazok, ha az eszköz megadja őket:

| Attribútum | Értékek |
|---|---|
| `evt.category` | `traffic`, `threat`, `vpn`, `admin`, `system` |
| `evt.name` | a gyártó eseménynevei (altípus, üzenetszám, `admin_login`…) |
| `evt.outcome` | `success`, `failure` (bejelentkezések, VPN) |
| `fw.action` | `allow`, `deny` |
| `fw.rule` | a szabály, szabályzat vagy hozzáférési lista neve vagy száma |
| `network.source.ip`, `network.source.port` | a folyam forrása |
| `network.destination.ip`, `network.destination.port` | a folyam célja |
| `network.protocol`, `network.interface.in`, `network.interface.out` | protokoll és interfészek |
| `usr.name` | felhasználó vagy adminisztrátor |
| `threat.name`, `threat.type` | szignatúra, vírus, fenyegetéstípus |
| `vpn.tunnel`, `vpn.peer`, `vpn.status` | alagút, távoli végpont, `up` vagy `down` |
| `device.vendor`, `device.product`, `device.name`, `device.severity` | az eszköz és az általa jelentett súlyosság |

A gyártó nyers mezői a saját előtagja alatt maradnak (`fortinet.*`, `stormshield.*`, `filterlog.*`, `paloalto.*`, `cisco.asa.*`, `sonicwall.*`, `watchguard.*`, `checkpoint.*`, `mikrotik.*`, `ubiquiti.*`). A `network.client.ip` továbbra is a küldő eszköz címe.

A sor állapotát a rendszer csak emeli, soha nem csökkenti: fenyegetés → `warning` (`error`, ha az eszköz magasra vagy kritikusra értékeli); sikertelen adminisztrátori bejelentkezés, VPN-hiba, leesett alagút → `warning`.

Keresési példák: `source:syslog @fw.action:deny`, `@evt.category:threat`, `@evt.category:admin @evt.outcome:failure`, `@syslog.parser:cisco-asa @vpn.status:down`.

## A küldés beállítása az eszközön

Cseréld a `192.0.2.50` címet az ügynök címére, az `5514` portot pedig az ügynök portjára. A menük verziónként változnak: nézd meg a saját verziód dokumentációját.

- **Fortinet**: `config log syslogd setting`, `set status enable`, `set server "192.0.2.50"`, `set port 5514`, `set mode udp` (vagy `reliable` a TCP-hez), `set format default`; majd kapcsold be a naplózást a kívánt szabályzatokon.
- **Stormshield**: *Logs - Syslog - IPFIX* modul, *Syslog* lap: egy profil az ügynök felé (UDP vagy TCP, port, RFC 5424 formátum), bejelölt naplócsaládok (szűrés, riasztások, VPN, adminisztráció).
- **pfSense**: *Status > System Logs > Settings*, *Enable Remote Logging*, szerver `192.0.2.50:5514`, tartalom: *Firewall Events* és *System Events*. A pfSense csak UDP-n küld.
- **OPNsense**: *System > Settings > Logging*, a távoli célok lap: UDP vagy TCP átvitel, `filter` (filterlog) és `audit` alkalmazások, port.
- **Palo Alto**: *Device > Server Profiles > Syslog* (szerver, UDP vagy TCP, port, BSD vagy IETF formátum), majd egy *Log Forwarding* profil a szabályokon (forgalom, fenyegetések) és a *Device > Log Settings* (rendszer, konfiguráció, GlobalProtect). A modell az alapértelmezett CSV-formátumot várja.
- **Cisco ASA**: `logging enable`, `logging timestamp`, `logging trap informational`, `logging host inside 192.0.2.50 udp/5514` (vagy `tcp/5514`; TCP-nél add hozzá a `logging permit-hostdown` parancsot, különben az ASA blokkolja a forgalmat, ha a syslog-szerver nem válaszol többé).
- **SonicWall**: *Device > Log > Syslog*, add hozzá a szervert (cím, port), *Default* formátum.
- **WatchGuard**: *System > Logging*, *Syslog Server* lap: cím, port, *Syslog* formátum.
- **Check Point**: a naplószerveren `cp_log_export add name hypha target-server 192.0.2.50 target-port 5514 protocol udp format syslog`, majd `cp_log_export restart name hypha`.
- **MikroTik**: `/system logging action add name=hypha target=remote remote=192.0.2.50 remote-port=5514`, majd `/system logging add topics=firewall action=hypha`, `/system logging add topics=account action=hypha`, `/system logging add topics=critical action=hypha`. A RouterOS nem mondja meg, mit tett egy naplózó szabály: a drop szabályokon állítsd be a `log=yes log-prefix="drop"` értéket, hogy az `fw.action` `deny` legyen.
- **Ubiquiti**: UniFi Network 9 és újabb, *Settings > Control Plane > Integrations > Activity Logging*, SIEM-szerver (CEF); a kívánt tűzfalszabályokon bekapcsolt naplózás. EdgeOS: `set system syslog host 192.0.2.50:5514 facility all level info` és `log enable` a szabályokon.

## Kész monitorok és irányítópultok

A [monitorkatalógus](/hu/docs/monitors/) *Hálózati és biztonsági eszközök* családja, mindegyik küldő eszköz szerint csoportosítva, és opcionálisan egyetlen modellre korlátozva (`parser` változó):

- **Tűzfaltiltások csúcsa** (`fw.action:deny`, 5 perc);
- **Egy eszköz által észlelt fenyegetések** (`evt.category:threat`);
- **Sikertelen adminisztrátori bejelentkezések egy eszközön** (10 perc);
- **Leesett VPN-alagút** (`vpn.status:down`) és **Ismétlődő VPN-hibák** (15 perc).

Magának a fogadásnak is megvannak a saját monitorai: *Hibázó syslog-fogadás*, *Elnémult syslog-eszköz*, *Eldobott syslog-sorok*.

Az irányítópult-katalógus modellenként egy irányítópultot kínál (*Fortinet FortiGate (syslog)*, *Cisco ASA et FTD (syslog)*…): eszközönként fogadott sorok, eldobott sorok, majd tiltott forgalom, fenyegetések, adminisztráció, VPN és hibák, ügynök és eszköz szerint szűrhetően.

## Mit teszteltünk

Egy tesztgépen egy ügynök jogosultság nélküli porton, előbb UDP-n, majd TCP-n fogadta a tizenegy modell minden mintasorát, minden modellt a saját címéről küldve; az értelmezett attribútumokat a HYPHA-ban olvastuk vissza. A mintasorok és forrásaik a `server/tests/test_equipements.py` fájlban vannak. Nem teszteltük: a valódi eszközök viselkedését (verziófüggő formátumok, hiányzó mezők, mennyiségek), valamint azokat az adminisztrátori és VPN-üzeneteket, amelyeket a gyártók nem közölnek mintaként (Stormshield, SonicWall, Check Point, UniFi). Ha az eszközöd egyik naplóját nem ismeri fel a rendszer, a sor megtartja a teljes szövegét: küldj nekünk egy anonimizált mintát.
