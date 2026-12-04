---
id: slos
path: /nl/docs/slos/
title: Service level objectives (SLO’s)
nav: SLO’s
section: Alarmeren en handelen
order: 44
updated: 2026-11-19
description: Definieer SLO’s in HYPHA, vanuit een monitor of vanuit twee metriekqueries, en volg het foutbudget en de verbruikssnelheid.
lead: Een numeriek doel, een foutbudget en een alarm wanneer het te snel smelt.
---
## Twee manieren om te meten

- **Vanuit een monitor**: het aandeel van de tijd dat hij OK was. Een waarschuwing of geen gegevens tellen als OK, een alarm als slecht. Tijd vóór het aanmaken van de monitor wordt niet meegeteld.
- **Vanuit twee queries**: de verhouding tussen “goed” en “totaal”, bijvoorbeeld verzoeken zonder fout ten opzichte van alle verzoeken. Zonder verzoek over het venster is de SLI 100%.

Instellingen: doel (bijvoorbeeld 99,9%), optionele waarschuwingsdrempel, venster van 7, 30 of 90 dagen.

## Wat HYPHA berekent

- **SLI**: de over het venster gemeten waarde.
- **Resterend foutbudget**: (SLI − doel) ÷ (100 − doel), als percentage.
- **Verbruikssnelheid** over 1 uur en 6 uur: 1 betekent dat het budget precies aan het einde van het venster op is.
- **Status**: goed, waarschuwing, doel gemist.

Een SLO-pagina tekent de cumulatieve SLI met de doellijn. De dashboardwidget `slo` en het rapport “SLO” hergebruiken deze waarden.

## Alarmeren

Een monitor `slo` slaat alarm wanneer het resterende budget onder een drempel zakt, of wanneer de verbruikssnelheid over 1 u of 6 u een drempel overschrijdt. Een SLO kan ook een component van een [statuspagina](/nl/docs/status-pages/) zijn: een gemist doel verschijnt daar als “gedeeltelijke storing”.
