---
id: incidents
path: /sv/docs/incidents/
title: Incidenter och efteranalyser
nav: Incidenter
section: Larma och agera
order: 43
updated: 2026-11-19
description: Anmäl och följ en incident i HYPHA, för en tidslinje, informera allmänheten och låt sedan S33D:s AI skriva ett utkast till efteranalysen.
lead: Anmäl, följ, lös, lär. Tidslinjen fyller sig själv och AI:n skriver det första utkastet till efteranalysen.
---
## Anmäla en incident

- Från vyn Problem: **Öppna en incident** på ett larm. Rubriken, allvarlighetsgraden (hämtad från prioriteten) och länken till övervakaren fylls i, och tidslinjen börjar med gruppens historik.
- Från sidan **Incidenter**: rubrik, allvarlighetsgrad från 1 till 5, ansvarig, påverkan på kunderna.

Varje incident får ett nummer inom miljön.

## Följa

- **Status** och **allvarlighetsgrad** kan ändras; varje ändring hamnar i tidslinjen.
- **Tidslinje**: teamets anteckningar, offentliga uppdateringar och, så länge incidenten är öppen, varje tillståndsändring hos de länkade övervakarna.
- **Länkar** till övervakare, värdar, tjänster.
- **Diagram** över de länkade övervakarna under incidentens varaktighet.
- **Aviseringar**: skapande och statusändringar går till miljöns incidentkanaler.

## Informera allmänheten

Länka incidenten till en eller flera [statussidor](/sv/docs/status-pages/): dess rubrik, status och offentliga uppdateringar visas där, utan några interna data.

## Efteranalysen

Fliken **Efteranalys**, knappen **Utkast med AI**. HYPHA samlar tidslinjen, de länkade larmen och de berörda värdarnas fellogga under incidenten, därefter skriver S33D:s modell i Markdown:

- sammanfattning, påverkan, tidslinje;
- grundorsak;
- vad som fungerade, vad som inte gjorde det;
- åtgärder, som tabell: åtgärd, ansvarig, förfallodatum.

Texten förblir redigerbar. Utkastet registreras i tidslinjen. Antalet AI-utkast beror på planen: se [priser](/sv/pricing/).
