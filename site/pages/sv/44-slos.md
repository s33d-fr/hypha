---
id: slos
path: /sv/docs/slos/
title: Servicenivåmål (SLO)
nav: SLO
section: Larma och agera
order: 44
updated: 2026-11-19
description: Definiera SLO i HYPHA, utifrån en övervakare eller två mätvärdesfrågor, och följ felbudgeten och förbrukningstakten.
lead: Ett numeriskt mål, en felbudget och ett larm när den smälter för snabbt.
---
## Två sätt att mäta

- **Utifrån en övervakare**: andelen av tiden den var OK. En varning eller inga data räknas som OK, ett larm som dåligt. Tid före övervakarens skapande räknas inte.
- **Utifrån två frågor**: förhållandet mellan ”bra” och ”totalt”, till exempel förfrågningar utan fel i förhållande till alla förfrågningar. Utan någon förfrågan under fönstret är SLI 100 %.

Inställningar: mål (till exempel 99,9 %), valfri varningströskel, fönster på 7, 30 eller 90 dagar.

## Vad HYPHA beräknar

- **SLI**: värdet som mätts över fönstret.
- **Återstående felbudget**: (SLI − mål) ÷ (100 − mål), som procent.
- **Förbrukningstakt** över 1 timme och 6 timmar: 1 betyder att budgeten tar slut precis vid fönstrets slut.
- **Tillstånd**: bra, varning, mål missat.

En SLO-sida ritar den kumulativa SLI:n med mållinjen. Instrumentpanelens widget `slo` och rapporten ”SLO” återanvänder dessa värden.

## Larm

En övervakare `slo` larmar när den återstående budgeten faller under en tröskel, eller när förbrukningstakten över 1 h eller 6 h överskrider en tröskel. Ett SLO kan också vara en komponent på en [statussida](/sv/docs/status-pages/): ett missat mål visas där som ”delvis avbrott”.
