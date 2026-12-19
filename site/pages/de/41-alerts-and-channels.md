---
id: alerts
path: /de/docs/alerts-and-channels/
title: Alarme, Ansicht Probleme und Benachrichtigungskanäle
nav: Alarme und Kanäle
section: Alarmieren und handeln
order: 41
updated: 2026-12-19
description: "Die Ansicht Probleme von HYPHA, Quittierung, Prioritäten, Eskalationen, die Benachrichtigungskanäle (E-Mail, Push-Benachrichtigungen, Webhook, Slack, Teams, Telegram, Discord, Google Chat, Mattermost, ntfy, PagerDuty, Opsgenie) und die Ticket-Tools: GLPI, ServiceNow, Jira, iTop, Znuny, Redmine."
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
| GLPI, ServiceNow, Jira, iTop, Znuny, Redmine | Ticket-Tools, angebunden unter Einstellungen › Ticketverwaltung (siehe unten) |

Jedes Senden hat 10 Sekunden Zeit zum Gelingen und zwei Wiederholungen. Die Secrets eines Kanals (Tokens, Schlüssel, Header) werden nie wieder angezeigt.

SMS-Benachrichtigungen, die für die Tarife Pro und Entreprise geplant sind (0,10 € zzgl. MwSt. pro SMS), sind noch nicht freigeschaltet.

### Ticket-Tools

Einstellungen › **Ticketverwaltung** bindet GLPI, ServiceNow, Jira (Cloud oder Data Center, Jira Service Management inbegriffen), iTop, Znuny (oder OTRS Community) und Redmine an. HYPHA eröffnet dort drei Arten von Tickets:

- **Probleme**: Das Tool wird als Kanal zu den Monitoren hinzugefügt, die Tickets eröffnen sollen. Ein Ticket pro Monitor und Gruppe, solange es nicht gelöst ist. Standardmäßig eröffnet nur ein Alarm eines; die Einstellung „Warnung und Alarm“ nimmt Warnungen und fehlende Daten hinzu.
- **Gemeldete Incidents**: Das Kästchen **Incidents** eines Tools eröffnet dort für jeden gemeldeten Incident ein Ticket (siehe [Incidents](/de/docs/incidents/)), unabhängig von seinem Schweregrad. Jede Statusänderung schreibt eine Notiz hinein; wird der Incident gelöst, wird auch das Ticket gelöst. Die Tickets eines Incidents werden auf seiner Seite angezeigt.
- **Wartungsfenster**: Mit dem Kästchen für Wartungsfenster wird jedes geplante Wartungsfenster zu einem **Change** (siehe [Wartungsfenster](/de/docs/downtimes/)), mit seinem Zeitfenster. Eine Änderung schreibt eine Notiz hinein; das Ende des Fensters oder das Löschen des Wartungsfensters schließt ihn (ServiceNow und iTop: nur eine Notiz, das Schließen eines Change bleibt bei ihrem Change-Prozess). Ein Wartungsfenster, das bei seiner Erstellung schon vorbei ist, eröffnet nichts; ein wiederkehrendes Wartungsfenster eröffnet einen einzigen Change.

Der Titel trägt eine stabile Referenz (`[HYPHA-1a2b3c4d5e]`), die auch in das Korrelationsfeld von ServiceNow und als Jira-Label geschrieben wird. Weitere Benachrichtigungen (Erinnerung, Eskalation, Instabilität, Wiederholung) schreiben eine Notiz in das offene Ticket. Bei der Erholung löst HYPHA das Ticket und liest es dann erneut: Eine Lösung, die das Tool nicht übernommen hat, wird als Fehler angezeigt.

**Abgleich**: Alle zwei Minuten liest HYPHA jedes offene Ticket erneut. Nummer, Status und zugewiesene Person werden am Problem, am Incident und unter Einstellungen › Ticketverwaltung angezeigt. Ein im Tool von Hand geschlossenes Ticket schließt nie den Alarm; eine Erholung, die nicht übermittelt werden konnte, wird bei diesem erneuten Lesen nachgeholt.

Nichts geht verloren, wenn das Tool nicht erreichbar ist: Die Anfrage wartet in der Warteschlange von HYPHA und wird nach 1, 2, 5, 15, 30 und dann 60 Minuten (oder nach der vom Tool verlangten Frist) 24 Stunden lang erneut versucht. Vor jeder Erstellung sucht HYPHA die Referenz im Tool: Ein nach der Erstellung abgebrochenes Senden übernimmt das bestehende Ticket, statt ein zweites zu eröffnen. **Test senden** eröffnet ein Ticket, schreibt eine Notiz hinein und löst es sofort.

| Tool | Zugang | Was HYPHA tut |
|---|---|---|
| GLPI | Adresse der REST-API (`apirest.php`), Anwendungs-Token, API-Token eines Benutzers (Einstellungen › Fernzugriffsschlüssel), vorzugsweise ein Dienstkonto mit dem Profil Techniker | Ticket (Incident oder Anfrage), Nachverfolgungen, Lösung (Status „Gelöst“); Wartungsfenster als Change, am Ende gelöst. Dringlichkeit nach der Priorität des Monitors. Optional: Entität, ITIL-Kategorie, Anfragequelle |
| ServiceNow | Adresse der Instanz, Konto und Passwort oder OAuth-Client; Rolle itil | Incident, Arbeitsnotizen, einstellbarer Lösungszustand und Lösungscode (leerer Code: ein aktiver Code der Instanz); Wartungsfenster als Change Request (`change_request`, einstellbarer Typ), Notiz am Ende |
| Jira | Adresse der Site, API-Token (Cloud) oder persönlicher Zugriffstoken (Data Center), Projektschlüssel | Ticket des gewählten Typs (optionale Typen für Incidents und Wartungsfenster), Kommentare, Transition zu einem erledigten Status |
| iTop | Adresse, Konto mit dem Profil „REST Services User“, Organisation, Team und Agent | Benutzeranfrage (oder Incident, einstellbare Klasse), privates Log; bei der Erholung Zuweisung an Team und Agent (iTop löst keine neue Anfrage), dann Lösung; Wartungsfenster als normaler Change, Notiz am Ende, das Schließen bleibt beim Change-Prozess |
| Znuny | Adresse mit `/otrs` am Ende, Agent und Passwort, bestehender Kundenbenutzer, aus der Vorlage GenericTicketConnectorREST importierter Webservice | Ticket in der gewählten Queue mit einem internen Artikel, danach interne Artikel, einstellbarer Schließstatus („closed successful“); Wartungsfenster als Ticket des gewählten Typs. Das erneute Lesen läuft über eine Znuny-Sitzung: Das Passwort steht nie in einer Adresse |
| Redmine | Adresse, API-Schlüssel (REST-Webservice aktiviert), Projekt | Ticket des gewählten Trackers, Notizen, geschlossener Status; Wartungsfenster als Ticket mit den Daten des Fensters |

GLPI, iTop, Znuny und Redmine akzeptieren eine http-Adresse für ein Tool in Ihrem Netzwerk; ServiceNow und Jira verlangen https. Ein Tool in einem privaten Netzwerk wird nur erreicht, wenn der Workspace private Ziele zulässt (Selbst-Hosting).

Im Dezember 2026 getestet mit Jira Cloud, einer ServiceNow-Entwicklerinstanz (Konto nur mit der Rolle itil), GLPI 12.0.3, iTop 3.2.2, Znuny 7.3.8 und Redmine 6.1.7: jeweils Test des Kanals, gemeldeter Incident eröffnet und dann gelöst, Wartungsfenster als Change eröffnet und dann geschlossen, im Tool vorgenommene und dann zurückgelesene Zuweisung. Jira: Ein echter Alarm hat binnen 30 Sekunden ein Ticket eröffnet, und ein von Hand geschlossenes Ticket wurde zurückgelesen, ohne den Alarm zu schließen. ServiceNow: „Solution provided“ gibt es auf dieser Instanz nicht mehr; bleibt das Feld leer, wird der Lösungscode aus den Codes genommen, die die Instanz akzeptiert.

## Eskalationen

In den Optionen eines Monitors: Bleibt eine Gruppe nach einer Frist (zum Beispiel 15 Minuten) nicht OK und nicht quittiert, benachrichtigt HYPHA andere Kanäle mit ihrer eigenen Nachricht. Mehrere Stufen können aufeinander folgen.

## Geplante Berichte

**Einstellungen › Berichte** sendet per E-Mail nach dem gewählten Zeitplan:

- eine **Zusammenfassung**: Verfügbarkeit der Hosts, Alarme nach Priorität, lauteste Monitore, Dauer der Probleme, SLOs, Incidents, aufgetauchte oder verschwundene Hosts, ausstehende Sicherheitsupdates, innerhalb von 30 Tagen zu erneuernde Zertifikate;
- den **SLO-Status**;
- ein **Dashboard**, als Werte und kleine Diagramme dargestellt.

Jeder Bericht hat eine Vorschau und eine Schaltfläche zum sofortigen Senden.
