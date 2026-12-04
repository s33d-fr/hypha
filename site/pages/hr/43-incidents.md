---
id: incidents
path: /hr/docs/incidents/
title: Incidenti i analize nakon incidenta
nav: Incidenti
section: Alarmi i djelovanje
order: 43
updated: 2026-11-19
description: Proglasite i pratite incident u HYPHA-i, čuvajte njegovu vremensku crtu, obavještavajte javnost, a zatim neka AI S33D-a sastavi nacrt analize nakon incidenta.
lead: Proglasite, pratite, riješite, naučite. Vremenska crta puni se sama, a AI piše prvi nacrt analize nakon incidenta.
---
## Proglašavanje incidenta

- Iz prikaza Problemi: **Otvori incident** na alarmu. Naslov, ozbiljnost (preuzeta iz prioriteta) i poveznica na monitor su popunjeni, a vremenska crta počinje poviješću grupe.
- Sa stranice **Incidenti**: naslov, ozbiljnost od 1 do 5, voditelj, utjecaj na kupce.

Svaki incident dobiva broj unutar prostora.

## Praćenje

- **Status** i **ozbiljnost** mogu se promijeniti; svaka promjena ide u vremensku crtu.
- **Vremenska crta**: bilješke tima, javna ažuriranja i, dok je incident otvoren, svaka promjena stanja povezanih monitora.
- **Poveznice** na monitore, hostove, servise.
- **Grafikoni** povezanih monitora tijekom trajanja incidenta.
- **Obavijesti**: stvaranje i promjene statusa idu na kanale incidenata prostora.

## Obavještavanje javnosti

Incident povežite s jednom ili više [stranica statusa](/hr/docs/status-pages/): njegov naslov, status i javna ažuriranja tamo se pojavljuju, bez ikakvih internih podataka.

## Analiza nakon incidenta

Kartica **Analiza nakon incidenta**, gumb **Nacrt s AI-jem**. HYPHA prikuplja vremensku crtu, povezane alarme i dnevnike pogrešaka dotičnih hostova tijekom incidenta, a zatim model S33D-a piše u Markdownu:

- sažetak, utjecaj, vremenska crta;
- temeljni uzrok;
- što je radilo, što nije;
- radnje, kao tablica: radnja, odgovorna osoba, rok.

Tekst ostaje uređiv. Izrada nacrta bilježi se u vremensku crtu. Broj AI nacrta ovisi o paketu: vidi [cjenik](/hr/pricing/).
