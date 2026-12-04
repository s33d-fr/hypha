---
id: status-pages
path: /sl/docs/status-pages/
title: Javne strani stanja
nav: Strani stanja
section: Alarmi in ukrepanje
order: 45
updated: 2026-11-19
description: Objavite stran stanja s HYPHA: komponente iz monitorjev, sintetičnih testov in SLO, 90-dnevna razpoložljivost, incidenti in časi nedelovanja.
lead: Javna stran, ki se posodablja sama in nikoli ne pokaže imena računalnika ali notranje vrednosti.
---
{{video:6-tableaux-et-statut}}

## Ustvarjanje strani

**Nastavitve › Strani stanja** (vloga skrbnika):

1. naslov, opis in kratek naslov (`slug`);
2. komponente, izbrane med monitorji, sintetičnimi testi, SLO in gostitelji, razporejene v skupine;
3. objava.

Stran je na `https://hypha.s33d.fr/status/?p=<slug>`. Sledi svetli ali temni temi obiskovalca.

## Kaj prikaže

- Splošni pas: delujoče, poslabšano, delni izpad, večji izpad, vzdrževanje.
- Vsaka komponenta in njen stolpec za zadnjih 90 dni; ob lebdenju nad dnevom se prikaže njegova razpoložljivost.
- Tekoči incidenti, nato 90-dnevna zgodovina, z njihovimi javnimi posodobitvami.
- Dejavni časi nedelovanja in tisti v naslednjih 7 dneh. Čas nedelovanja, ki zajema komponento strani, obdrži svoje ime; čas nedelovanja brez obsega (celoten prostor) se pokaže kot „Načrtovano vzdrževanje“, samo s svojimi urami: njegovo ime ostane notranje.

## Kako se izračuna stanje

| Vir | Pravilo |
|---|---|
| Monitor | OK: delujoče · opozorilo: poslabšano · alarm: delni izpad ali večji izpad pri prioriteti P1 |
| Dejaven čas nedelovanja | vzdrževanje |
| Sintetični test | njegov zadnji rezultat |
| SLO | zgrešen cilj: delni izpad |

Dnevna razpoložljivost se izračuna kot SLO monitorja. Stran je v predpomnilniku 30 sekund. Ne razkriva imena gostitelja, vrednosti ali poizvedbe: samo imena komponent, ki ste jih izbrali.

Število strani je odvisno od paketa: glejte [cenik](/sl/pricing/).
