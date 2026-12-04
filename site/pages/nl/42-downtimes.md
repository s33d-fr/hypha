---
id: downtimes
path: /nl/docs/downtimes/
title: Geplande downtimes
nav: Downtimes
section: Alarmeren en handelen
order: 42
updated: 2026-11-19
description: Zet monitoren, hosts of tags in HYPHA in downtime, eenmalig of volgens een schema, zonder geschiedenis te verliezen.
lead: Tijdens een downtime blijft HYPHA evalueren en vastleggen, maar meldt het niemand iets.
---
## Wat een downtime doet

- Gedekte monitoren worden geëvalueerd en hun statussen vastgelegd; er gaat geen enkele melding uit.
- De betrokken groepen dragen het label “downtime” in het overzicht Problemen.
- Aan het einde meldt een groep die nog niet OK is zich eenmalig op de gebruikelijke manier.
- Een gebeurtenis markeert het begin en het einde.
- Op een statuspagina toont een component in downtime dat.

## Bereik

- **Monitoren**: een lijst, of alle.
- **Tags**: de groep of de host moet alle opgegeven tags dragen (`env:preprod`, `role:db`).
- **Groepen**: specifieke groepen (`host:web-02`).

## Duur en herhaling

- Eenmalig: nu voor een bepaalde duur (1 u, 4 u, 1 dag of aangepast), of tussen twee data.
- Elke dag, elke week (gekozen dagen) of elke maand (dag van de maand), op een bepaald tijdstip, voor een bepaalde duur, in de gekozen tijdzone, tot een optionele einddatum.

## Waar je het instelt

- Pagina **Downtimes**: lijst (actieve eerst), aanmaken met een voorvertoning van de getroffen monitoren.
- Een hostpagina: **In downtime zetten** (1 u, 4 u, 1 dag, aangepast).
- Een monitorpagina en een regel van het overzicht Problemen.
- Via de API: `POST /api/v1/downtimes` met `{"duration_s": 3600, …}` start meteen (zie [API](/nl/docs/api/)).
