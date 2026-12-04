---
id: syslog-devices
path: /sv/docs/syslog-devices/
title: Nätverks- och säkerhetsenheter (syslog)
nav: Enheter (syslog)
section: Integrationer
order: 26
updated: 2026-11-20
description: Skicka syslog från en brandvägg eller router (Fortinet, Stormshield, pfSense, OPNsense, Palo Alto, Cisco ASA, SonicWall, WatchGuard, Check Point, MikroTik, Ubiquiti) till en HYPHA-agent och läs nekanden, hot, administratörsinloggningar och VPN-händelser.
lead: Enheten skickar sina loggar till en agent i ditt nätverk; servern delar upp dem med tillverkarens modell och härleder attribut som är gemensamma för alla enheter.
---
## Så fungerar det

1. Enheten skickar sin syslog (UDP eller TCP) till en HYPHA-agent i sitt nätverk.
2. Agenten tar emot den, avkodar syslog-huvudet och noterar, utifrån sin regel i `parsers`, vilken tolkningsmodell som gäller (attributet `syslog.parser`).
3. Servern delar upp meddelandet med den modellen: brandväggsåtgärd, adresser och portar, protokoll, regel, användare, gränssnitt, enhetens egen allvarlighetsgrad, händelsetyp.

> **Testad på exempel, inte på enheterna.** Varje modell har kontrollerats mot rader hämtade från tillverkarens offentliga dokumentation (eller, när tillverkaren inte publicerar någon, från en offentlig integrationsguide eller från det dokumenterade formatet), skickade via UDP och TCP till en testagent. Ingen av de här enheterna var faktiskt ansluten. En rad som modellen inte känner igen behåller hela sin text i meddelandet, utan något tillagt attribut.

## Slå på mottagning i en agent

Mottagning av syslog är avstängd som standard. Lägg till en fil `conf.d/40-syslog.yaml` hos agenten som ska ta emot loggarna:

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

- En port över 1024 (här 5514) kräver inga extra rättigheter för agenten; port 80 vägras.
- Agenten rör aldrig en brandvägg: öppna porten på värden bara för de avsändande enheterna.
- `match` är en adress, ett CIDR-nätverk eller ett mönster (`*`, `?`) på värdnamnet i syslog-huvudet (annars adressen). Den första regeln som matchar gäller.
- `rate_limit` (2 000 rader/s som standard) och `max_connections` (64) begränsar mottagningen; bortfallna rader räknas i `syslog.dropped`.
- Kontrollera med `sudo hypha-agent check-config` och starta sedan om agenten.

## Modeller

| Enhet | `parser` | Mottaget format | Exempel som använts i testerna |
|---|---|---|---|
| Fortinet FortiGate (FortiOS) | `fortinet` | key=value (`date=… logid=…`) | tillverkaren: ”Sample logs by log type” (FortiOS 7.0) och Fortinet Community |
| Stormshield SNS | `stormshield` | WELF key=value (`id=firewall …`) | tillverkaren (larm), FortiSIEM (filter) |
| pfSense | `pfsense` | CSV `filterlog` | tillverkaren (avsnittet om brandväggsloggen); Netgates grammatik |
| OPNsense | `opnsense` | CSV `filterlog` (samma format) | byggd på Netgates grammatik |
| Palo Alto Networks (PAN-OS) | `paloalto` | CSV TRAFFIC, THREAT, SYSTEM, CONFIG, GLOBALPROTECT | byggd på fältordningen i PAN-OS 10.2 |
| Cisco ASA och FTD | `cisco-asa` | `%ASA-n-nnnnnn: …` | tillverkaren (Cisco Security Center); mallar i meddelandeguiden |
| SonicWall (SonicOS) | `sonicwall` | key=value (`id=firewall … m=… msg=…`) | FortiSIEM, IBM/Juniper JSA |
| WatchGuard Firebox | `watchguard` | `msg_id="…"` sedan `Allow` eller `Deny …` | tillverkaren (loggkatalogen för Fireware 12.12); Graylog |
| Check Point | `checkpoint` | Log Exporter: syslog `[key:"value"; …]`, CEF, LEEF | byggd på formatet i guiden för Log Exporter |
| MikroTik RouterOS | `mikrotik` | `topics message` (`firewall,info input: …`) | tillverkaren (sidan ”Log” i RouterOS) |
| Ubiquiti UniFi och EdgeOS | `ubiquiti` | kärnloggar (`[RULE] IN=… SRC=…`), UniFi Network CEF | Graylog (tillverkarens webbplats vägrar automatiserad läsning) |

Modellen `kv` (våg 1) finns kvar för alla andra enheter som skriver par av typen `key=value`: varje nyckel blir ett attribut, utan normalisering.

## Attribut som skapas

Desamma för varje modell, när enheten tillhandahåller dem:

| Attribut | Värden |
|---|---|
| `evt.category` | `traffic`, `threat`, `vpn`, `admin`, `system` |
| `evt.name` | tillverkarens händelsenamn (undertyp, meddelandenummer, `admin_login`…) |
| `evt.outcome` | `success`, `failure` (inloggningar, VPN) |
| `fw.action` | `allow`, `deny` |
| `fw.rule` | namn eller nummer på regeln, policyn eller åtkomstlistan |
| `network.source.ip`, `network.source.port` | flödets källa |
| `network.destination.ip`, `network.destination.port` | flödets mål |
| `network.protocol`, `network.interface.in`, `network.interface.out` | protokoll och gränssnitt |
| `usr.name` | användare eller administratör |
| `threat.name`, `threat.type` | signatur, virus, hottyp |
| `vpn.tunnel`, `vpn.peer`, `vpn.status` | tunnel, fjärrpart, `up` eller `down` |
| `device.vendor`, `device.product`, `device.name`, `device.severity` | enheten och den allvarlighetsgrad den rapporterar |

Tillverkarens råa fält finns kvar under dess prefix (`fortinet.*`, `stormshield.*`, `filterlog.*`, `paloalto.*`, `cisco.asa.*`, `sonicwall.*`, `watchguard.*`, `checkpoint.*`, `mikrotik.*`, `ubiquiti.*`). `network.client.ip` förblir adressen till den avsändande enheten.

Radens status höjs, aldrig sänks: hot → `warning` (`error` när enheten bedömer det som högt eller kritiskt); misslyckad administratörsinloggning, VPN-fel, tunnel nere → `warning`.

Sökexempel: `source:syslog @fw.action:deny`, `@evt.category:threat`, `@evt.category:admin @evt.outcome:failure`, `@syslog.parser:cisco-asa @vpn.status:down`.

## Konfigurera sändningen på enheten

Ersätt `192.0.2.50` med agentens adress och `5514` med dess port. Menyerna ändras mellan versioner: se dokumentationen för din version.

- **Fortinet**: `config log syslogd setting`, `set status enable`, `set server "192.0.2.50"`, `set port 5514`, `set mode udp` (eller `reliable` för TCP), `set format default`; aktivera sedan loggning på de policyer du vill ha.
- **Stormshield**: modulen *Logs - Syslog - IPFIX*, fliken *Syslog*: en profil mot agenten (UDP eller TCP, port, format RFC 5424), loggfamiljer ikryssade (filtrering, larm, VPN, administration).
- **pfSense**: *Status > System Logs > Settings*, *Enable Remote Logging*, server `192.0.2.50:5514`, innehåll *Firewall Events* och *System Events*. pfSense skickar bara via UDP.
- **OPNsense**: *System > Settings > Logging*, fliken för fjärrmål: transport UDP eller TCP, applikationerna `filter` (filterlog) och `audit`, port.
- **Palo Alto**: *Device > Server Profiles > Syslog* (server, UDP eller TCP, port, format BSD eller IETF), sedan en profil *Log Forwarding* på reglerna (trafik, hot) och *Device > Log Settings* (system, konfiguration, GlobalProtect). Standardformatet CSV är det modellen förväntar sig.
- **Cisco ASA**: `logging enable`, `logging timestamp`, `logging trap informational`, `logging host inside 192.0.2.50 udp/5514` (eller `tcp/5514`; med TCP lägger du till `logging permit-hostdown`, annars blockerar ASA trafik när syslog-servern slutar svara).
- **SonicWall**: *Device > Log > Syslog*, lägg till servern (adress, port), formatet *Default*.
- **WatchGuard**: *System > Logging*, fliken *Syslog Server*: adress, port, formatet *Syslog*.
- **Check Point**: på loggservern `cp_log_export add name hypha target-server 192.0.2.50 target-port 5514 protocol udp format syslog`, sedan `cp_log_export restart name hypha`.
- **MikroTik**: `/system logging action add name=hypha target=remote remote=192.0.2.50 remote-port=5514`, sedan `/system logging add topics=firewall action=hypha`, `/system logging add topics=account action=hypha`, `/system logging add topics=critical action=hypha`. RouterOS anger inte vad en loggregel gjorde: ange `log=yes log-prefix="drop"` på drop-reglerna så att `fw.action` blir `deny`.
- **Ubiquiti**: UniFi Network 9 och senare, *Settings > Control Plane > Integrations > Activity Logging*, SIEM-server (CEF); loggning påslagen på de brandväggsregler du vill ha. EdgeOS: `set system syslog host 192.0.2.50:5514 facility all level info` och `log enable` på reglerna.

## Färdiga övervakare och instrumentpaneler

Familjen *Nätverks- och säkerhetsenheter* i [övervakarkatalogen](/sv/docs/monitors/), var och en grupperad per avsändande enhet och eventuellt begränsad till en modell (variabeln `parser`):

- **Topp i brandväggens nekanden** (`fw.action:deny`, 5 minuter);
- **Hot som upptäckts av en enhet** (`evt.category:threat`);
- **Misslyckade administratörsinloggningar på en enhet** (10 minuter);
- **VPN-tunnel nere** (`vpn.status:down`) och **Upprepade VPN-fel** (15 minuter).

Själva mottagningen har egna: *Syslog-mottagning misslyckas*, *Tyst syslog-enhet*, *Bortfallna syslog-rader*.

Katalogen över instrumentpaneler erbjuder en instrumentpanel per modell (*Fortinet FortiGate (syslog)*, *Cisco ASA et FTD (syslog)*…): mottagna rader per enhet, bortfallna rader, sedan nekad trafik, hot, administration, VPN och fel, filtrerbara per agent och per enhet.

## Vad som testades

På en testmaskin tog en agent emot på en oprivilegierad port, först över UDP och sedan över TCP, varje exempelrad för de elva modellerna, med varje modell skickad från sin egen adress; de tolkade attributen lästes tillbaka i HYPHA. Exempelraderna och deras källor finns i `server/tests/test_equipements.py`. Inte testat: beteendet hos riktiga enheter (format som skiljer sig mellan versioner, saknade fält, volymer) och de administrations- och VPN-meddelanden som tillverkarna inte publicerar som exempel (Stormshield, SonicWall, Check Point, UniFi). Om en logg från din enhet inte känns igen behåller raden hela sin text: skicka oss ett anonymiserat exempel.
