---
id: agent-linux
path: /de/docs/agent-linux/
title: Agent unter Linux installieren
nav: Linux
section: Agent installieren
order: 10
updated: 2026-11-19
description: hypha-agent unter Linux mit einem Befehl oder aus .deb- und .rpm-Paketen installieren; prüfen, aktualisieren und deinstallieren.
lead: Eine einzelne Binärdatei ohne Abhängigkeiten, für amd64 und arm64. Sie läuft als systemd-Dienst und beansprucht weniger als ein Prozent eines Kerns.
---
## Voraussetzungen

- Eine Distribution mit systemd auf amd64 oder arm64 (Debian, Ubuntu, Red Hat, Rocky, Alma, Fedora, 64-Bit-Raspberry-Pi-OS …).
- Ausgehender HTTPS-Zugriff auf `hypha.s33d.fr`, direkt oder über einen Proxy. Der Agent öffnet keinen Port auf dem Host.
- Ein Ingestion-Schlüssel: **Einstellungen › API-Schlüssel** oder die Schaltfläche **Schlüssel erstellen und einfügen** auf der Seite **Agent installieren**.

## Installation mit einem Befehl

```bash
curl -fsSL https://hypha.s33d.fr/install/install.sh | sudo HYPHA_API_KEY=hph_your_key bash
```

Das Skript lädt die Binärdatei für Ihre Architektur herunter, prüft ihre SHA-256-Summe, schreibt `/etc/hypha/hypha.yaml` (Modus 600), installiert die Unit `hypha-agent.service` und startet sie. Es stellt keine Fragen und kann erneut ausgeführt werden: Bei gleicher Version wird der Dienst nicht neu gestartet.

Akzeptierte Variablen:

| Variable | Zweck |
|---|---|
| `HYPHA_API_KEY` | Ingestion-Schlüssel, bei der Erstinstallation erforderlich |
| `HYPHA_URL` | Zielserver, standardmäßig `https://hypha.s33d.fr`; bei Selbst-Hosting Ihre eigene Adresse |
| `HYPHA_TAGS` | Tags, die an alles angehängt werden, was der Agent sendet: `env:prod,role:web` oder `{"env":"prod"}` |
| `HYPHA_HOSTNAME` | Hostname in HYPHA (standardmäßig der Systemname) |
| `HYPHA_LANG` | Sprache des lokalen Protokolls und der Befehlszeile des Agenten (`en`, `de`, `ja`…), festgelegt bei der Erstellung der Datei; der in **Einstellungen › Agenten installieren** angezeigte Befehl verwendet die Sprache der Oberfläche; `fr` als Standard |
| `HYPHA_FORCE_CONF` | `1` überschreibt `api_key` und `url` in einer bestehenden Konfiguration |
| `HYPHA_TLS_PIN` | selbst gehosteter Server mit selbstsigniertem Zertifikat oder Zertifikat einer internen Zertifizierungsstelle: Fingerabdruck `sha256//…` seines öffentlichen Schlüssels, angezeigt unter **Einstellungen › Agent installieren**; Downloads prüfen ihn, und die Konfiguration behält ihn (`tls_pin`) |

`HYPHA_TAGS` und `HYPHA_HOSTNAME` gelten nur, wenn die Datei angelegt wird: Eine bestehende Konfiguration wird nie überschrieben, außer `api_key` und `url` mit `HYPHA_FORCE_CONF=1`.

## Installation aus einem Paket

`.deb`- und `.rpm`-Pakete werden neben der Binärdatei veröffentlicht, unter [hypha.s33d.fr/install/](https://hypha.s33d.fr/install/SHA256SUMS):

```bash
# Debian, Ubuntu (replace 0.4.21 with the version in version.txt)
curl -fsSLO https://hypha.s33d.fr/install/hypha-agent_0.4.21_amd64.deb
sudo apt install ./hypha-agent_0.4.21_amd64.deb

# Red Hat, Rocky, Alma, Fedora
sudo dnf install https://hypha.s33d.fr/install/hypha-agent-0.4.21-1.x86_64.rpm
```

Das Paket installiert die Beispielkonfiguration. Setzen Sie `api_key` in `/etc/hypha/hypha.yaml` und starten Sie dann:

```bash
sudo systemctl start hypha-agent
```

Ein aus einem Paket installierter Agent wird vom Paketmanager aktualisiert; das Installationsskript weigert sich dann, ihn zu ersetzen.

## Prüfen

```bash
sudo hypha-agent status          # collector state and last send
sudo hypha-agent check-config    # merged configuration, secrets masked, errors with their file
systemctl status hypha-agent
journalctl -u hypha-agent -n 50
```

Der Host erscheint innerhalb einer Minute unter **Infrastruktur**. **Einstellungen › Agents** zeigt seine Version, den Zustand jedes Collectors und den letzten Fehler.

## Was der Agent standardmäßig erfasst

- Systemmetriken alle 15 Sekunden: CPU, Arbeitsspeicher, Swap, Datenträger, E/A, Netzwerk, Last, Prozesse.
- Das systemd-Journal (`journalctl`), fortgesetzt nach dem letzten erfolgreichen Senden.
- Eine Momentaufnahme der Prozesse und Netzwerkverbindungen jede Minute.
- Docker-Container, wenn `/var/run/docker.sock` existiert.
- Hardware- und Software-Inventar beim Start, danach alle 6 Stunden.
- Fehlgeschlagene systemd-Units und verspätete Timer, ausstehende Updates, Uhrzeit, Zertifikate, Sensoren und SMART-Datenträger, sofern die Werkzeuge vorhanden sind.
- Erkannte Software: PostgreSQL, MySQL, Redis, nginx, HAProxy, Postfix und die übrigen [Integrationen](/de/docs/integrations/).

Alles wird in `/etc/hypha/hypha.yaml` und `/etc/hypha/conf.d/*.yaml` eingestellt: siehe die [Konfigurationsreferenz](/de/docs/configuration/).

## Berechtigungen und Ressourcenbedarf

- Der Agent läuft als `root`, um alle Logs und das `/proc` jedes Prozesses zu lesen.
- Die systemd-Unit härtet ihn ab: `/usr`, `/boot` und `/etc` sind für ihn schreibgeschützt, `/home` schreibgeschützt, privates `/tmp`, keine Rechteausweitung; er schreibt nur unter `/var/lib/hypha`.
- Niedrige Priorität (`Nice=10`, Idle-E/A-Klasse) und Obergrenzen für den Fall eines Ausreißers: 25 % eines Kerns, 256 MB Arbeitsspeicher.
- Ist der Server nicht erreichbar, warten die Sendungen in einem Festplattenpuffer (standardmäßig 256 MB) und gehen danach erneut hinaus.

## Aktualisieren

- Skript: Führen Sie den Installationsbefehl erneut aus; nur eine neue Version startet den Dienst neu.
- Automatisch: Mit `auto_update: true` folgt der Agent der Zielversion, die unter **Einstellungen › Agents** festgelegt ist, und prüft die Signatur jeder Binärdatei. Siehe [Flotte und Updates](/de/docs/fleet/).
- Paket: `apt upgrade` oder `dnf upgrade` nach dem Herunterladen des neuen Pakets.

## Deinstallieren

```bash
curl -fsSL https://hypha.s33d.fr/install/install.sh | sudo bash -s -- --uninstall
```

Die Konfiguration (`/etc/hypha`) und der Zustand (`/var/lib/hypha`) bleiben erhalten. Um alles zu löschen: `sudo rm -rf /etc/hypha /var/lib/hypha`. Ein aus einem Paket installierter Agent wird mit `apt remove hypha-agent` oder `dnf remove hypha-agent` entfernt.
