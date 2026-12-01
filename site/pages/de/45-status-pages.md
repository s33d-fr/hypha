---
id: status-pages
path: /de/docs/status-pages/
title: Öffentliche Statusseiten
nav: Statusseiten
section: Alarmieren und handeln
order: 45
updated: 2026-11-19
description: "Eine Statusseite mit HYPHA veröffentlichen: Komponenten aus Monitoren, Synthetic-Tests und SLOs, Verfügbarkeit über 90 Tage, Incidents und Wartungsfenster."
lead: Eine öffentliche Seite, die sich selbst aktuell hält, ohne je einen Maschinennamen oder einen internen Wert zu zeigen.
---
{{video:6-tableaux-et-statut}}

## Eine Seite anlegen

**Einstellungen › Statusseiten** (Rolle Administrator):

1. ein Titel, eine Beschreibung und eine kurze Adresse (`slug`);
2. Komponenten, ausgewählt aus Monitoren, Synthetic-Tests, SLOs und Hosts, in Gruppen angeordnet;
3. Veröffentlichung.

Die Seite liegt unter `https://hypha.s33d.fr/status/?p=<slug>`. Sie folgt dem hellen oder dunklen Theme des Besuchers.

## Was sie zeigt

- Ein Gesamtbanner: betriebsbereit, beeinträchtigt, Teilausfall, Totalausfall, Wartung.
- Jede Komponente und ihr Balken für die letzten 90 Tage; beim Überfahren eines Tages erscheint seine Verfügbarkeit.
- Laufende Incidents, dann der Verlauf über 90 Tage, mit ihren öffentlichen Updates.
- Aktive Wartungsfenster und die der nächsten 7 Tage.

## Wie der Zustand berechnet wird

| Quelle | Regel |
|---|---|
| Monitor | OK: betriebsbereit · Warnung: beeinträchtigt · Alarm: Teilausfall, oder Totalausfall bei Priorität P1 |
| Aktives Wartungsfenster | Wartung |
| Synthetic-Test | sein letztes Ergebnis |
| SLO | Ziel verfehlt: Teilausfall |

Die tägliche Verfügbarkeit wird wie bei einem Monitor-SLO berechnet. Die Seite wird 30 Sekunden lang zwischengespeichert. Sie zeigt keinen Hostnamen, keinen Wert und keine Abfrage: nur die Komponentennamen, die Sie gewählt haben.

Die Anzahl der Seiten hängt vom Tarif ab: siehe [Preise](/de/pricing/).
