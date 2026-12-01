---
id: agent-docker
path: /de/docs/agent-docker/
title: Agent in einem Docker-Container betreiben
nav: Docker
section: Agent installieren
order: 12
updated: 2026-11-19
description: hypha-agent in einem Docker-Container betreiben, der den Host und seine Container überwacht; Volumes, Berechtigungen und Logdateien.
lead: Das Agent-Image überwacht den Host, auf dem es läuft, seine Prozesse, sein Netzwerk und seine Container.
---
## Starten

```bash
docker run -d --name hypha-agent --restart unless-stopped --network host --pid host \
  --cap-add SYS_PTRACE --security-opt apparmor=unconfined \
  -v /proc:/host/proc:ro -v /sys:/host/sys:ro -v /:/host/root:ro \
  -v /var/run/docker.sock:/var/run/docker.sock:ro \
  -v hypha-agent:/var/lib/hypha \
  -e HYPHA_API_KEY=hph_your_key -e HYPHA_URL=https://hypha.s33d.fr \
  registre-vm.s33d.fr/hypha/agent-docker:0.4.21
```

Der Reiter **Docker** unter **Einstellungen › Agent installieren** liefert den Befehl mit der aktuell veröffentlichten Version.

| Option | Warum |
|---|---|
| `--network host`, `--pid host` | Netzwerk und Prozesse des Hosts sehen, nicht die des Containers |
| `--cap-add SYS_PTRACE`, `apparmor=unconfined` | jede Verbindung ihrem Prozess zuordnen |
| `/proc`, `/sys`, `/` schreibgeschützt | System- und Datenträgermetriken des Hosts |
| `docker.sock` schreibgeschützt | Containerliste und -metriken |
| Volume `hypha-agent` | Identität des Agents und Sendepuffer, über Neustarts hinweg erhalten |

## Logdateien verfolgen

Das Image liest nicht das systemd-Journal des Hosts: Installieren Sie dafür den Agent auf dem Host ([Linux](/de/docs/agent-linux/)). Um Dateien zu verfolgen, binden Sie sie ein und binden Sie dann eine Konfiguration ein, die sie deklariert:

```bash
-v /var/log/nginx:/host/log/nginx:ro \
-v /etc/hypha/hypha.yaml:/etc/hypha/hypha.yaml:ro
```

```yaml
logs:
  enabled: true
  journald: false
  files:
    - {path: /host/log/nginx/*.log, service: nginx, source: nginx}
```

Mit `-e` übergebene Werte für `HYPHA_API_KEY` und `HYPHA_URL` haben Vorrang vor der Datei.

## Was sich in einem Container ändert

- Updates kommen mit dem Image (`docker pull` einer neuen Version), nie vom Agent selbst.
- Remote-Aktionen auf den Diensten des Hosts sind nicht verfügbar: Das Image enthält kein `systemctl`.
- Private Synthetic-Tests, SNMP, Inventar und Integrationen funktionieren wie auf einem Host; ihre Einstellungen werden in `/etc/hypha/conf.d/` eingebunden.

## OpenTelemetry- und StatsD-Relay

Mit `--network host` erreichen die Anwendungen des Hosts das OTLP-Relay des Agents unter `127.0.0.1:4318` und StatsD unter `127.0.0.1:8125/udp`. Aktivieren Sie `otlp.enabled: true` in der eingebundenen Konfiguration. Siehe [Traces](/de/docs/traces/).
