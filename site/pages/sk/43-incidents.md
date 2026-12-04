---
id: incidents
path: /sk/docs/incidents/
title: Incidenty a postmortemy
nav: Incidenty
section: Výstrahy a akcie
order: 43
updated: 2026-11-19
description: "Vyhláste a sledujte incident v HYPHA, veďte jeho časovú os, informujte verejnosť a potom nechajte AI od S33D navrhnúť postmortem."
lead: Vyhlásiť, sledovať, vyriešiť, poučiť sa. Časová os sa plní sama a AI napíše prvý návrh postmortemu.
---
## Vyhlásenie incidentu

- Z pohľadu Problémy: **Otvoriť incident** pri výstrahe. Názov, závažnosť (prevzatá z priority) a odkaz na monitor sú vyplnené a časová os začína históriou skupiny.
- Zo stránky **Incidenty**: názov, závažnosť od 1 do 5, veliteľ, dopad na zákazníkov.

Každý incident dostane číslo v rámci priestoru.

## Sledovanie

- **Stav** a **závažnosť** možno meniť; každá zmena ide do časovej osi.
- **Časová os**: poznámky tímu, verejné aktualizácie a, kým je incident otvorený, každá zmena stavu prepojených monitorov.
- **Odkazy** na monitory, hostiteľov, služby.
- **Grafy** prepojených monitorov počas trvania incidentu.
- **Oznámenia**: vytvorenie a zmeny stavu idú do kanálov incidentov priestoru.

## Informovanie verejnosti

Prepojte incident s jednou alebo viacerými [stavovými stránkami](/sk/docs/status-pages/): objaví sa tam jeho názov, stav a verejné aktualizácie, bez akýchkoľvek interných údajov.

## Postmortem

Karta **Postmortem**, tlačidlo **Navrhnúť pomocou AI**. HYPHA zhromaždí časovú os, prepojené výstrahy a chybové záznamy dotknutých hostiteľov za dobu incidentu a potom model S33D napíše v Markdowne:

- súhrn, dopad, časovú os;
- hlavnú príčinu;
- čo fungovalo a čo nie;
- akcie vo forme tabuľky: akcia, vlastník, termín.

Text zostáva upraviteľný. Navrhovanie sa zaznamená v časovej osi. Počet návrhov AI závisí od plánu: pozrite [cenník](/sk/pricing/).
