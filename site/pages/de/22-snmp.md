---
id: snmp
path: /de/docs/snmp/
title: Netzwerkgeräte über SNMP
nav: SNMP
section: Integrationen
order: 22
updated: 2026-11-19
description: Switches, Router, NAS, Drucker und USVs über SNMP v1, v2c und v3 von einem HYPHA-Agent aus überwachen, ohne etwas auf dem Gerät zu installieren.
lead: Ein Agent fragt die Geräte seines Netzwerks ab und veröffentlicht sie als vollwertige Hosts. SNMP-Secrets verlassen den Agent nie.
---
## Ein Gerät deklarieren

In der Konfiguration eines Agents, der das Gerät erreicht, vorzugsweise in einer Datei `conf.d/20-snmp.yaml` (Modus 600):

```yaml
snmp:
  enabled: true
  interval: 60s
  devices:
    # SNMP v2c
    - {name: rack-1-switch, address: 192.0.2.10, version: 2c, community: readonly, tags: {role: switch}}
    # SNMP v3, authentication and encryption
    - name: backup-nas
      address: 192.0.2.20
      version: 3
      user: hypha
      level: authPriv
      auth_protocol: sha        # md5, sha, sha224, sha256, sha384, sha512
      auth_key: "…"             # 8 characters at least
      priv_protocol: aes        # des, aes, aes192, aes256, aes192c, aes256c
      priv_key: "…"
      profile: auto
```

Weitere Einstellungen pro Gerät: `port` (161), `timeout` (5 s), `retries`, `context`, `interfaces_exclude` (Muster), `interface_down`.

Empfehlungen:

- Bevorzugen Sie SNMPv3 mit `authPriv`, mit einem schreibgeschützten Konto, das auf die Adresse des Agents beschränkt ist;
- deaktivieren Sie die Community `public` des Geräts, bevor Sie SNMP einschalten;
- prüfen Sie mit `sudo hypha-agent check-config` und starten Sie dann den Agent neu.

## Profile

`profile: auto` liest `sysObjectID` und wählt das Profil:

| Profil | Was es ergänzt |
|---|---|
| `generic` | MIB-II, IF-MIB, HOST-RESOURCES-MIB: Schnittstellen, CPU, Speicher, Datenspeicher |
| `mikrotik` | RouterOS: CPU, Temperaturen, Lüfter, Netzteile |
| `synology` | Zustand von Datenträgern, Volumes und RAID |
| ASUSTOR (erkannt) | Temperaturen, Lüfter, Zustand und Temperatur der Datenträger, Zustand und Belegung der Volumes; Prüfungen `snmp.disk.health` und `snmp.volume.health` |
| `printer` | Druckerzustand und Füllstände der Verbrauchsmaterialien |
| `ups` | UPS-MIB: Ladezustand der Batterie, Laufzeit, Ausgangslast |

## Metriken und Prüfungen

| Metrik | Einheit |
|---|---|
| `snmp.ifBandwidthIn`, `.ifBandwidthOut` | Bytes pro Sekunde |
| `snmp.ifBandwidthInUsage`, `.OutUsage` | Prozent der Schnittstellengeschwindigkeit |
| `snmp.ifInErrors`, `.ifOutErrors`, `.ifInDiscards`, `.ifOutDiscards` | Pakete pro Sekunde |
| `snmp.ifOperStatus`, `snmp.ifAdminStatus` | Zustand |
| `snmp.cpu.usage`, `snmp.memory.usage`, `snmp.storage.usage` | Prozent |
| `snmp.temperature`, `snmp.fan.speed`, `snmp.psu.status` | Grad, U/min, Zustand |
| `snmp.ups.battery.charge`, `.runtime`, `.load` | Prozent, Sekunden |
| `snmp.sysUpTimeInstance`, `snmp.poll.duration` | Sekunden, Millisekunden |

Prüfungen:

- `snmp.can_poll`: kritisch, wenn das Gerät nicht mehr antwortet;
- `snmp.interface.status`: kritisch für eine Schnittstelle, die administrativ aktiv, aber ausgefallen ist. Mit `interface_down: seen` (Standard) zählt nur eine Schnittstelle, die bereits aktiv gesehen wurde: Ein freier Switch-Port bleibt OK. `always` wendet die Regel auf jede aktivierte Schnittstelle an.

## Traps

```yaml
snmp:
  traps: {enabled: true, listen: "0.0.0.0:162", community: readonly}
```

Jeder empfangene v1- oder v2c-Trap wird zu einem Ereignis (`source:snmp type:snmp_trap`), höchstens 60 pro Minute. Ein Monitor vom Typ „Ereignis“ kann darauf alarmieren.

## In der Oberfläche

- **Infrastruktur** filtert nach Typ (Server oder Netzwerkgeräte). Eine Geräteseite zeigt die Identität des Geräts und seine Schnittstellen als Tabelle: Name, Alias, Zustand, Geschwindigkeit, Durchsatz, Fehler, mit kleinen Diagrammen.
- **Einstellungen › Geräte** listet die gesehenen Geräte auf, den Agent, der sie abfragt, und ihren letzten Kontakt.
- Die Netzwerkkarte zeigt Geräte als Knoten.

Vorlagen des Katalogs (Familie **Netzwerk**): Netzwerkschnittstelle ausgefallen, Gerät nicht erreichbar.
