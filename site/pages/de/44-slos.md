---
id: slos
path: /de/docs/slos/
title: Service Level Objectives (SLOs)
nav: SLOs
section: Alarmieren und handeln
order: 44
updated: 2026-11-19
description: SLOs in HYPHA aus einem Monitor oder aus zwei Metrikabfragen definieren und Fehlerbudget und Burn Rate verfolgen.
lead: Ein numerisches Ziel, ein Fehlerbudget und ein Alarm, wenn es zu schnell schmilzt.
---
## Zwei Arten zu messen

- **Aus einem Monitor**: der Zeitanteil, in dem er OK war. Eine Warnung oder keine Daten zählen als OK, ein Alarm als schlecht. Zeit vor dem Anlegen des Monitors wird nicht gezählt.
- **Aus zwei Abfragen**: das Verhältnis „guter“ zu „gesamter“ Fälle, zum Beispiel Anfragen ohne Fehler zu allen Anfragen. Gibt es im Zeitfenster keine Anfrage, beträgt der SLI 100 %.

Einstellungen: Ziel (zum Beispiel 99,9 %), optionaler Warnschwellenwert, Zeitfenster von 7, 30 oder 90 Tagen.

## Was HYPHA berechnet

- **SLI**: der über das Zeitfenster gemessene Wert.
- **Verbleibendes Fehlerbudget**: (SLI − Ziel) ÷ (100 − Ziel), als Prozentwert.
- **Burn Rate** über 1 Stunde und 6 Stunden: 1 bedeutet, dass das Budget genau am Ende des Zeitfensters aufgebraucht ist.
- **Zustand**: gut, Warnung, Ziel verfehlt.

Eine SLO-Seite stellt den kumulierten SLI mit der Ziellinie dar. Das Dashboard-Widget `slo` und der Bericht „SLO“ verwenden diese Werte wieder.

## Alarmierung

Ein Monitor `slo` alarmiert, wenn das verbleibende Budget unter einen Schwellenwert fällt oder wenn die Burn Rate über 1 h oder 6 h einen Schwellenwert überschreitet. Ein SLO kann auch Komponente einer [Statusseite](/de/docs/status-pages/) sein: Ein verfehltes Ziel erscheint dort als „Teilausfall“.
