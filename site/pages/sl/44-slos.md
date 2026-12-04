---
id: slos
path: /sl/docs/slos/
title: Cilji ravni storitve (SLO)
nav: SLO
section: Alarmi in ukrepanje
order: 44
updated: 2026-11-19
description: Določite SLO v HYPHA, iz monitorja ali iz dveh poizvedb po metrikah, in spremljajte proračun napak in hitrost porabe.
lead: Številčni cilj, proračun napak in alarm, ko se prehitro tali.
---
## Dva načina merjenja

- **Iz monitorja**: delež časa, ko je bil OK. Opozorilo ali brez podatkov se štejeta kot OK, alarm kot slab. Čas pred ustvaritvijo monitorja se ne šteje.
- **Iz dveh poizvedb**: razmerje med „dobrimi“ in „skupnimi“, na primer zahteve brez napake glede na vse zahteve. Če v oknu ni nobene zahteve, je SLI 100 %.

Nastavitve: cilj (na primer 99,9 %), neobvezen prag opozorila, okno 7, 30 ali 90 dni.

## Kaj izračuna HYPHA

- **SLI**: vrednost, izmerjena v oknu.
- **Preostali proračun napak**: (SLI − cilj) ÷ (100 − cilj), kot odstotek.
- **Hitrost porabe** v 1 uri in 6 urah: 1 pomeni, da se proračun izteče natanko ob koncu okna.
- **Stanje**: dobro, opozorilo, cilj zgrešen.

Stran SLO izriše kumulativni SLI s črto cilja. Gradnik nadzorne plošče `slo` in poročilo „SLO“ ponovno uporabita te vrednosti.

## Alarmiranje

Monitor `slo` sproži alarm, ko preostali proračun pade pod prag ali ko hitrost porabe preseže prag v 1 h ali 6 h. SLO je lahko tudi komponenta [strani stanja](/sl/docs/status-pages/): zgrešen cilj se tam pokaže kot „delni izpad“.
