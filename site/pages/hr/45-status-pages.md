---
id: status-pages
path: /hr/docs/status-pages/
title: Javne stranice statusa
nav: Stranice statusa
section: Alarmi i djelovanje
order: 45
updated: 2026-11-19
description: Objavite stranicu statusa pomoću HYPHA-e: komponente iz monitora, sintetičkih testova i SLO-ova, 90-dnevna dostupnost, incidenti i vremena nedostupnosti.
lead: Javna stranica koja se sama održava ažurnom i nikad ne prikazuje naziv računala ni internu vrijednost.
---
{{video:6-tableaux-et-statut}}

## Stvaranje stranice

**Postavke › Stranice statusa** (uloga administratora):

1. naslov, opis i kratka adresa (`slug`);
2. komponente, odabrane među monitorima, sintetičkim testovima, SLO-ovima i hostovima, raspoređene u grupe;
3. objava.

Stranica živi na `https://hypha.s33d.fr/status/?p=<slug>`. Prati svijetlu ili tamnu temu posjetitelja.

## Što prikazuje

- Opći baner: operativno, degradirano, djelomični ispad, veliki ispad, održavanje.
- Svaka komponenta i njezin stupac za zadnjih 90 dana; zadržavanje pokazivača iznad dana daje njegovu dostupnost.
- Tekući incidenti, zatim 90-dnevna povijest, s njihovim javnim ažuriranjima.
- Aktivna vremena nedostupnosti i ona u sljedećih 7 dana. Vrijeme nedostupnosti koje obuhvaća komponentu stranice zadržava svoje ime; vrijeme nedostupnosti bez opsega (cijeli prostor) prikazuje se kao „Planirano održavanje”, samo sa svojim vremenima: njegovo ime ostaje interno.

## Kako se izračunava stanje

| Izvor | Pravilo |
|---|---|
| Monitor | OK: operativno · upozorenje: degradirano · alarm: djelomični ispad ili veliki ispad pri prioritetu P1 |
| Aktivno vrijeme nedostupnosti | održavanje |
| Sintetički test | njegov zadnji rezultat |
| SLO | cilj promašen: djelomični ispad |

Dnevna dostupnost izračunava se kao SLO monitora. Stranica se kešira 30 sekundi. Ne otkriva naziv hosta, vrijednost ni upit: samo nazive komponenti koje ste odabrali.

Broj stranica ovisi o paketu: vidi [cjenik](/hr/pricing/).
