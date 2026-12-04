---
id: downtimes
path: /sv/docs/downtimes/
title: Schemalagda driftstopp
nav: Driftstopp
section: Larma och agera
order: 42
updated: 2026-11-19
description: Sätt övervakare, värdar eller taggar i driftstopp i HYPHA, en gång eller enligt ett schema, utan att förlora historik.
lead: Under ett driftstopp fortsätter HYPHA att utvärdera och registrera, men aviserar ingen.
---
## Vad ett driftstopp gör

- Täckta övervakare utvärderas och deras tillstånd registreras; ingen avisering går ut.
- De berörda grupperna bär märket ”driftstopp” i vyn Problem.
- Vid slutet aviserar en grupp som fortfarande inte är OK som vanligt, en gång.
- En händelse markerar början och slutet.
- På en statussida visar en komponent i driftstopp det.

## Omfång

- **Övervakare**: en lista, eller alla.
- **Taggar**: gruppen eller värden måste ha alla angivna taggar (`env:preprod`, `role:db`).
- **Grupper**: specifika grupper (`host:web-02`).

## Varaktighet och upprepning

- En gång: nu under en viss tid (1 h, 4 h, 1 dag eller anpassad), eller mellan två datum.
- Varje dag, varje vecka (valda dagar) eller varje månad (dag i månaden), vid en viss tid, under en viss tid, i vald tidszon, till ett valfritt slutdatum.

## Var du anger det

- Sidan **Driftstopp**: lista (aktiva först), skapande med en förhandsvisning av de övervakare som berörs.
- En värdsida: **Sätt i driftstopp** (1 h, 4 h, 1 dag, anpassat).
- En övervakarsida och en rad i vyn Problem.
- Via API:et: `POST /api/v1/downtimes` med `{"duration_s": 3600, …}` startar direkt (se [API](/sv/docs/api/)).
