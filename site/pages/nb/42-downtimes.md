---
id: downtimes
path: /nb/docs/downtimes/
title: Planlagte nedetider
nav: Nedetider
section: Varsle og handle
order: 42
updated: 2026-11-19
description: Sett overvåkere, verter eller tagger i nedetid i HYPHA, én gang eller etter en tidsplan, uten å miste historikk.
lead: Under en nedetid fortsetter HYPHA å evaluere og registrere, men varsler ingen.
---
## Hva en nedetid gjør

- Berørte overvåkere evalueres og tilstandene deres registreres; ingen varsler sendes.
- De berørte gruppene har merket «nedetid» i problemvisningen.
- Ved slutten varsler en gruppe som fortsatt ikke er OK, som vanlig, én gang.
- En hendelse markerer start og slutt.
- På en statusside viser en komponent i nedetid det.

## Omfang

- **Overvåkere**: en liste, eller alle.
- **Tagger**: gruppen eller verten må ha alle de oppgitte taggene (`env:preprod`, `role:db`).
- **Grupper**: bestemte grupper (`host:web-02`).

## Varighet og gjentakelse

- Én gang: nå i en varighet (1 t, 4 t, 1 dag, eller egendefinert), eller mellom to datoer.
- Hver dag, hver uke (valgte dager) eller hver måned (dag i måneden), til et gitt klokkeslett, i en varighet, i den valgte tidssonen, til en valgfri sluttdato.

## Hvor den settes

- Siden **Nedetider**: liste (aktive først), opprettelse med forhåndsvisning av overvåkerne som berøres.
- Siden til en vert: **Sett i nedetid** (1 t, 4 t, 1 dag, egendefinert).
- Siden til en overvåker, og en linje i problemvisningen.
- Gjennom API-et: `POST /api/v1/downtimes` med `{"duration_s": 3600, …}` starter med en gang (se [API](/nb/docs/api/)).
