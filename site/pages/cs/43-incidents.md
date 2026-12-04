---
id: incidents
path: /cs/docs/incidents/
title: Incidenty a postmortemy
nav: Incidenty
section: Výstrahy a akce
order: 43
updated: 2026-11-19
description: "Vyhlaste a sledujte incident v HYPHA, veďte jeho časovou osu, informujte veřejnost a poté nechte AI od S33D navrhnout postmortem."
lead: Vyhlásit, sledovat, vyřešit, poučit se. Časová osa se plní sama a AI napíše první návrh postmortemu.
---
## Vyhlášení incidentu

- Z pohledu Problémy: **Otevřít incident** u výstrahy. Název, závažnost (převzatá z priority) a odkaz na monitor jsou vyplněny a časová osa začíná historií skupiny.
- Ze stránky **Incidenty**: název, závažnost od 1 do 5, velitel, dopad na zákazníky.

Každý incident dostane číslo v rámci prostoru.

## Sledování

- **Stav** a **závažnost** lze měnit; každá změna jde do časové osy.
- **Časová osa**: poznámky týmu, veřejné aktualizace a, dokud je incident otevřený, každá změna stavu propojených monitorů.
- **Odkazy** na monitory, hostitele, služby.
- **Grafy** propojených monitorů po dobu trvání incidentu.
- **Oznámení**: vytvoření a změny stavu jdou do kanálů incidentů prostoru.

## Informování veřejnosti

Propojte incident s jednou nebo více [stavovými stránkami](/cs/docs/status-pages/): objeví se tam jeho název, stav a veřejné aktualizace, bez jakýchkoli interních dat.

## Postmortem

Karta **Postmortem**, tlačítko **Navrhnout pomocí AI**. HYPHA shromáždí časovou osu, propojené výstrahy a chybové záznamy dotčených hostitelů za dobu incidentu a poté model S33D napíše v Markdownu:

- souhrn, dopad, časovou osu;
- hlavní příčinu;
- co fungovalo a co ne;
- akce ve formě tabulky: akce, vlastník, termín.

Text zůstává upravitelný. Navrhování se zaznamená v časové ose. Počet návrhů AI závisí na tarifu: viz [ceník](/cs/pricing/).
