---
id: incidents
path: /de/docs/incidents/
title: Incidents und Postmortems
nav: Incidents
section: Alarmieren und handeln
order: 43
updated: 2026-11-19
description: Einen Incident in HYPHA deklarieren und verfolgen, seine Timeline führen, die Öffentlichkeit informieren und dann die KI von S33D das Postmortem entwerfen lassen.
lead: Deklarieren, verfolgen, lösen, lernen. Die Timeline füllt sich selbst, und die KI schreibt den ersten Entwurf des Postmortems.
---
## Einen Incident deklarieren

- Aus der Ansicht Probleme: **Einen Incident eröffnen** bei einem Alarm. Titel, Schweregrad (aus der Priorität übernommen) und Link zum Monitor sind ausgefüllt, und die Timeline beginnt mit dem Verlauf der Gruppe.
- Von der Seite **Incidents**: Titel, Schweregrad von 1 bis 5, Verantwortlicher, Auswirkung auf Kunden.

Jeder Incident erhält eine Nummer innerhalb des Workspace.

## Verfolgen

- **Status** und **Schweregrad** lassen sich ändern; jede Änderung geht in die Timeline.
- **Timeline**: Notizen des Teams, öffentliche Updates und, solange der Incident offen ist, jeder Zustandswechsel der verknüpften Monitore.
- **Links** zu Monitoren, Hosts, Services.
- **Diagramme** der verknüpften Monitore über die Dauer des Incidents.
- **Benachrichtigungen**: Erstellung und Statusänderungen gehen an die Incident-Kanäle des Workspace.

## Die Öffentlichkeit informieren

Verknüpfen Sie den Incident mit einer oder mehreren [Statusseiten](/de/docs/status-pages/): Sein Titel, Status und seine öffentlichen Updates erscheinen dort, ohne interne Daten.

## Das Postmortem

Reiter **Postmortem**, Schaltfläche **Mit KI entwerfen**. HYPHA sammelt die Timeline, die verknüpften Alarme und die Fehlerlogs der betroffenen Hosts während des Incidents, danach schreibt das Modell von S33D in Markdown:

- Zusammenfassung, Auswirkung, Timeline;
- Grundursache;
- was funktioniert hat, was nicht;
- Maßnahmen als Tabelle: Maßnahme, Verantwortlicher, Fälligkeitsdatum.

Der Text bleibt bearbeitbar. Der Entwurf wird in der Timeline vermerkt. Die Anzahl der KI-Entwürfe hängt vom Tarif ab: siehe [Preise](/de/pricing/).
