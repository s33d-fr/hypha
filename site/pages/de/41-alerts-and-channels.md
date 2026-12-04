---
id: alerts
path: /de/docs/alerts-and-channels/
title: Alarme, Ansicht Probleme und Benachrichtigungskanäle
nav: Alarme und Kanäle
section: Alarmieren und handeln
order: 41
updated: 2026-11-21
description: "Die Ansicht Probleme von HYPHA, Quittierung, Prioritäten, Eskalationen und die dreizehn Benachrichtigungskanäle: E-Mail, Push-Benachrichtigungen, Webhook, Slack, Teams, Telegram, Discord, Google Chat, Mattermost, ntfy, PagerDuty, Opsgenie, GLPI."
lead: Eine einzige Liste dessen, was nicht stimmt, nach Priorität sortiert, und Benachrichtigungen, die dort ankommen, wo das Team arbeitet.
---
## Die Ansicht Probleme

Oben in der Seitenleiste listet **Probleme** jede Monitor-Gruppe des Workspace auf, die nicht OK ist, sortiert nach Priorität und dann nach Alter. Die Zahl der nicht quittierten Probleme bleibt in der Seitenleiste sichtbar.

Pro Zeile: Priorität, Zustand, Monitor, Gruppe, Host, Wert, bisherige Dauer, Quittierung, letzte Benachrichtigung. Aktionen:

- **Quittieren**, mit Kommentar: Erneute Benachrichtigungen und Eskalationen enden; eine Rückkehr zu OK hebt die Quittierung auf. Mehrfachauswahl quittiert gesammelt.
- **Erklären**: Die KI von S33D beschreibt die wahrscheinliche Ursache (siehe [Erklären und reparieren](/de/docs/explain-and-repair/)).
- **In ein Wartungsfenster setzen** (siehe [Wartungsfenster](/de/docs/downtimes/)).
- **Einen Incident eröffnen**, vorausgefüllt mit dem Monitor, der Gruppe und ihrem Verlauf (siehe [Incidents](/de/docs/incidents/)).

Filter: Priorität, Zustand, quittiert oder nicht, durch ein Wartungsfenster oder eine Abhängigkeit zurückgehalten, Freitext.

## Prioritäten

| Priorität | Farbe | Empfohlene Verwendung |
|---|---|---|
| P1 | rot | Dienst für Kunden ausgefallen |
| P2 | orange | sich verschärfende Störung oder Störung einer Funktion |
| P3 | gelb | Beeinträchtigung, die noch am selben Tag zu behandeln ist |
| P4 | blau | einzuplanen |
| P5 | grau | Information |

## Benachrichtigungskanäle

**Einstellungen › Benachrichtigungskanäle** (Rolle Administrator). Jeder Kanal hat eine Schaltfläche **Test senden**.

| Kanal | Einstellungen |
|---|---|
| E-Mail | eine oder mehrere Adressen; schlichte HTML-Nachricht mit Zustand, Wert, Schwellenwert, Link zum Monitor und zur Erklärung sowie den letzten Logzeilen des Hosts |
| Push-Benachrichtigungen | alle Mitglieder des Workspace oder ausgewählte Mitglieder; Benachrichtigung auf den Smartphones und Computern, die sie aktiviert haben, mit dem Link zum Problem und seiner Erklärung sowie einer Schaltfläche **Quittieren** (siehe [Mobile App](/de/docs/mobile-app/)) |
| Webhook | Adresse und Header; JSON-Body `{monitor, group, state, value, message, url}` |
| Slack, Microsoft Teams, Google Chat, Discord, Mattermost | Adresse des eingehenden Webhooks |
| Telegram | Bot-Token und Chat-Kennung |
| ntfy | Server, Topic, optionaler Token |
| PagerDuty | Routing-Schlüssel (Events API v2): auslösen, dann auflösen |
| Opsgenie | API-Schlüssel und Region (EU oder US): erstellen, dann schließen |
| GLPI | Adresse der REST-API, Anwendungs-Token und API-Token eines Benutzers: Ticket bei Alarm eröffnet, bei Erholung gelöst (siehe unten) |

Jedes Senden hat 10 Sekunden Zeit zum Gelingen und zwei Wiederholungen. Die Secrets eines Kanals (Tokens, Schlüssel, Header) werden nie wieder angezeigt.

SMS-Benachrichtigungen, die für die Tarife Pro und Entreprise geplant sind (0,10 € zzgl. MwSt. pro SMS), sind noch nicht freigeschaltet.

### GLPI-Kanal

Ein Alarm eröffnet über die REST-API (`apirest.php`) ein Ticket in [GLPI](https://glpi-project.org); die Erholung löst es.

- **Alarm** (ALERT, WARN, keine Daten): Ein Ticket wird eröffnet, mit dem Monitor und der Gruppe im Titel, gefolgt von einer stabilen Referenz (`[HYPHA-1a2b3c4d5e]`); seine Dringlichkeit folgt der Priorität des Monitors (P1 sehr hoch bis P5 sehr niedrig). Solange dieses Ticket nicht gelöst ist, fügen Erinnerungen, Eskalationen und Verschlechterungen ihm eine **Nachverfolgung** hinzu, statt ein weiteres Ticket zu eröffnen.
- **Erholung**: eine Nachverfolgung „wiederhergestellt“, dann eine **Lösung**: Das Ticket wird „Gelöst“ (das Schließen bleibt bei GLPI und seiner Genehmigungsregel).
- **Test senden**: ein Ticket, das eröffnet und sofort gelöst wird.

Einstellungen: die Adresse (`https://your-glpi/apirest.php` oder die GLPI-Adresse, automatisch ergänzt), der **Anwendungs-Token** (Einrichtung › Allgemein › API: die REST-API aktivieren, dann ein API-Client mit seinem Token) und der **API-Token eines Benutzers** (Einstellungen › Fernzugriffsschlüssel), vorzugsweise ein Dienstkonto mit dem Profil Techniker (berechtigt, Tickets zu erstellen und Nachverfolgungen und Lösungen hinzuzufügen). Optional: Typ (Incident oder Anfrage), Entität, ITIL-Kategorie, Anfragequelle (numerische GLPI-IDs). Die API wird nur mit Tokens angesprochen: kein Login und kein Passwort. Für jedes Senden wird eine Sitzung geöffnet und wieder geschlossen. Ein GLPI in einem privaten Netzwerk wird nur erreicht, wenn der Workspace private Ziele zulässt (Selbst-Hosting).

Getestet gegen GLPI 12.0.2 (offizielles Image, MariaDB 11.4): Ticket mit Dringlichkeit „sehr hoch“ für einen P1-Monitor eröffnet, Nachverfolgung durch die Erinnerung hinzugefügt, Nachverfolgung und Lösung bei Erholung (Status „Gelöst“), Kanaltest, abgelehnter Token (der Fehler `ERROR_GLPI_LOGIN_USER_TOKEN` unverändert angezeigt).

## Eskalationen

In den Optionen eines Monitors: Bleibt eine Gruppe nach einer Frist (zum Beispiel 15 Minuten) nicht OK und nicht quittiert, benachrichtigt HYPHA andere Kanäle mit ihrer eigenen Nachricht. Mehrere Stufen können aufeinander folgen.

## Geplante Berichte

**Einstellungen › Berichte** sendet per E-Mail nach dem gewählten Zeitplan:

- eine **Zusammenfassung**: Verfügbarkeit der Hosts, Alarme nach Priorität, lauteste Monitore, Dauer der Probleme, SLOs, Incidents, aufgetauchte oder verschwundene Hosts, ausstehende Sicherheitsupdates, innerhalb von 30 Tagen zu erneuernde Zertifikate;
- den **SLO-Status**;
- ein **Dashboard**, als Werte und kleine Diagramme dargestellt.

Jeder Bericht hat eine Vorschau und eine Schaltfläche zum sofortigen Senden.
