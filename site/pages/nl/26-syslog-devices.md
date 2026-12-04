---
id: syslog-devices
path: /nl/docs/syslog-devices/
title: Netwerk- en beveiligingsapparaten (syslog)
nav: Apparaten (syslog)
section: Integraties
order: 26
updated: 2026-11-20
description: Stuur de syslog van een firewall of router (Fortinet, Stormshield, pfSense, OPNsense, Palo Alto, Cisco ASA, SonicWall, WatchGuard, Check Point, MikroTik, Ubiquiti) naar een HYPHA-agent en lees weigeringen, bedreigingen, beheerdersaanmeldingen en VPN-gebeurtenissen.
lead: Het apparaat stuurt zijn logboeken naar een agent in je netwerk; de server splitst ze met het model van de fabrikant en leidt attributen af die voor elk apparaat gelijk zijn.
---
## Hoe het werkt

1. Het apparaat stuurt zijn syslog (UDP of TCP) naar een HYPHA-agent in zijn netwerk.
2. De agent ontvangt die, decodeert de syslogheader en legt aan de hand van zijn regel in `parsers` vast welk parsingmodel van toepassing is (attribuut `syslog.parser`).
3. De server splitst het bericht met dat model: firewallactie, adressen en poorten, protocol, regel, gebruiker, interface, de eigen ernst van het apparaat, type gebeurtenis.

> **Getest op voorbeelden, niet op de apparaten.** Elk model is gecontroleerd met regels uit de openbare documentatie van de fabrikant (of, als de fabrikant er geen publiceert, uit een openbare integratiehandleiding of uit het gedocumenteerde formaat), via UDP en TCP naar een testagent gestuurd. Geen van deze apparaten was daadwerkelijk aangesloten. Een regel die het model niet herkent, behoudt zijn volledige tekst in het bericht, zonder toegevoegd attribuut.

## Ontvangst inschakelen in een agent

Het ontvangen van syslog staat standaard uit. Voeg een bestand `conf.d/40-syslog.yaml` toe aan de agent die de logboeken gaat ontvangen:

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

- Een poort boven 1024 (hier 5514) vraagt geen extra rechten voor de agent; poort 80 wordt geweigerd.
- De agent raakt een firewall nooit aan: open de poort op de host alleen voor de verzendende apparaten.
- `match` is een adres, een CIDR-netwerk of een patroon (`*`, `?`) op de hostnaam in de syslogheader (anders het adres). De eerste regel die overeenkomt, wint.
- `rate_limit` (standaard 2.000 regels/s) en `max_connections` (64) begrenzen de ontvangst; weggevallen regels worden geteld in `syslog.dropped`.
- Controleer met `sudo hypha-agent check-config` en herstart daarna de agent.

## Modellen

| Apparaat | `parser` | Ontvangen formaat | In tests gebruikte voorbeelden |
|---|---|---|---|
| Fortinet FortiGate (FortiOS) | `fortinet` | key=value (`date=… logid=…`) | fabrikant: “Sample logs by log type” (FortiOS 7.0) en Fortinet Community |
| Stormshield SNS | `stormshield` | WELF key=value (`id=firewall …`) | fabrikant (alarm), FortiSIEM (filter) |
| pfSense | `pfsense` | CSV `filterlog` | fabrikant (sectie over het firewalllogboek); Netgate-grammatica |
| OPNsense | `opnsense` | CSV `filterlog` (zelfde formaat) | gebouwd op de Netgate-grammatica |
| Palo Alto Networks (PAN-OS) | `paloalto` | CSV TRAFFIC, THREAT, SYSTEM, CONFIG, GLOBALPROTECT | gebouwd op de veldvolgorde van PAN-OS 10.2 |
| Cisco ASA en FTD | `cisco-asa` | `%ASA-n-nnnnnn: …` | fabrikant (Cisco Security Center); sjablonen uit de berichtengids |
| SonicWall (SonicOS) | `sonicwall` | key=value (`id=firewall … m=… msg=…`) | FortiSIEM, IBM/Juniper JSA |
| WatchGuard Firebox | `watchguard` | `msg_id="…"` daarna `Allow` of `Deny …` | fabrikant (logcatalogus van Fireware 12.12); Graylog |
| Check Point | `checkpoint` | Log Exporter: syslog `[key:"value"; …]`, CEF, LEEF | gebouwd op het formaat uit de handleiding van Log Exporter |
| MikroTik RouterOS | `mikrotik` | `topics message` (`firewall,info input: …`) | fabrikant (pagina “Log” van RouterOS) |
| Ubiquiti UniFi en EdgeOS | `ubiquiti` | kernellogboeken (`[RULE] IN=… SRC=…`), UniFi Network CEF | Graylog (de site van de fabrikant weigert geautomatiseerde uitlezing) |

Het model `kv` (golf 1) blijft beschikbaar voor elk ander apparaat dat paren `key=value` schrijft: elke sleutel wordt een attribuut, zonder normalisatie.

## Geproduceerde attributen

Voor elk model dezelfde, wanneer het apparaat ze levert:

| Attribuut | Waarden |
|---|---|
| `evt.category` | `traffic`, `threat`, `vpn`, `admin`, `system` |
| `evt.name` | de naam van de gebeurtenis bij de fabrikant (subtype, berichtnummer, `admin_login`…) |
| `evt.outcome` | `success`, `failure` (aanmeldingen, VPN) |
| `fw.action` | `allow`, `deny` |
| `fw.rule` | naam of nummer van de regel, het beleid of de toegangslijst |
| `network.source.ip`, `network.source.port` | bron van de stroom |
| `network.destination.ip`, `network.destination.port` | bestemming van de stroom |
| `network.protocol`, `network.interface.in`, `network.interface.out` | protocol en interfaces |
| `usr.name` | gebruiker of beheerder |
| `threat.name`, `threat.type` | handtekening, virus, type bedreiging |
| `vpn.tunnel`, `vpn.peer`, `vpn.status` | tunnel, externe peer, `up` of `down` |
| `device.vendor`, `device.product`, `device.name`, `device.severity` | apparaat en de ernst die het meldt |

De ruwe velden van de fabrikant blijven onder zijn voorvoegsel staan (`fortinet.*`, `stormshield.*`, `filterlog.*`, `paloalto.*`, `cisco.asa.*`, `sonicwall.*`, `watchguard.*`, `checkpoint.*`, `mikrotik.*`, `ubiquiti.*`). `network.client.ip` blijft het adres van het verzendende apparaat.

De status van de regel wordt verhoogd, nooit verlaagd: bedreiging → `warning` (`error` wanneer het apparaat die als hoog of kritiek beoordeelt); mislukte beheerdersaanmelding, VPN-fout, tunnel down → `warning`.

Zoekvoorbeelden: `source:syslog @fw.action:deny`, `@evt.category:threat`, `@evt.category:admin @evt.outcome:failure`, `@syslog.parser:cisco-asa @vpn.status:down`.

## Verzending op het apparaat configureren

Vervang `192.0.2.50` door het adres van de agent en `5514` door zijn poort. Menu’s veranderen per versie: raadpleeg de documentatie van jouw versie.

- **Fortinet**: `config log syslogd setting`, `set status enable`, `set server "192.0.2.50"`, `set port 5514`, `set mode udp` (of `reliable` voor TCP), `set format default`; schakel daarna het loggen in op de beleidsregels die je wilt.
- **Stormshield**: module *Logs - Syslog - IPFIX*, tabblad *Syslog*: een profiel naar de agent (UDP of TCP, poort, formaat RFC 5424), logfamilies aangevinkt (filtering, alarmen, VPN, beheer).
- **pfSense**: *Status > System Logs > Settings*, *Enable Remote Logging*, server `192.0.2.50:5514`, inhoud *Firewall Events* en *System Events*. pfSense verstuurt alleen via UDP.
- **OPNsense**: *System > Settings > Logging*, tabblad met externe bestemmingen: transport UDP of TCP, applicaties `filter` (filterlog) en `audit`, poort.
- **Palo Alto**: *Device > Server Profiles > Syslog* (server, UDP of TCP, poort, formaat BSD of IETF), daarna een profiel *Log Forwarding* op de regels (verkeer, bedreigingen) en *Device > Log Settings* (systeem, configuratie, GlobalProtect). Het standaard CSV-formaat is wat het model verwacht.
- **Cisco ASA**: `logging enable`, `logging timestamp`, `logging trap informational`, `logging host inside 192.0.2.50 udp/5514` (of `tcp/5514`; voeg bij TCP `logging permit-hostdown` toe, anders blokkeert de ASA verkeer wanneer de syslogserver niet meer antwoordt).
- **SonicWall**: *Device > Log > Syslog*, voeg de server toe (adres, poort), formaat *Default*.
- **WatchGuard**: *System > Logging*, tabblad *Syslog Server*: adres, poort, formaat *Syslog*.
- **Check Point**: voer op de logserver `cp_log_export add name hypha target-server 192.0.2.50 target-port 5514 protocol udp format syslog` uit en daarna `cp_log_export restart name hypha`.
- **MikroTik**: `/system logging action add name=hypha target=remote remote=192.0.2.50 remote-port=5514`, daarna `/system logging add topics=firewall action=hypha`, `/system logging add topics=account action=hypha`, `/system logging add topics=critical action=hypha`. RouterOS zegt niet wat een logregel heeft gedaan: zet `log=yes log-prefix="drop"` op de drop-regels zodat `fw.action` `deny` wordt.
- **Ubiquiti**: UniFi Network 9 en nieuwer, *Settings > Control Plane > Integrations > Activity Logging*, SIEM-server (CEF); logging ingeschakeld op de firewallregels die je wilt. EdgeOS: `set system syslog host 192.0.2.50:5514 facility all level info` en `log enable` op de regels.

## Kant-en-klare monitoren en dashboards

Familie *Netwerk- en beveiligingsapparaten* van de [monitorcatalogus](/nl/docs/monitors/), elk gegroepeerd per verzendend apparaat en eventueel beperkt tot één model (variabele `parser`):

- **Piek in firewallweigeringen** (`fw.action:deny`, 5 minuten);
- **Door een apparaat gedetecteerde bedreigingen** (`evt.category:threat`);
- **Mislukte beheerdersaanmeldingen op een apparaat** (10 minuten);
- **VPN-tunnel down** (`vpn.status:down`) en **Herhaalde VPN-fouten** (15 minuten).

De ontvangst zelf heeft eigen monitoren: *Syslog-ontvangst mislukt*, *Stil syslog-apparaat*, *Weggevallen syslog-regels*.

De dashboardcatalogus biedt één dashboard per model (*Fortinet FortiGate (syslog)*, *Cisco ASA et FTD (syslog)*…): ontvangen regels per apparaat, weggevallen regels, daarna geweigerd verkeer, bedreigingen, beheer, VPN en fouten, filterbaar op agent en op apparaat.

## Wat is getest

Op een testmachine ontving een agent op een niet-bevoorrechte poort, eerst via UDP en daarna via TCP, elke voorbeeldregel van de elf modellen, waarbij elk model vanaf zijn eigen adres werd verstuurd; de geparseerde attributen werden in HYPHA teruggelezen. De voorbeeldregels en hun bronnen staan in `server/tests/test_equipements.py`. Niet getest: het gedrag van echte apparaten (formaten die per versie verschillen, ontbrekende velden, volumes) en de beheer- en VPN-berichten die fabrikanten niet als voorbeeld publiceren (Stormshield, SonicWall, Check Point, UniFi). Als een logregel van jouw apparaat niet wordt herkend, behoudt de regel zijn volledige tekst: stuur ons een geanonimiseerd voorbeeld.
