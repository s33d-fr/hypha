---
id: incidents
path: /sl/docs/incidents/
title: Incidenti in analize po incidentu
nav: Incidenti
section: Alarmi in ukrepanje
order: 43
updated: 2026-11-19
description: Razglasite in spremljajte incident v HYPHA, hranite njegovo časovnico, obveščajte javnost, nato naj UI S33D pripravi osnutek analize po incidentu.
lead: Razglasite, spremljajte, rešite, se naučite. Časovnica se napolni sama, UI pa napiše prvi osnutek analize po incidentu.
---
## Razglasitev incidenta

- S pogleda Težave: **Odpri incident** na alarmu. Naslov, resnost (privzeta iz prioritete) in povezava na monitor so izpolnjeni, časovnica pa se začne z zgodovino skupine.
- S strani **Incidenti**: naslov, resnost od 1 do 5, vodja, vpliv na stranke.

Vsak incident prejme številko znotraj prostora.

## Spremljanje

- **Stanje** in **resnost** je mogoče spremeniti; vsaka sprememba gre v časovnico.
- **Časovnica**: opombe ekipe, javne posodobitve in, dokler je incident odprt, vsaka sprememba stanja povezanih monitorjev.
- **Povezave** na monitorje, gostitelje, storitve.
- **Grafi** povezanih monitorjev čez trajanje incidenta.
- **Obvestila**: ustvarjanje in spremembe stanja gredo na kanale incidentov prostora.

## Obveščanje javnosti

Incident povežite z eno ali več [stranmi stanja](/sl/docs/status-pages/): njegov naslov, stanje in javne posodobitve se tam pojavijo, brez kakršnih koli notranjih podatkov.

## Analiza po incidentu

Zavihek **Analiza po incidentu**, gumb **Osnutek z UI**. HYPHA zbere časovnico, povezane alarme in dnevnike napak zadevnih gostiteljev med incidentom, nato model S33D napiše v Markdown:

- povzetek, vpliv, časovnica;
- osnovni vzrok;
- kaj je delovalo, kaj ne;
- ukrepi, kot tabela: ukrep, odgovorna oseba, rok.

Besedilo ostane urejljivo. Pisanje osnutka se zabeleži v časovnico. Število osnutkov UI je odvisno od paketa: glejte [cenik](/sl/pricing/).
