---
id: syslog-devices
path: /de/docs/syslog-devices/
title: Netzwerk- und Sicherheitsgeräte (Syslog)
nav: Geräte (Syslog)
section: Integrationen
order: 26
updated: 2026-11-20
description: Das Syslog einer Firewall oder eines Routers (Fortinet, Stormshield, pfSense, OPNsense, Palo Alto, Cisco ASA, SonicWall, WatchGuard, Check Point, MikroTik, Ubiquiti) an einen HYPHA-Agent senden und Blockierungen, Bedrohungen, Admin-Anmeldungen und VPN-Ereignisse auslesen.
lead: Das Gerät sendet seine Logs an einen Agent in Ihrem Netzwerk; der Server zerlegt sie mit dem Modell des Herstellers und leitet Attribute ab, die für alle Geräte gleich sind.
---
## So funktioniert es

1. Das Gerät sendet sein Syslog (UDP oder TCP) an einen HYPHA-Agent in seinem Netzwerk.
2. Der Agent empfängt es, dekodiert den Syslog-Header und vermerkt anhand seiner Regel `parsers`, welches Parsing-Modell gilt (Attribut `syslog.parser`).
3. Der Server zerlegt die Nachricht mit diesem Modell: Firewall-Aktion, Adressen und Ports, Protokoll, Regel, Benutzer, Schnittstelle, der eigene Schweregrad des Geräts, Ereignistyp.

> **Auf Beispielen getestet, nicht auf den Geräten.** Jedes Modell wurde anhand von Zeilen geprüft, die der öffentlichen Dokumentation des Herstellers entnommen sind (oder, wenn der Hersteller keine veröffentlicht, einer öffentlichen Integrationsanleitung oder dem dokumentierten Format) und per UDP und TCP an einen Test-Agent gesendet wurden. Keines dieser Geräte war tatsächlich angeschlossen. Eine Zeile, die das Modell nicht erkennt, behält ihren vollständigen Text in der Nachricht, ohne dass ein Attribut hinzukommt.

## Den Empfang in einem Agent einschalten

Der Syslog-Empfang ist standardmäßig aus. Fügen Sie dem Agent, der die Logs empfangen soll, eine Datei `conf.d/40-syslog.yaml` hinzu:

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

- Ein Port über 1024 (hier 5514) braucht für den Agent keine zusätzlichen Rechte; Port 80 wird abgelehnt.
- Der Agent berührt nie eine Firewall: Öffnen Sie den Port auf dem Host nur für die sendenden Geräte.
- `match` ist eine Adresse, ein CIDR-Netzwerk oder ein Muster (`*`, `?`) auf den Hostnamen im Syslog-Header (sonst die Adresse). Die erste passende Regel gewinnt.
- `rate_limit` (standardmäßig 2.000 Zeilen/s) und `max_connections` (64) begrenzen den Empfang; verworfene Zeilen werden in `syslog.dropped` gezählt.
- Prüfen Sie mit `sudo hypha-agent check-config` und starten Sie dann den Agent neu.

## Modelle

| Gerät | `parser` | Empfangenes Format | In Tests verwendete Beispiele |
|---|---|---|---|
| Fortinet FortiGate (FortiOS) | `fortinet` | key=value (`date=… logid=…`) | Hersteller: „Sample logs by log type“ (FortiOS 7.0) und Fortinet Community |
| Stormshield SNS | `stormshield` | WELF key=value (`id=firewall …`) | Hersteller (Alarm), FortiSIEM (Filter) |
| pfSense | `pfsense` | `filterlog`-CSV | Hersteller („Viewing the Firewall Log“); Netgate-Grammatik |
| OPNsense | `opnsense` | `filterlog`-CSV (gleiches Format) | auf der Netgate-Grammatik aufgebaut |
| Palo Alto Networks (PAN-OS) | `paloalto` | CSV TRAFFIC, THREAT, SYSTEM, CONFIG, GLOBALPROTECT | auf der Feldreihenfolge von PAN-OS 10.2 aufgebaut |
| Cisco ASA und FTD | `cisco-asa` | `%ASA-n-nnnnnn: …` | Hersteller (Cisco Security Center); Vorlagen des Nachrichtenhandbuchs |
| SonicWall (SonicOS) | `sonicwall` | key=value (`id=firewall … m=… msg=…`) | FortiSIEM, IBM/Juniper JSA |
| WatchGuard Firebox | `watchguard` | `msg_id="…"`, dann `Allow` oder `Deny …` | Hersteller (Log-Katalog Fireware 12.12); Graylog |
| Check Point | `checkpoint` | Log Exporter: Syslog `[key:"value"; …]`, CEF, LEEF | auf dem Format des Log-Exporter-Handbuchs aufgebaut |
| MikroTik RouterOS | `mikrotik` | `topics message` (`firewall,info input: …`) | Hersteller (RouterOS-Seite „Log“) |
| Ubiquiti UniFi und EdgeOS | `ubiquiti` | Kernel-Logs (`[RULE] IN=… SRC=…`), UniFi Network CEF | Graylog (die Website des Herstellers verweigert automatisierte Zugriffe) |

Das Modell `kv` (Welle 1) bleibt für jedes andere Gerät verfügbar, das `key=value`-Paare schreibt: Jeder Schlüssel wird zu einem Attribut, ohne Normalisierung.

## Erzeugte Attribute

Für jedes Modell gleich, sofern das Gerät sie liefert:

| Attribut | Werte |
|---|---|
| `evt.category` | `traffic`, `threat`, `vpn`, `admin`, `system` |
| `evt.name` | der Ereignisname des Herstellers (Subtyp, Nachrichtennummer, `admin_login` …) |
| `evt.outcome` | `success`, `failure` (Anmeldungen, VPN) |
| `fw.action` | `allow`, `deny` |
| `fw.rule` | Name oder Nummer der Regel, Richtlinie oder Zugriffsliste |
| `network.source.ip`, `network.source.port` | Quelle des Flows |
| `network.destination.ip`, `network.destination.port` | Ziel des Flows |
| `network.protocol`, `network.interface.in`, `network.interface.out` | Protokoll und Schnittstellen |
| `usr.name` | Benutzer oder Administrator |
| `threat.name`, `threat.type` | Signatur, Virus, Bedrohungstyp |
| `vpn.tunnel`, `vpn.peer`, `vpn.status` | Tunnel, Gegenstelle, `up` oder `down` |
| `device.vendor`, `device.product`, `device.name`, `device.severity` | Gerät und der von ihm gemeldete Schweregrad |

Die Rohfelder des Herstellers bleiben unter seinem Präfix (`fortinet.*`, `stormshield.*`, `filterlog.*`, `paloalto.*`, `cisco.asa.*`, `sonicwall.*`, `watchguard.*`, `checkpoint.*`, `mikrotik.*`, `ubiquiti.*`). `network.client.ip` bleibt die Adresse des sendenden Geräts.

Der Status der Zeile wird angehoben, nie gesenkt: Bedrohung → `warning` (`error`, wenn das Gerät sie als hoch oder kritisch einstuft); fehlgeschlagene Admin-Anmeldung, VPN-Fehler, Tunnel ausgefallen → `warning`.

Suchbeispiele: `source:syslog @fw.action:deny`, `@evt.category:threat`, `@evt.category:admin @evt.outcome:failure`, `@syslog.parser:cisco-asa @vpn.status:down`.

## Das Senden auf dem Gerät konfigurieren

Ersetzen Sie `192.0.2.50` durch die Adresse des Agents und `5514` durch seinen Port. Die Menüs ändern sich zwischen Versionen: Prüfen Sie die Dokumentation Ihrer Version.

- **Fortinet**: `config log syslogd setting`, `set status enable`, `set server "192.0.2.50"`, `set port 5514`, `set mode udp` (oder `reliable` für TCP), `set format default`; aktivieren Sie dann das Logging in den gewünschten Richtlinien.
- **Stormshield**: Modul *Logs - Syslog - IPFIX*, Reiter *Syslog*: ein Profil zum Agent (UDP oder TCP, Port, Format RFC 5424), Log-Familien angehakt (Filterung, Alarme, VPN, Administration).
- **pfSense**: *Status > System Logs > Settings*, *Enable Remote Logging*, Server `192.0.2.50:5514`, Inhalte *Firewall Events* und *System Events*. pfSense sendet nur über UDP.
- **OPNsense**: *System > Settings > Logging*, Reiter für Remote-Ziele: Transport UDP oder TCP, Anwendungen `filter` (filterlog) und `audit`, Port.
- **Palo Alto**: *Device > Server Profiles > Syslog* (Server, UDP oder TCP, Port, Format BSD oder IETF), dann ein Profil *Log Forwarding* an den Regeln (Traffic, Bedrohungen) und *Device > Log Settings* (System, Konfiguration, GlobalProtect). Das CSV-Standardformat ist das, was das Modell erwartet.
- **Cisco ASA**: `logging enable`, `logging timestamp`, `logging trap informational`, `logging host inside 192.0.2.50 udp/5514` (oder `tcp/5514`; bei TCP fügen Sie `logging permit-hostdown` hinzu, sonst blockiert die ASA den Verkehr, wenn der Syslog-Server nicht mehr antwortet).
- **SonicWall**: *Device > Log > Syslog*, den Server hinzufügen (Adresse, Port), Format *Default*.
- **WatchGuard**: *System > Logging*, Reiter *Syslog Server*: Adresse, Port, Format *Syslog*.
- **Check Point**: auf dem Log-Server `cp_log_export add name hypha target-server 192.0.2.50 target-port 5514 protocol udp format syslog`, dann `cp_log_export restart name hypha`.
- **MikroTik**: `/system logging action add name=hypha target=remote remote=192.0.2.50 remote-port=5514`, dann `/system logging add topics=firewall action=hypha`, `/system logging add topics=account action=hypha`, `/system logging add topics=critical action=hypha`. RouterOS sagt nicht, was eine Logging-Regel getan hat: Setzen Sie `log=yes log-prefix="drop"` auf Drop-Regeln, damit `fw.action` den Wert `deny` hat.
- **Ubiquiti**: UniFi Network 9 und neuer, *Settings > Control Plane > Integrations > Activity Logging*, SIEM-Server (CEF); Logging an den gewünschten Firewall-Regeln aktiviert. EdgeOS: `set system syslog host 192.0.2.50:5514 facility all level info` und `log enable` an den Regeln.

## Fertige Monitore und Dashboards

Familie *Netzwerk- und Sicherheitsgeräte* des [Monitor-Katalogs](/de/docs/monitors/), jeweils nach sendendem Gerät gruppiert und optional auf ein Modell beschränkt (Variable `parser`):

- **Anstieg der Firewall-Blockierungen** (`fw.action:deny`, 5 Minuten);
- **Von einem Gerät erkannte Bedrohungen** (`evt.category:threat`);
- **Fehlgeschlagene Admin-Anmeldungen an einem Gerät** (10 Minuten);
- **VPN-Tunnel ausgefallen** (`vpn.status:down`) und **Wiederholte VPN-Fehler** (15 Minuten).

Der Empfang selbst hat eigene: *Syslog-Empfang fehlerhaft*, *Stummes Syslog-Gerät*, *Verworfene Syslog-Zeilen*.

Der Dashboard-Katalog bietet ein Dashboard pro Modell (*Fortinet FortiGate (syslog)*, *Cisco ASA et FTD (syslog)* …): empfangene Zeilen pro Gerät, verworfene Zeilen, dann blockierter Verkehr, Bedrohungen, Administration, VPN und Fehler, filterbar nach Agent und nach Gerät.

## Was getestet wurde

Auf einer Testmaschine empfing ein Agent auf einem unprivilegierten Port, erst über UDP, dann über TCP, jede Beispielzeile der elf Modelle, wobei jedes Modell von seiner eigenen Adresse gesendet wurde; die geparsten Attribute wurden in HYPHA zurückgelesen. Die Beispielzeilen und ihre Quellen stehen in `server/tests/test_equipements.py`. Nicht getestet: das Verhalten echter Geräte (versionsspezifische Formate, fehlende Felder, Volumina) sowie die Admin- und VPN-Nachrichten, die Hersteller nicht als Beispiele veröffentlichen (Stormshield, SonicWall, Check Point, UniFi). Wird ein Log Ihres Geräts nicht erkannt, behält die Zeile ihren gesamten Text: Senden Sie uns ein anonymisiertes Beispiel.
