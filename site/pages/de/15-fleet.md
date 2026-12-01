---
id: fleet
path: /de/docs/fleet/
title: Agent-Flotte und signierte Updates
nav: Flotte und Updates
section: Agent installieren
order: 15
updated: 2026-11-19
description: Version und Zustand jedes Agents verfolgen und eine ganze Flotte über die Oberfläche aktualisieren, mit signierten und geprüften Binärdateien.
lead: Wählen Sie in der Oberfläche eine Zielversion, und jeder Agent aktualisiert sich selbst, nachdem er die Signatur der Binärdatei geprüft hat.
---
## Die Seite Agents

**Einstellungen › Agents** listet jeden Agent auf: Host, Version (farbig markiert, wenn veraltet), System, letzter Kontakt, Zustand jedes Collectors und jeder Integration, Fähigkeiten (Aktionen, private Synthetic-Tests, automatisches Update, SNMP-Geräte) und letzter Fehler.

## Der Steuerkanal

Der Agent fragt den Server alle 30 Sekunden ab (`control.interval`). Er liest seine Zielversion, die freigegebenen Aktionen und die ihm zugewiesenen Synthetic-Tests. Der Server verbindet sich nie mit dem Agent: Auf Ihren Maschinen wird kein Port geöffnet.

## Eine Flotte aktualisieren

1. Setzen Sie `auto_update: true` in der Konfiguration der betroffenen Agents.
2. Wählen Sie unter **Einstellungen › Agents** einen Agent, mehrere oder die ganze Flotte eines Systems und dann die Zielversion.
3. Verfolgen Sie den Zustand live: Download, Prüfung, Installation, dann die neue Version beim nächsten Kontakt.

Bei jedem Update geht der Agent so vor:

1. Er lädt `SHA256SUMS` und seine Signatur `SHA256SUMS.sig` von `<url>/install/` herunter.
2. Er prüft die **ed25519**-Signatur mit dem im Agent eingebauten öffentlichen Schlüssel.
3. Er lädt die Binärdatei für seine Plattform herunter und prüft ihre SHA-256-Summe.
4. Er führt die neue Binärdatei aus, um ihre Version und die aktuelle Konfiguration zu prüfen.
5. Er installiert sie und startet dann neu: unter Linux über systemd, unter Windows über einen losgelösten Prozess.

Eine fehlende oder falsche Signatur stoppt alles: Der Agent behält seine Binärdatei und meldet den Fehlschlag. Ein Fehlschlag wird eine Stunde später wiederholt, höchstens dreimal. Der Agent geht nie auf eine ältere Version zurück, es sei denn, Sie wählen es ausdrücklich.

Unter Linux bleibt `/usr` für den Agent schreibgeschützt: Er bereitet die geprüfte Binärdatei unter `/var/lib/hypha` vor, und beim nächsten Start prüft die Unit die Signatur erneut und installiert sie.

In einem Container aktualisiert sich der Agent nie selbst: Ändern Sie die Version des Images.

## Selbst hosten

Das Self-Hosting-Kit stellt die signierten Binärdateien und ihre Signatur unter `/install/` auf Ihrem Server bereit: Ihre Agents aktualisieren sich aus Ihren eigenen Räumen, ohne S33D zu erreichen.
