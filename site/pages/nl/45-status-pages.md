---
id: status-pages
path: /nl/docs/status-pages/
title: Openbare statuspagina’s
nav: Statuspagina’s
section: Alarmeren en handelen
order: 45
updated: 2026-11-19
description: Publiceer een statuspagina met HYPHA: componenten afgeleid van monitoren, synthetische tests en SLO’s, beschikbaarheid over 90 dagen, incidenten en downtimes.
lead: Een openbare pagina die zichzelf up-to-date houdt, zonder ooit een machinenaam of een interne waarde te tonen.
---
{{video:6-tableaux-et-statut}}

## Een pagina maken

**Instellingen › Statuspagina’s** (rol beheerder):

1. een titel, een beschrijving en een kort adres (`slug`);
2. componenten, gekozen uit monitoren, synthetische tests, SLO’s en hosts, geordend in groepen;
3. publicatie.

De pagina staat op `https://hypha.s33d.fr/status/?p=<slug>`. Ze volgt het lichte of donkere thema van de bezoeker.

## Wat ze toont

- Een algemene banner: operationeel, gedegradeerd, gedeeltelijke storing, grote storing, onderhoud.
- Elke component en zijn balk voor de laatste 90 dagen; als je met de muis over een dag gaat, zie je de beschikbaarheid ervan.
- Lopende incidenten, daarna de geschiedenis van 90 dagen, met hun openbare updates.
- Actieve downtimes en die van de komende 7 dagen. Een downtime die een component van de pagina dekt, behoudt zijn naam; een downtime zonder bereik (de hele omgeving) verschijnt als “Gepland onderhoud”, alleen met zijn tijden: zijn naam blijft intern.

## Hoe de status wordt berekend

| Bron | Regel |
|---|---|
| Monitor | OK: operationeel · waarschuwing: gedegradeerd · alarm: gedeeltelijke storing, of grote storing bij prioriteit P1 |
| Actieve downtime | onderhoud |
| Synthetische test | zijn laatste resultaat |
| SLO | doel gemist: gedeeltelijke storing |

De dagelijkse beschikbaarheid wordt berekend zoals bij een SLO van een monitor. De pagina wordt 30 seconden in de cache bewaard. Ze toont geen hostnaam, waarde of query: alleen de namen van de componenten die je hebt gekozen.

Het aantal pagina’s hangt af van het abonnement: zie [prijzen](/nl/pricing/).
