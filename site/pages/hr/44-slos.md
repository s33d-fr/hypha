---
id: slos
path: /hr/docs/slos/
title: Ciljevi razine servisa (SLO)
nav: SLO
section: Alarmi i djelovanje
order: 44
updated: 2026-11-19
description: Definirajte SLO-ove u HYPHA-i, iz monitora ili iz dva upita nad metrikama, i pratite proračun pogrešaka i brzinu potrošnje.
lead: Numerički cilj, proračun pogrešaka i alarm kad se prebrzo topi.
---
## Dva načina mjerenja

- **Iz monitora**: udio vremena u kojem je bio OK. Upozorenje ili bez podataka računaju se kao OK, alarm kao loš. Vrijeme prije stvaranja monitora ne računa se.
- **Iz dva upita**: omjer „dobrih” i „ukupnih”, na primjer zahtjevi bez pogreške u odnosu na sve zahtjeve. Ako u prozoru nema nijednog zahtjeva, SLI je 100 %.

Postavke: cilj (na primjer 99,9 %), neobavezni prag upozorenja, prozor od 7, 30 ili 90 dana.

## Što HYPHA izračunava

- **SLI**: vrijednost izmjerena u prozoru.
- **Preostali proračun pogrešaka**: (SLI − cilj) ÷ (100 − cilj), kao postotak.
- **Brzina potrošnje** u 1 satu i 6 sati: 1 znači da se proračun iscrpljuje točno na kraju prozora.
- **Stanje**: dobro, upozorenje, cilj promašen.

Stranica SLO-a crta kumulativni SLI s linijom cilja. Widget nadzorne ploče `slo` i izvješće „SLO” ponovno koriste te vrijednosti.

## Alarmiranje

Monitor `slo` alarmira kad preostali proračun padne ispod praga ili kad brzina potrošnje prijeđe prag u 1 h ili 6 h. SLO također može biti komponenta [stranice statusa](/hr/docs/status-pages/): promašen cilj tamo se prikazuje kao „djelomični ispad”.
