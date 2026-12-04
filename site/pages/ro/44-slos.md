---
id: slos
path: /ro/docs/slos/
title: Obiective de nivel de serviciu (SLO)
nav: SLO
section: Alertare și acțiune
order: 44
updated: 2026-11-19
description: Definește SLO-uri în HYPHA, dintr-un monitor sau din două interogări de metrici, și urmărește bugetul de erori și ritmul de consum.
lead: Un obiectiv numeric, un buget de erori și o alertă când acesta se topește prea repede.
---
## Două moduri de măsurare

- **Dintr-un monitor**: ponderea timpului în care a fost OK. Un avertisment sau lipsa datelor contează ca OK, o alertă ca rău. Timpul de dinaintea creării monitorului nu se numără.
- **Din două interogări**: raportul dintre „bune” și „total”, de exemplu cererile fără eroare față de toate cererile. Fără nicio cerere în fereastră, SLI este 100%.

Setări: țintă (de exemplu 99,9%), prag de avertisment opțional, fereastră de 7, 30 sau 90 de zile.

## Ce calculează HYPHA

- **SLI**: valoarea măsurată pe fereastră.
- **Bugetul de erori rămas**: (SLI − țintă) ÷ (100 − țintă), în procente.
- **Ritm de consum** pe 1 oră și pe 6 ore: 1 înseamnă că bugetul se epuizează exact la sfârșitul ferestrei.
- **Stare**: bun, avertisment, obiectiv ratat.

O pagină de SLO trasează SLI-ul cumulat cu linia țintei. Widgetul de panou de control `slo` și raportul „SLO” reiau aceste valori.

## Alertare

Un monitor `slo` alertează când bugetul rămas scade sub un prag sau când ritmul de consum depășește un prag pe 1 h sau 6 h. Un SLO poate fi și o componentă a unei [pagini de stare](/ro/docs/status-pages/): un obiectiv ratat apare acolo ca „întrerupere parțială”.
