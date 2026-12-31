---
id: mobile
path: /de/docs/mobile-app/
title: "HYPHA auf Ihrem Smartphone: installierbare App und Push-Benachrichtigungen"
nav: Mobile App
section: Alarmieren und handeln
order: 47
updated: 2026-12-30
description: HYPHA als App auf Android, auf dem iPhone (iOS 16.4 oder neuer) oder auf einem Computer installieren, Push-Benachrichtigungen aktivieren, einen Alarm erhalten, die Ursache lesen und aus der Benachrichtigung heraus bestätigen.
lead: Eine Bereitschafts-App, aus den Stores oder direkt aus dem Browser. HYPHA wird aus dem Browser installiert, klingelt auf Ihrem Smartphone, öffnet das Problem mit der Erklärung seiner Ursache und wird mit einem Tippen bestätigt.
---
## Aus dem App Store oder von Google Play

Die HYPHA-App gibt es im [App Store](https://apps.apple.com/app/id6844237104) (iPhone) und bei [Google Play](https://play.google.com/store/apps/details?id=fr.s33d.hypha) (Android). Sie zeigt Probleme, deren Ursache und Ihre Hosts, bestätigt Alarme und empfängt Benachrichtigungen, die nur für Ihr Telefon verschlüsselt sind. Ab Version 1.1 öffnet der Tab **Erkunden** die übrigen Seiten Ihres HYPHA: Metriken, Logs, Monitore, Incidents, Dashboards und Einstellungen.

Behalten Sie beim ersten Start hypha.s33d.fr bei oder tippen Sie auf **Anderer Server**, um die Adresse Ihres eigenen Servers einzugeben, und melden Sie sich an. Der Rest dieser Seite beschreibt die Installation aus dem Browser.

## HYPHA installieren

Die HYPHA-Oberfläche lässt sich als App installieren: ein Symbol auf dem Startbildschirm, ein eigenes Fenster, das direkt auf **Probleme** öffnet, Verknüpfungen zu Problemen und Incidents (langes Drücken auf das Symbol, unter Android und auf Computern).

### Android

1. Öffnen Sie https://hypha.s33d.fr in Chrome (oder Edge, Samsung Internet) und melden Sie sich an.
2. Menü **⋮** › **App installieren** (je nach Version: **Zum Startbildschirm hinzufügen**). Die Schaltfläche **HYPHA installieren** unter **Einstellungen › Profil** tut dasselbe, wenn der Browser es anbietet.
3. Öffnen Sie HYPHA über sein Symbol.

### iPhone und iPad (iOS 16.4 oder neuer)

Auf iPhone und iPad funktionieren Benachrichtigungen nur in der App, die zum Home-Bildschirm hinzugefügt wurde, nicht in einem Safari-Tab.

1. Öffnen Sie https://hypha.s33d.fr in **Safari**.
2. Schaltfläche **Teilen** › **Zum Home-Bildschirm** › **Hinzufügen**.
3. Öffnen Sie HYPHA über das neue Symbol, melden Sie sich an und aktivieren Sie dann die Benachrichtigungen (unten).

### Computer

In Chrome oder Edge erscheint das Installationssymbol am Ende der Adressleiste (oder Menü › **HYPHA installieren**). Firefox und Safari auf dem Desktop erhalten Push-Benachrichtigungen auch in einem Tab, ohne Installation.

## Benachrichtigungen auf einem Gerät aktivieren

Unter **Einstellungen › Profil**, Block **Push-Benachrichtigungen auf diesem Gerät**:

1. **Benachrichtigungen auf diesem Gerät aktivieren**: Der Browser fragt nach der Berechtigung; stimmen Sie zu.
2. **Test senden**: Innerhalb von Sekunden trifft eine „HYPHA · Testbenachrichtigung“ ein.

**Meine Geräte** listet die für Ihr Konto angemeldeten Geräte auf (letztes erfolgreiches Senden, letzter Fehler); **Entfernen** meldet eines ab. Höchstens zehn Geräte pro Person. Ein Gerät gehört einer Person, nicht einem Workspace: Es erhält die Kanäle jedes Workspace, der diese Person nennt. Das **Abmelden** von HYPHA meldet das Gerät ab, damit ein gemeinsam genutztes Gerät Ihre Alarme nicht mehr erhält.

Wurden Benachrichtigungen einmal abgelehnt, fragt der Browser nicht erneut: Erlauben Sie sie in den Website-Einstellungen (Schloss in der Adressleiste oder Einstellungen › Benachrichtigungen des Smartphones) und kehren Sie dann zu Ihrem Profil zurück.

## Der Kanal „Push-Benachrichtigungen“

Ein Administrator legt den Kanal unter **Einstellungen › Benachrichtigungskanäle** › **Neuer Kanal** an, Typ **Push-Benachrichtigungen**:

- **Alle Mitglieder des Workspace** oder **Ausgewählte Mitglieder**;
- jeder Empfänger erhält die Nachricht auf den Geräten, die er aktiviert hat; ein aus dem Workspace entferntes Mitglied erhält nichts mehr;
- verknüpfen Sie den Kanal wie jeden anderen mit Monitoren (oder Eskalationen); **Test senden** nennt Ihnen, an wie viele Geräte der Test ging.

## Die Benachrichtigung

- **Titel**: Zustand, Priorität und Monitor, zum Beispiel „Alarm · P1 · Datenträger fast voll“; eine Erinnerung, eine Eskalation oder ein flatternder Monitor weisen zuerst darauf hin.
- **Text**: der Host und die Nachricht des Monitors (höchstens 400 Zeichen).
- **Tippen auf die Benachrichtigung** öffnet HYPHA auf **Probleme**, im Workspace des Problems, mit der **Erklärung der Ursache** durch die KI von S33D (sofern sie für den Workspace aktiv ist).
- **Bestätigen** (Android und Computer) bestätigt das Problem, ohne die App zu öffnen, mit der Sitzung Ihres Browsers: In die Benachrichtigung wird kein Token gelegt. Sie benötigen mindestens die Rolle **Mitglied** im Workspace. Ist Ihre Sitzung abgelaufen, sagt die Benachrichtigung es: Öffnen Sie HYPHA, melden Sie sich erneut an und bestätigen Sie dann. iPhone und iPad zeigen bei diesen Benachrichtigungen keine Schaltflächen: Tippen Sie darauf und bestätigen Sie dann unter **Probleme**.
- Die Rückkehr zu OK ersetzt die Alarmbenachrichtigung; eine Erinnerung lässt das Gerät erneut klingeln.

## Datenschutz und Grenzen

- Die Nachricht wird für das Gerät verschlüsselt (RFC 8291), bevor sie hinausgeht: Der Push-Dienst des Browsers (Google für Chrome und Android, Apple, Mozilla, Microsoft) transportiert sie, ohne sie lesen zu können.
- Der Push-Dienst bewahrt eine Nachricht 24 Stunden auf, solange das Gerät offline ist. Treten in dieser Zeit ein Alarm und seine Erholung auf, wird nur der letzte Zustand zugestellt.
- Unter Android braucht verlässliche Bereitschaft, dass der Energiesparmodus den Browser nicht ausbremst (Einstellungen › Apps › Chrome › Akku › Unbeschränkt).
- Ohne Netzwerk zeigt die App eine Seite „HYPHA ist offline“; sie behält keine Daten auf dem Gerät, nur die Dateien der Oberfläche, die bei jedem HYPHA-Update erneuert werden.

## Selbst gehostet

Push-Benachrichtigungen brauchen einen VAPID-Schlüssel, der zu Ihrem Server gehört:

```bash
docker compose exec api python -m hypha vapid-key
```

Fügen Sie die ausgegebene Zeile (`HYPHA_VAPID_PRIVATE_KEY=…`) der Datei `.env` hinzu und führen Sie dann `docker compose up -d` aus. Eine Änderung dieses Schlüssels zwingt jeden Benutzer, die Benachrichtigungen auf seinen Geräten erneut zu aktivieren. `HYPHA_VAPID_SUBJECT` (optional) teilt den Push-Diensten den Kontakt des Betreibers mit (`mailto:` oder `https:`); standardmäßig die öffentliche Adresse von HYPHA.

Die Oberfläche muss über HTTPS mit einem Zertifikat bereitgestellt werden, dem die Geräte vertrauen (ein selbstsigniertes Zertifikat verhindert den Service Worker), und der Server muss die Push-Dienste der Browser über HTTPS erreichen (`fcm.googleapis.com`, `web.push.apple.com`, `updates.push.services.mozilla.com`, `*.notify.windows.com`).
