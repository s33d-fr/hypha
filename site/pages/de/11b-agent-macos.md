---
id: agent-macos
path: /de/docs/agent-macos/
title: Agent unter macOS installieren
nav: macOS
section: Agent installieren
order: 11
updated: 2026-12-04
description: hypha-agent unter macOS mit einem Befehl als launchd-Daemon installieren; was er erfasst, prüfen, aktualisieren und deinstallieren.
lead: Derselbe Agent als launchd-Daemon, für Macs mit Apple Chip und Intel-Macs.
---
## Voraussetzungen

- Ein Mac mit Apple Chip (arm64) oder Intel (amd64). Unter Rosetta wählt das Skript trotzdem die arm64-Binärdatei.
- Ein Administratorkonto (`sudo`).
- Ausgehendes HTTPS zu `hypha.s33d.fr`. Der Agent öffnet keinen Netzwerkport.
- Ein Ingestion-Schlüssel: **Einstellungen › API-Schlüssel** oder die Schaltfläche **Schlüssel erstellen und einfügen** auf der Seite **Agent installieren**.

## Installation mit einem Befehl

```bash
curl -fsSL https://hypha.s33d.fr/install/install.sh | sudo HYPHA_API_KEY=hph_your_key bash
```

Das Skript lädt die Binärdatei herunter, prüft ihre SHA-256-Summe, schreibt `/etc/hypha/hypha.yaml` (Modus 600), installiert den Daemon `fr.s33d.hypha-agent` in `/Library/LaunchDaemons` und startet ihn anschließend. `HYPHA_URL`, `HYPHA_TAGS`, `HYPHA_HOSTNAME`, `HYPHA_LANG`, `HYPHA_FORCE_CONF` und `HYPHA_TLS_PIN` funktionieren wie unter [Linux](/de/docs/agent-linux/).

| Pfad | Inhalt |
|---|---|
| `/usr/local/bin/hypha-agent` | die Binärdatei |
| `/etc/hypha/hypha.yaml`, `/etc/hypha/conf.d/*.yaml` | die Konfiguration |
| `/var/lib/hypha` | Zustand und Sendepuffer |
| `/var/log/hypha-agent.log` | das Log des Agents, das er bei 10 MB selbst rotiert |

Da die Binärdatei mit `curl` heruntergeladen wird, trägt sie kein Quarantäne-Attribut: Gatekeeper hält sie nicht auf.

## Prüfen

```bash
sudo hypha-agent status                           # collector state and last send
sudo hypha-agent check-config                     # merged configuration, secrets masked
sudo launchctl print system/fr.s33d.hypha-agent   # "state = running"
tail -n 50 /var/log/hypha-agent.log
```

## Was der Agent unter macOS erfasst

- Systemmetriken alle 15 Sekunden: CPU, Arbeitsspeicher, Swap, Volumes, E/A, Netzwerk, Last, Prozesse, offene Deskriptoren. Die Belegung des Datenträgers wird auf `/System/Volumes/Data` gelesen: Die Volumes, die macOS für sich selbst einbindet (versiegeltes System, VM, Preboot…), bleiben außen vor.
- Eine Momentaufnahme der Prozesse und Netzwerkverbindungen jede Minute.
- Inventar beim Start, danach alle 6 Stunden: Modell, Seriennummer, Firmware, Chip, Arbeitsspeicher, NVMe- und SATA-Datenträger (`system_profiler`), macOS-Version, Homebrew-Formeln und -Casks, Programme in `/Applications`.
- Ausstehende Updates: die Liste, die macOS nach seiner eigenen Prüfung führt. Der Agent fragt nie bei Apple an.
- launchd-Daemons: Ein Daemon eines Drittanbieters in `/Library/LaunchDaemons`, der laufen muss (`KeepAlive`) und bei zwei aufeinanderfolgenden Auslesungen gestoppt vorgefunden wird, setzt die Prüfung `launchd.job` auf kritisch. `checks.launchd_jobs` fügt Daemons hinzu, deren Zustand bei jedem Auslesen gemeldet wird. Die Daemons von Apple werden nicht überwacht.
- Ports, die im Netzwerk lauschen (Prüfung `defense.listeners`), und die erkannte Software, wie unter Linux.

Was der Agent unter macOS nicht sieht: das vereinheitlichte Log (keine Erfassung der Systemlogs, keine Zählung von Authentifizierungsfehlern), die Wartezeit auf den Datenträger (`iowait`) und ob nach einem Update ein Neustart nötig ist, was macOS nicht veröffentlicht. Aktionen aus der Ferne (einen Dienst neu starten) gibt es für launchd nicht.

## Aktualisieren

- Skript: Führen Sie den Installationsbefehl erneut aus; nur eine neue Version startet den Daemon neu.
- Automatisch: Mit `auto_update: true` folgt der Agent der Zielversion, die unter **Einstellungen › Agents** festgelegt ist, prüft die Signatur der Binärdatei, ersetzt sie und beendet sich; launchd startet die neue. Siehe [Flotte und Updates](/de/docs/fleet/).

## Deinstallieren

```bash
curl -fsSL https://hypha.s33d.fr/install/install.sh | sudo bash -s -- --uninstall
```

Daemon und Binärdatei werden entfernt; Konfiguration, Zustand und Log bleiben erhalten. Um alles zu löschen: `sudo rm -rf /etc/hypha /var/lib/hypha /var/log/hypha-agent.log*`.
