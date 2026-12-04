---
id: syslog-devices
path: /nb/docs/syslog-devices/
title: Nettverks- og sikkerhetsenheter (syslog)
nav: Enheter (syslog)
section: Integrasjoner
order: 26
updated: 2026-11-20
description: Send syslog fra en brannmur eller ruter (Fortinet, Stormshield, pfSense, OPNsense, Palo Alto, Cisco ASA, SonicWall, WatchGuard, Check Point, MikroTik, Ubiquiti) til en HYPHA-agent, og les nektelser, trusler, administratorpåloggingar og VPN-hendelser.
lead: Enheten sender loggene sine til en agent på nettverket ditt; serveren deler dem opp med leverandørens modell og utleder attributter som er felles for alle enheter.
---
## Slik fungerer det

1. Enheten sender syslog (UDP eller TCP) til en HYPHA-agent på nettverket sitt.
2. Agenten mottar den, dekoder syslog-hodet og registrerer, ut fra regelen `parsers`, hvilken tolkningsmodell som gjelder (attributtet `syslog.parser`).
3. Serveren deler meldingen opp med den modellen: brannmurhandling, adresser og porter, protokoll, regel, bruker, grensesnitt, enhetens egen alvorlighetsgrad, hendelsestype.

> **Testet på eksempler, ikke på enhetene.** Hver modell ble kontrollert mot linjer hentet fra leverandørens offentlige dokumentasjon (eller, når leverandøren ikke publiserer noen, fra en offentlig integrasjonsveiledning eller fra det dokumenterte formatet), sendt over UDP og TCP til en testagent. Ingen av disse enhetene var faktisk tilkoblet. En linje modellen ikke gjenkjenner, beholder hele teksten sin i meldingen, uten noe tilføyd attributt.

## Slå på mottak i en agent

Syslog-mottak er av som standard. Legg til en fil `conf.d/40-syslog.yaml` i agenten som skal motta loggene:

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

- En port over 1024 (her 5514) krever ingen ekstra rettigheter for agenten; port 80 nektes.
- Agenten rører aldri en brannmur: åpne porten på verten bare for de sendende enhetene.
- `match` er en adresse, et CIDR-nettverk eller et mønster (`*`, `?`) på vertsnavnet i syslog-hodet (ellers adressen). Den første regelen som samsvarer, vinner.
- `rate_limit` (2 000 linjer/s som standard) og `max_connections` (64) begrenser mottaket; forkastede linjer telles i `syslog.dropped`.
- Kontroller med `sudo hypha-agent check-config`, og start deretter agenten på nytt.

## Modeller

| Enhet | `parser` | Format som mottas | Eksempler brukt i testene |
|---|---|---|---|
| Fortinet FortiGate (FortiOS) | `fortinet` | key=value (`date=… logid=…`) | leverandør: «Sample logs by log type» (FortiOS 7.0) og Fortinet Community |
| Stormshield SNS | `stormshield` | WELF key=value (`id=firewall …`) | leverandør (alarm), FortiSIEM (filter) |
| pfSense | `pfsense` | `filterlog` CSV | leverandør (dokumentasjonen om visning av brannmurloggen); Netgate-grammatikk |
| OPNsense | `opnsense` | `filterlog` CSV (samme format) | bygd på Netgate-grammatikken |
| Palo Alto Networks (PAN-OS) | `paloalto` | CSV TRAFFIC, THREAT, SYSTEM, CONFIG, GLOBALPROTECT | bygd på feltrekkefølgen i PAN-OS 10.2 |
| Cisco ASA og FTD | `cisco-asa` | `%ASA-n-nnnnnn: …` | leverandør (Cisco Security Center); maler fra meldingsveiledningen |
| SonicWall (SonicOS) | `sonicwall` | key=value (`id=firewall … m=… msg=…`) | FortiSIEM, IBM/Juniper JSA |
| WatchGuard Firebox | `watchguard` | `msg_id="…"` deretter `Allow` eller `Deny …` | leverandør (loggkatalogen for Fireware 12.12); Graylog |
| Check Point | `checkpoint` | Log Exporter: syslog `[key:"value"; …]`, CEF, LEEF | bygd på formatet i Log Exporter-veiledningen |
| MikroTik RouterOS | `mikrotik` | `topics message` (`firewall,info input: …`) | leverandør (RouterOS-siden «Log») |
| Ubiquiti UniFi og EdgeOS | `ubiquiti` | kjernelogger (`[RULE] IN=… SRC=…`), UniFi Network CEF | Graylog (leverandørens nettsted nekter automatiserte lesinger) |

Modellen `kv` (bølge 1) er fortsatt tilgjengelig for alle andre enheter som skriver `key=value`-par: hver nøkkel blir et attributt, uten normalisering.

## Attributter som produseres

De samme for alle modeller, når enheten oppgir dem:

| Attributt | Verdier |
|---|---|
| `evt.category` | `traffic`, `threat`, `vpn`, `admin`, `system` |
| `evt.name` | leverandørens hendelsesnavn (undertype, meldingsnummer, `admin_login` …) |
| `evt.outcome` | `success`, `failure` (påloggingar, VPN) |
| `fw.action` | `allow`, `deny` |
| `fw.rule` | navn eller nummer på regelen, policyen eller tilgangslisten |
| `network.source.ip`, `network.source.port` | flytens kilde |
| `network.destination.ip`, `network.destination.port` | flytens mål |
| `network.protocol`, `network.interface.in`, `network.interface.out` | protokoll og grensesnitt |
| `usr.name` | bruker eller administrator |
| `threat.name`, `threat.type` | signatur, virus, trusseltype |
| `vpn.tunnel`, `vpn.peer`, `vpn.status` | tunnel, ekstern peer, `up` eller `down` |
| `device.vendor`, `device.product`, `device.name`, `device.severity` | enhet og alvorlighetsgraden den rapporterer |

Leverandørens rå felter blir under prefikset sitt (`fortinet.*`, `stormshield.*`, `filterlog.*`, `paloalto.*`, `cisco.asa.*`, `sonicwall.*`, `watchguard.*`, `checkpoint.*`, `mikrotik.*`, `ubiquiti.*`). `network.client.ip` er fortsatt adressen til den sendende enheten.

Linjens status heves, aldri senkes: trussel → `warning` (`error` når enheten vurderer den som høy eller kritisk); mislykket administratorpålogging, VPN-feil, tunnel nede → `warning`.

Søkeeksempler: `source:syslog @fw.action:deny`, `@evt.category:threat`, `@evt.category:admin @evt.outcome:failure`, `@syslog.parser:cisco-asa @vpn.status:down`.

## Konfigurer sending på enheten

Erstatt `192.0.2.50` med agentens adresse og `5514` med porten. Menyene endres mellom versjoner: sjekk dokumentasjonen for din versjon.

- **Fortinet**: `config log syslogd setting`, `set status enable`, `set server "192.0.2.50"`, `set port 5514`, `set mode udp` (eller `reliable` for TCP), `set format default`; aktiver deretter logging på policyene du vil ha.
- **Stormshield**: modulen *Logs - Syslog - IPFIX*, fanen *Syslog*: en profil mot agenten (UDP eller TCP, port, RFC 5424-format), loggfamilier avkrysset (filtrering, alarmer, VPN, administrasjon).
- **pfSense**: *Status > System Logs > Settings*, *Enable Remote Logging*, server `192.0.2.50:5514`, innhold *Firewall Events* og *System Events*. pfSense sender bare over UDP.
- **OPNsense**: *System > Settings > Logging*, fanen for eksterne mål: UDP- eller TCP-transport, applikasjonene `filter` (filterlog) og `audit`, port.
- **Palo Alto**: *Device > Server Profiles > Syslog* (server, UDP eller TCP, port, BSD- eller IETF-format), deretter en *Log Forwarding*-profil på reglene (trafikk, trusler) og *Device > Log Settings* (system, konfigurasjon, GlobalProtect). Standardformatet CSV er det modellen forventer.
- **Cisco ASA**: `logging enable`, `logging timestamp`, `logging trap informational`, `logging host inside 192.0.2.50 udp/5514` (eller `tcp/5514`; med TCP legger du til `logging permit-hostdown`, ellers blokkerer ASA trafikken når syslog-serveren slutter å svare).
- **SonicWall**: *Device > Log > Syslog*, legg til serveren (adresse, port), formatet *Default*.
- **WatchGuard**: *System > Logging*, fanen *Syslog Server*: adresse, port, formatet *Syslog*.
- **Check Point**: på loggserveren, `cp_log_export add name hypha target-server 192.0.2.50 target-port 5514 protocol udp format syslog`, deretter `cp_log_export restart name hypha`.
- **MikroTik**: `/system logging action add name=hypha target=remote remote=192.0.2.50 remote-port=5514`, deretter `/system logging add topics=firewall action=hypha`, `/system logging add topics=account action=hypha`, `/system logging add topics=critical action=hypha`. RouterOS sier ikke hva en loggregel gjorde: sett `log=yes log-prefix="drop"` på drop-reglene slik at `fw.action` blir `deny`.
- **Ubiquiti**: UniFi Network 9 og nyere, *Settings > Control Plane > Integrations > Activity Logging*, SIEM-server (CEF); logging aktivert på brannmurreglene du vil ha. EdgeOS: `set system syslog host 192.0.2.50:5514 facility all level info` og `log enable` på reglene.

## Ferdige overvåkere og dashbord

Familien *Nettverks- og sikkerhetsenheter* i [overvåkerkatalogen](/nb/docs/monitors/), hver gruppert etter sendende enhet og eventuelt begrenset til én modell (variabelen `parser`):

- **Topp i brannmurnektelser** (`fw.action:deny`, 5 minutter);
- **Trusler oppdaget av en enhet** (`evt.category:threat`);
- **Mislykkede administratorpåloggingar på en enhet** (10 minutter);
- **VPN-tunnel nede** (`vpn.status:down`) og **Gjentatte VPN-feil** (15 minutter).

Selve mottaket har sine egne: *Syslog-mottak feiler*, *Syslog-enhet som har blitt stille*, *Forkastede syslog-linjer*.

Dashbordkatalogen tilbyr ett dashbord per modell (*Fortinet FortiGate (syslog)*, *Cisco ASA et FTD (syslog)* …): linjer mottatt per enhet, forkastede linjer, deretter nektet trafikk, trusler, administrasjon, VPN og feil, som kan filtreres etter agent og etter enhet.

## Hva som ble testet

På en testmaskin mottok en agent på en uprivilegert port, over UDP og deretter TCP, hver eksempellinje for de elleve modellene, der hver modell ble sendt fra sin egen adresse; de tolkede attributtene ble lest tilbake i HYPHA. Eksempellinjene og kildene deres ligger i `server/tests/test_equipements.py`. Ikke testet: oppførselen til ekte enheter (versjonsspesifikke formater, manglende felter, volumer), og administrator- og VPN-meldingene som leverandørene ikke publiserer som eksempler (Stormshield, SonicWall, Check Point, UniFi). Hvis en logg fra enheten din ikke gjenkjennes, beholder linjen all teksten sin: send oss et anonymisert eksempel.
