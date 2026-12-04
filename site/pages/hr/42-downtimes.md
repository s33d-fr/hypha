---
id: downtimes
path: /hr/docs/downtimes/
title: Zakazana vremena nedostupnosti
nav: Vremena nedostupnosti
section: Alarmi i djelovanje
order: 42
updated: 2026-11-19
description: Monitore, hostove ili oznake stavite u HYPHA-i u vrijeme nedostupnosti, jednom ili po rasporedu, bez gubitka povijesti.
lead: Tijekom vremena nedostupnosti HYPHA i dalje procjenjuje i bilježi, ali nikoga ne obavještava.
---
## Što radi vrijeme nedostupnosti

- Obuhvaćeni monitori se procjenjuju i njihova stanja bilježe; nijedna obavijest ne odlazi.
- Dotične grupe u prikazu Problemi nose oznaku „vrijeme nedostupnosti”.
- Na kraju grupa koja je još uvijek izvan OK obavještava uobičajeno, jednom.
- Događaj označava početak i kraj.
- Na stranici statusa komponenta u vremenu nedostupnosti to prikazuje.

## Opseg

- **Monitori**: popis ili svi.
- **Oznake**: grupa ili host mora nositi sve zadane oznake (`env:preprod`, `role:db`).
- **Grupe**: određene grupe (`host:web-02`).

## Trajanje i ponavljanje

- Jednom: sada na zadano trajanje (1 h, 4 h, 1 dan ili prilagođeno) ili između dva datuma.
- Svaki dan, svaki tjedan (odabrani dani) ili svaki mjesec (dan u mjesecu), u zadano vrijeme, na zadano trajanje, u odabranoj vremenskoj zoni, do neobaveznog završnog datuma.

## Gdje ga postaviti

- Stranica **Vremena nedostupnosti**: popis (aktivna prva), stvaranje s pregledom pogođenih monitora.
- Stranica hosta: **Stavi u vrijeme nedostupnosti** (1 h, 4 h, 1 dan, prilagođeno).
- Stranica monitora i redak prikaza Problemi.
- Preko API-ja: `POST /api/v1/downtimes` s `{"duration_s": 3600, …}` počinje odmah (vidi [API](/hr/docs/api/)).
