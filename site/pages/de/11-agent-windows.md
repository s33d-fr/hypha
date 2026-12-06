---
id: agent-windows
path: /de/docs/agent-windows/
title: Agent unter Windows installieren
nav: Windows
section: Agent installieren
order: 11
updated: 2026-11-19
description: hypha-agent unter Windows und Windows Server mit einem PowerShell-Befehl installieren; Dienst, Ereignisprotokolle, Update und Deinstallation.
lead: Ein Windows-Dienst, "Hypha Agent", der Leistungsindikatoren, Ereignisprotokolle und Dienste ausliest.
---
## Voraussetzungen

- Windows Server 2016 oder neuer, oder Windows 10 und 11, 64-Bit (amd64).
- PowerShell, **als Administrator** ausgeführt.
- Ausgehender HTTPS-Zugriff auf `hypha.s33d.fr`. Der Agent öffnet keinen Port.
- Ein Ingestion-Schlüssel (**Einstellungen › API-Schlüssel**).

## Installation mit einem Befehl

```powershell
[Net.ServicePointManager]::SecurityProtocol = [Net.ServicePointManager]::SecurityProtocol -bor 3072; $env:HYPHA_API_KEY='hph_your_key'; iwr -useb https://hypha.s33d.fr/install/install.ps1 | iex
```

Der Anfang der Zeile aktiviert TLS 1.2, das PowerShell 5.1 unter Windows Server 2016 und 2019 standardmäßig fehlt. Die Seite **Einstellungen › Agent installieren** liefert diesen Befehl fertig zum Einfügen.

Das Skript lädt `hypha-agent.exe` nach `C:\Program Files\Hypha` herunter, prüft die SHA-256-Summe, schreibt `C:\ProgramData\Hypha\hypha.yaml`, installiert dann den Dienst **Hypha Agent** (Kurzname `HyphaAgent`) und startet ihn: automatischer Start, Konto LocalSystem, Neustart bei Fehler.

Die Variablen `HYPHA_URL`, `HYPHA_TAGS`, `HYPHA_HOSTNAME`, `HYPHA_LANG`, `HYPHA_FORCE_CONF` und `HYPHA_TLS_PIN` (über `curl.exe`, Windows Server 2019 und neuer) funktionieren wie unter [Linux](/de/docs/agent-linux/#installation-mit-einem-befehl).

## Prüfen

```powershell
& "C:\Program Files\Hypha\hypha-agent.exe" status
& "C:\Program Files\Hypha\hypha-agent.exe" check-config
Get-Service HyphaAgent
```

## Was der Agent standardmäßig erfasst

- CPU, Arbeitsspeicher (einschließlich zugesagtem Speicher), Auslagerungsdatei, Datenträger, E/A, Netzwerk, Prozesse.
- Die Ereignisprotokolle **System** und **Anwendung** (Liste festgelegt und gefiltert über `logs.windows_eventlog`, siehe [Windows](/de/docs/windows/)).
- Leistungsindikatoren und WMI-Abfragen nach Ihrer Wahl, Active-Directory-Domänencontroller und DNS-Server: siehe [Windows](/de/docs/windows/).
- Dienste: Ein beendeter Dienst mit automatischem Start wird unter Windows Server gemeldet. Update-Dienste, die bekanntermaßen von selbst enden, sind ausgenommen; ergänzen Sie Ihre eigenen in `checks.windows_services_exclude`.
- Ausstehende Windows-Updates, Uhrzeit (`w32tm`), Zertifikate des Computerspeichers.
- IIS, SQL Server, Exchange und Hyper-V, sofern vorhanden. Siehe [Integrationen](/de/docs/integrations/) und [Virtualisierung](/de/docs/virtualization/).

Auf einer Desktop-Edition werden beendete Dienste standardmäßig nicht gemeldet: Setzen Sie `checks.windows_auto_services: always`, um sie zu verfolgen.

## Antivirensoftware

Manche Antivirenprodukte halten den ersten Start einer ihnen unbekannten ausführbaren Datei an oder verweigern ihn. Schlägt eine Installation oder ein Update mit „Zugriff verweigert“ fehl, erlauben Sie `C:\Program Files\Hypha\hypha-agent.exe`. Bei einem automatischen Update wartet der Agent bis zu 3 Minuten, bis die neue Binärdatei antwortet; andernfalls behält er die alte und versucht es eine Stunde später erneut, höchstens dreimal.

## Aktualisieren

Führen Sie den Installationsbefehl erneut aus oder lassen Sie die Flotte sich mit `auto_update: true` selbst aktualisieren: siehe [Flotte und Updates](/de/docs/fleet/).

## Deinstallieren

```powershell
$env:HYPHA_UNINSTALL='1'; iwr -useb https://hypha.s33d.fr/install/install.ps1 | iex
```

Der Dienst und die Binärdatei werden entfernt. `C:\ProgramData\Hypha` (Konfiguration und Zustand) bleibt bestehen.
