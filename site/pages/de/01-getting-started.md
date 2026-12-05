---
id: getting-started
path: /de/docs/getting-started/
title: Erste Schritte mit HYPHA
nav: Erste Schritte
section: Erste Schritte
order: 2
updated: 2026-11-19
description: HYPHA-Konto anlegen, den ersten Agent installieren und den ersten Alarm erhalten, in zehn Minuten.
lead: Ein Konto, ein Agent, und Ihre ersten Daten treffen innerhalb einer Minute ein. Planen Sie zehn Minuten ein.
---
## 1. Konto anlegen

1. Öffnen Sie [hypha.s33d.fr](https://hypha.s33d.fr) und wählen Sie **Anmelden**.
2. Melden Sie sich mit Ihrem S33D-Konto an oder legen Sie eines an: E-Mail-Adresse oder ein Konto bei Google, Microsoft, Apple, Facebook oder GitHub.
3. Bei der ersten Anmeldung legt HYPHA Ihren **Workspace** im Tarif Découverte an, kostenlos und ohne Kreditkarte.

Ein neuer Workspace enthält:

- einen E-Mail-Benachrichtigungskanal an die Adresse Ihres Kontos;
- sechs Monitore, die mit diesem Kanal verknüpft sind: Host meldet sich nicht, Datenträger fast voll, Arbeitsspeicher ausgelastet, systemd-Unit fehlgeschlagen, Windows-Dienst beendet, Zertifikat läuft bald ab (ihre Namen sind vorerst französisch; benennen Sie sie nach Belieben um).

Sie werden vor einer häufigen Störung gewarnt, ohne etwas einzurichten.

> Müssen Ihre Daten in Ihren eigenen Räumen bleiben? Installieren Sie dieselbe Software auf Ihrem Server: siehe [Selbst hosten](/de/docs/self-hosting/).

## 2. Agent installieren

Öffnen Sie **Einstellungen › Agent installieren**. Die Seite nennt den Befehl für Ihr System und kann den Ingestion-Schlüssel für Sie erstellen (Schaltfläche **Schlüssel erstellen und einfügen**).

Unter Linux:

```bash
curl -fsSL https://hypha.s33d.fr/install/install.sh | sudo HYPHA_API_KEY=hph_your_key bash
```

Unter Windows, in einer PowerShell als Administrator:

```powershell
$env:HYPHA_API_KEY='hph_your_key'; iwr -useb https://hypha.s33d.fr/install/install.ps1 | iex
```

Details je System: [Linux](/de/docs/agent-linux/), [Windows](/de/docs/agent-windows/), [macOS](/de/docs/agent-macos/), [Docker](/de/docs/agent-docker/), [Kubernetes](/de/docs/kubernetes/).

## 3. Ihre Daten ansehen

Innerhalb einer Minute erscheint der Host unter **Infrastruktur**. Die Übersicht zeigt seine Metriken; die Host-Seite zeigt seine Prozesse, Logs, Prüfungen und sein Inventar.

Solange kein Agent verbunden ist, zeigt die Übersicht drei Schritte als Anleitung.

## 4. Einen Alarm erhalten

Die sechs Standard-Monitore überwachen den Host bereits. Für mehr:

- **Monitore › Neuer Monitor › Aus einer Vorlage** bietet mehr als 90 Vorlagen: CPU, Arbeitsspeicher, Datenträger in 48 h voll, Zertifikate, Datenbanken, Clouds, Kubernetes;
- **Einstellungen › Benachrichtigungskanäle** ergänzt Slack, Teams, Telegram, Discord, PagerDuty, einen Webhook und weitere Kanäle;
- die Schaltfläche **Test senden** jedes Kanals prüft, ob er sein Ziel erreicht.

## 5. Ihr Team einladen

Unter **Einstellungen › Mitglieder** laden Sie eine Person per E-Mail-Adresse mit einer Rolle ein: nur lesen, Mitglied, Administrator oder Eigentümer. Die Einladung wird bei der ersten Anmeldung der Person wirksam. Siehe [Konten und Rollen](/de/docs/accounts-and-roles/).

## Nächste Schritte

- Die Software des Hosts anbinden: [Integrationen](/de/docs/integrations/) und [Datenbanken](/de/docs/databases/).
- Netzwerkgeräte überwachen: [SNMP](/de/docs/snmp/).
- Ein Konto bei AWS, Azure, Google Cloud, OVHcloud oder Scaleway auslesen: [Clouds](/de/docs/cloud/).
- Eine Störung verstehen und beheben: [Erklären und reparieren](/de/docs/explain-and-repair/).
