---
id: status-pages
path: /ro/docs/status-pages/
title: Pagini de stare publice
nav: Pagini de stare
section: Alertare și acțiune
order: 45
updated: 2026-11-19
description: "Publică o pagină de stare cu HYPHA: componente preluate din monitoare, teste sintetice și SLO-uri, disponibilitate pe 90 de zile, incidente și perioade de nefuncționare."
lead: O pagină publică care se ține singură la zi, fără să arate vreodată un nume de mașină sau o valoare internă.
---
{{video:6-tableaux-et-statut}}

## Creează o pagină

**Setări › Pagini de stare** (rolul de administrator):

1. un titlu, o descriere și o adresă scurtă (`slug`);
2. componente, alese dintre monitoare, teste sintetice, SLO-uri și gazde, aranjate în grupuri;
3. publicare.

Pagina se află la `https://hypha.s33d.fr/status/?p=<slug>`. Urmează tema luminoasă sau întunecată a vizitatorului.

## Ce arată

- Un banner general: operațional, degradat, întrerupere parțială, întrerupere majoră, mentenanță.
- Fiecare componentă și bara ei pentru ultimele 90 de zile; trecând cursorul peste o zi, afli disponibilitatea ei.
- Incidentele în curs, apoi istoricul pe 90 de zile, cu actualizările lor publice.
- Perioadele de nefuncționare active și cele din următoarele 7 zile. O perioadă care acoperă o componentă a paginii își păstrează numele; una fără domeniu (tot spațiul de lucru) apare ca „Mentenanță programată”, doar cu orele ei: numele rămâne intern.

## Cum se calculează starea

| Sursă | Regulă |
|---|---|
| Monitor | OK: operațional · avertisment: degradat · alertă: întrerupere parțială sau întrerupere majoră la prioritatea P1 |
| Perioadă de nefuncționare activă | mentenanță |
| Test sintetic | ultimul său rezultat |
| SLO | obiectiv ratat: întrerupere parțială |

Disponibilitatea zilnică se calculează ca pentru SLO-ul unui monitor. Pagina este păstrată în cache 30 de secunde. Nu expune niciun nume de gazdă, nicio valoare și nicio interogare: doar numele componentelor pe care le-ai ales.

Numărul de pagini depinde de formulă: vezi [prețuri](/ro/pricing/).
