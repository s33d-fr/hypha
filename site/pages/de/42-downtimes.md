---
id: downtimes
path: /de/docs/downtimes/
title: Geplante Wartungsfenster
nav: Wartungsfenster
section: Alarmieren und handeln
order: 42
updated: 2026-11-19
description: Monitore, Hosts oder Tags in HYPHA einmalig oder nach Zeitplan in ein Wartungsfenster setzen, ohne den Verlauf zu verlieren.
lead: Während eines Wartungsfensters wertet HYPHA weiter aus und zeichnet auf, benachrichtigt aber niemanden.
---
## Was ein Wartungsfenster bewirkt

- Erfasste Monitore werden ausgewertet und ihre Zustände aufgezeichnet; es geht keine Benachrichtigung hinaus.
- Die betroffenen Gruppen tragen in der Ansicht Probleme die Markierung „Wartungsfenster“.
- Am Ende benachrichtigt eine Gruppe, die noch nicht OK ist, normal, einmalig.
- Ein Ereignis markiert Beginn und Ende.
- Auf einer Statusseite zeigt eine Komponente im Wartungsfenster dies an.

## Geltungsbereich

- **Monitore**: eine Liste oder alle.
- **Tags**: Die Gruppe oder der Host muss alle angegebenen Tags tragen (`env:preprod`, `role:db`).
- **Gruppen**: bestimmte Gruppen (`host:web-02`).

## Dauer und Wiederholung

- Einmalig: jetzt für eine Dauer (1 h, 4 h, 1 Tag oder benutzerdefiniert) oder zwischen zwei Daten.
- Jeden Tag, jede Woche (gewählte Tage) oder jeden Monat (Tag des Monats), zu einer bestimmten Uhrzeit, für eine Dauer, in der gewählten Zeitzone, bis zu einem optionalen Enddatum.

## Wo man es einstellt

- Seite **Wartungsfenster**: Liste (aktive zuerst), Anlegen mit einer Vorschau der betroffenen Monitore.
- Eine Host-Seite: **In ein Wartungsfenster setzen** (1 h, 4 h, 1 Tag, benutzerdefiniert).
- Eine Monitor-Seite und eine Zeile der Ansicht Probleme.
- Über die API: `POST /api/v1/downtimes` mit `{"duration_s": 3600, …}` beginnt sofort (siehe [API](/de/docs/api/)).
