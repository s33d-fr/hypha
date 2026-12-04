---
id: incidents
path: /hu/docs/incidents/
title: Incidensek és utólagos elemzések
nav: Incidensek
section: Riasztás és beavatkozás
order: 43
updated: 2026-11-19
description: Hirdess meg és kövess egy incidenst a HYPHA-ban, vezesd az idővonalát, tájékoztasd a nyilvánosságot, majd az S33D MI-je készítse el az utólagos elemzés vázlatát.
lead: Meghirdetés, követés, lezárás, tanulás. Az idővonal magától telik, az MI pedig megírja az utólagos elemzés első vázlatát.
---
## Incidens meghirdetése

- A Problémák nézetből: **Incidens megnyitása** egy riasztáson. A cím, a súlyosság (a prioritásból átvéve) és a monitorra mutató hivatkozás ki van töltve, az idővonal pedig a csoport előzményeivel indul.
- Az **Incidensek** oldalról: cím, 1-től 5-ig terjedő súlyosság, felelős, ügyfelekre gyakorolt hatás.

Minden incidens kap egy sorszámot a munkaterületen belül.

## Követés

- Az **állapot** és a **súlyosság** módosítható; minden módosítás bekerül az idővonalba.
- **Idővonal**: csapatjegyzetek, nyilvános frissítések, és amíg az incidens nyitott, a kapcsolt monitorok minden állapotváltozása.
- **Hivatkozások** monitorokra, gazdagépekre, szolgáltatásokra.
- A kapcsolt monitorok **grafikonjai** az incidens időtartamára.
- **Értesítések**: a létrehozás és az állapotváltozások a munkaterület incidenscsatornáira mennek.

## A nyilvánosság tájékoztatása

Kapcsold az incidenst egy vagy több [állapotoldalhoz](/hu/docs/status-pages/): a címe, az állapota és a nyilvános frissítései megjelennek ott, belső adatok nélkül.

## Az utólagos elemzés

**Utólagos elemzés** lap, **Vázlat MI-vel** gomb. A HYPHA összegyűjti az idővonalat, a kapcsolt riasztásokat és az érintett gazdagépek hibanaplóit az incidens ideje alatt, majd az S33D modellje Markdownban megírja:

- összefoglaló, hatás, idővonal;
- kiváltó ok;
- mi működött, mi nem;
- teendők, táblázatként: teendő, felelős, határidő.

A szöveg szerkeszthető marad. A megírás bekerül az idővonalba. Az MI-vázlatok száma a csomagtól függ: lásd: [árak](/hu/pricing/).
