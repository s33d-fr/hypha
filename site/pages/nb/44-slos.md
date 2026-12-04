---
id: slos
path: /nb/docs/slos/
title: Tjenestenivåmål (SLO-er)
nav: SLO-er
section: Varsle og handle
order: 44
updated: 2026-11-19
description: Definer SLO-er i HYPHA, fra en overvåker eller fra to metrikkspørringer, og følg feilbudsjettet og forbruksraten.
lead: Et tallfestet mål, et feilbudsjett og en alarm når det smelter for raskt.
---
## To måter å måle på

- **Fra en overvåker**: andelen tid den var OK. En advarsel eller ingen data teller som OK, en alarm som dårlig. Tiden før overvåkeren ble opprettet telles ikke.
- **Fra to spørringer**: forholdet mellom «gode» og «totalt», for eksempel forespørsler uten feil over alle forespørsler. Uten forespørsler i vinduet er SLI-en 100 %.

Innstillinger: mål (for eksempel 99,9 %), valgfri advarselsterskel, vindu på 7, 30 eller 90 dager.

## Hva HYPHA beregner

- **SLI**: verdien målt over vinduet.
- **Gjenstående feilbudsjett**: (SLI − mål) ÷ (100 − mål), som en prosentandel.
- **Forbruksrate** over 1 time og 6 timer: 1 betyr at budsjettet går tomt akkurat ved slutten av vinduet.
- **Tilstand**: bra, advarsel, mål ikke nådd.

En SLO-side tegner den kumulative SLI-en med målstreken. Widgeten `slo` i dashbord og rapporten «SLO» bruker de samme verdiene på nytt.

## Varsling

En `slo`-overvåker varsler når gjenstående budsjett faller under en terskel, eller når forbruksraten overstiger en terskel over 1 t eller 6 t. En SLO kan også være en komponent på en [statusside](/nb/docs/status-pages/): et mål som ikke er nådd, vises der som «delvis avbrudd».
